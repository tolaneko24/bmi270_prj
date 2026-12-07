"""B4.6 offline N0 attitude from a complete, independently checked RAW8 capture.

No COM access, firmware upload, resampling, gap filling or bias refit. Requires
all four original capture files; refuses cancelled/failed/partial captures.
"""
import argparse
import contextlib
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import tempfile

import numpy as np

from attitude_core import estimate
from tools.analyze_crc_run import analyze


def checked_n0(csv_path):
    """Validate full evidence, then read N0 raw counts; never trust corrected CSV alone."""
    if not __debug__:
        raise ValueError('Evidence reviewer uses assertions; run Python without -O')
    csv_path = Path(csv_path)
    if csv_path.suffix.lower() != '.csv':
        raise ValueError('Expected the original capture .csv')
    paths = {suffix: csv_path.with_suffix('.'+suffix)
             for suffix in ('csv','serial.bin','events.jsonl','metadata.json')}
    for path in paths.values():
        if not path.is_file():
            raise FileNotFoundError('Need all four capture files: '+str(path))
    meta = json.loads(paths['metadata.json'].read_text(encoding='utf-8'))
    if meta.get('status') != 'complete' or meta.get('run_end',{}).get('reason') != 'duration':
        raise ValueError('A complete duration capture is required; keep partial runs as recovery evidence')
    # The reviewer uses independent COBS/struct/zlib, not the live decoder.
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
        try:
            analyze(csv_path.parent, Path(tmp), prefix=csv_path.stem)
        except AssertionError as error:
            raise ValueError('CSV/binary/events/metadata evidence mismatch') from error
        review = json.loads((Path(tmp)/(csv_path.stem+'_independent_review.json')).read_text(encoding='utf-8'))
    # Check immutable input identities again before loading/filtering them.
    contents = {s: p.read_bytes() for s,p in paths.items()}
    if any(hashlib.sha256(contents[s]).hexdigest() != info['sha256']
           for s,info in review['files'].items()):
        raise ValueError('Capture changed during validation; use a closed immutable capture')
    meta = json.loads(contents['metadata.json'].decode('utf-8'))
    rows = [r for r in csv.DictReader(io.StringIO(contents['csv'].decode('utf-8')))
            if r['node_id'] == '0']
    if len(rows) != review['raw_frames'] or len(rows) < 2:
        raise ValueError('N0 count does not match reviewed evidence')
    read_times = [int(r['t_read_us']) for r in rows]
    seq = [int(r['read_seq']) for r in rows]
    if seq != list(range(1,len(rows)+1)) or any(not 0 <= t < 2**63 for t in read_times):
        raise ValueError('N0 read sequence or timestamp invalid')
    raw = np.asarray([[int(r[k]) for k in ('ax_raw','ay_raw','az_raw','gx_raw','gy_raw','gz_raw')]
                      for r in rows], dtype=np.int64)
    config = meta['configuration']
    acc = raw[:,:3] / config['accel_counts_per_g']
    # Deliberately start from raw gyro, not gx_dps_corrected: subtract bias once.
    gyro = raw[:,3:] / config['gyro_counts_per_dps'] - np.asarray(meta['bias_dps'])
    t = np.asarray([(v-read_times[0])*1e-6 for v in read_times])
    return rows, t, acc, gyro, meta, review


def save_plot(t, result, accel_angles, path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(3,1,figsize=(11,9),sharex=True,layout='constrained')
    for k, name in enumerate(('Roll','Pitch','Yaw')):
        axes[k].plot(t,result['euler_gyro'][:,k],label='Gyro only (session bias removed)',lw=.9,color='#a75459')
        axes[k].plot(t,result['euler'][:,k],label='Gravity-aided quaternion baseline',lw=1,color='#2377a4')
        if k < 2:
            axes[k].plot(t,accel_angles[:,k],label='Accel tilt (near-static assumption)',lw=.55,alpha=.5,color='#7f8b51')
        axes[k].set_ylabel(name+' (deg)');axes[k].grid(alpha=.2);axes[k].legend(fontsize=8)
    axes[-1].set_xlabel('MCU read-begin time from first N0 sample (s)')
    axes[-1].set_title('Yaw starts at zero by convention; no absolute heading reference',fontsize=10)
    fig.suptitle('B4.6 / one physical I2C node / no independent angle truth')
    fig.savefig(path,dpi=150);plt.close(fig)


def process(csv_path, out, kp=2.0, plot=True):
    out = Path(out)
    if out.exists():
        raise FileExistsError('Choose a new output folder; existing results are kept')
    if not math.isfinite(kp) or kp < 0:
        raise ValueError('kp must be finite and nonnegative')
    rows,t,acc,gyro,meta,review = checked_n0(csv_path)
    result = estimate(t,acc,gyro,kp)
    accel_angles = np.degrees(np.column_stack((np.arctan2(acc[:,1],acc[:,2]),
                                               np.arctan2(-acc[:,0],np.hypot(acc[:,1],acc[:,2])))))
    angular_change = result['euler'] - result['euler'][0]
    summary = dict(schema='tung.crc_attitude.offline.v1',status='complete',active_node=0,
                   input_files=review['files'],source_session_id=meta['session_id'],source_boot_id=meta['boot_id'],
                   records=len(t),span_s=float(t[-1]),firmware=meta['configuration']['firmware'],
                   source_mode='one_nonsynthetic_flagged_node_user_supplied_capture',
                   algorithm='fixed-session-bias quaternion complementary baseline; proportional gravity feedback',
                   kp_per_s=kp,online_bias_adaptation=False,bias_dps=meta['bias_dps'],
                   timebase='MCU t_read_us, not PC arrival time or certified ADC timestamp',
                   quaternion_convention='Hamilton [w,x,y,z], active sensor->world, world +Z up; Rz(yaw)Ry(pitch)Rx(roll)',
                   initialization='First accel sample tilt; yaw zero by convention; first sample must be near static',
                   first_euler_deg=result['euler'][0].tolist(),final_euler_deg=result['euler'][-1].tolist(),
                   final_gyro_only_euler_deg=result['euler_gyro'][-1].tolist(),
                   final_minus_initial_euler_deg=angular_change[-1].tolist(),
                   max_abs_euler_change_deg=np.max(abs(angular_change),axis=0).tolist(),
                   quaternion_norm_max_error=float(np.max(abs(np.linalg.norm(result['q'],axis=1)-1))),
                   gravity_norm_gate_fraction=float(np.mean(result['gravity_correction_eligible'])),
                   gravity_innovation_max_deg=float(np.max(result['innovation_deg'])),
                   gyro_corrected_mean_dps=np.mean(gyro,axis=0).tolist(),
                   transport_pass=all(review['recomputed_run_gates'].values()),
                   versions=dict(numpy=np.__version__),
                   limitations=['Offline one-node pilot, not live, firmware AHRS, EKF or eight real sensors',
                                'No independent angle reference; no angular RMSE or accuracy certification',
                                'Six axes reference gravity only; yaw has no absolute heading and can drift',
                                'Near-1g norm gate is a heuristic, not proof of stillness or rejection of all linear acceleration',
                                'Fixed session bias is not full thermal, gyro-scale or accel calibration',
                                'Euler singularities near pitch +/-90 deg; inspect quaternions',
                                'Read sequences do not establish internal ADC completeness'])
    # Calculate everything before creating final output; use a same-parent staging
    # directory so failed validation/plotting cannot leave a success-looking result.
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='attitude-stage-',dir=out.parent) as temp:
        stage = Path(temp)/'result';stage.mkdir()
        (stage/'attitude_summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
        (stage/'transport_review.json').write_text(json.dumps(review,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
        with (stage/'attitude.csv').open('x',encoding='utf-8',newline='') as f:
            writer = csv.writer(f,lineterminator='\n')
            writer.writerow(['boot_id','frame_seq','read_seq','t_read_us','t_s','qw','qx','qy','qz',
                             'roll_deg','pitch_deg','yaw_initial_zero_deg','roll_gyro_deg','pitch_gyro_deg','yaw_gyro_deg',
                             'roll_acc_deg','pitch_acc_deg','acc_norm_g','gravity_norm_gate','gravity_innovation_deg'])
            for i,row in enumerate(rows):
                writer.writerow([row['boot_id'],row['frame_seq'],row['read_seq'],row['t_read_us'],
                                 *map(lambda v: format(float(v),'.12g'),
                                      [t[i],*result['q'][i],*result['euler'][i],*result['euler_gyro'][i],
                                       *accel_angles[i],result['acc_norm'][i]]),
                                 int(result['gravity_correction_eligible'][i]),format(float(result['innovation_deg'][i]),'.12g')])
        if plot:
            save_plot(t,result,accel_angles,stage/'attitude_comparison.png')
        if out.exists():
            raise FileExistsError('Output appeared during processing; kept existing results')
        stage.rename(out)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--kp',type=float,default=2.0,help='Baseline 2 /s; no retuning to force this run to look flat')
    parser.add_argument('--no-plot',action='store_true')
    args = parser.parse_args()
    try:
        summary = process(args.csv,args.out,args.kp,not args.no_plot)
    except (OSError,ValueError,AssertionError,KeyError) as error:
        parser.exit(1,'ERROR: '+str(error)+'\n')
    print(json.dumps({k:summary[k] for k in ('status','records','span_s','first_euler_deg','final_euler_deg',
                                           'final_gyro_only_euler_deg','quaternion_norm_max_error')},indent=2))
    print('SAVED:',args.out)
    print('Offline estimate only. Yaw is relative; no independent angle-accuracy claim.')


if __name__ == '__main__':
    main()
