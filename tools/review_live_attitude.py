"""Independently validate six live capture files and recompute batch attitude.

Uses the independent COBS/struct/zlib reviewer and batch attitude_core, never
the incremental tracker or GUI. Numeric agreement is not angular ground truth.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from attitude_crc import checked_n0
from attitude_core import estimate


def require(condition,message):
    if not condition:raise ValueError(message)


def review(source,prefix='live_crc_01',out=None,plot=False):
    source=Path(source)
    if out is not None:
        out=Path(out)
        if out.exists():raise FileExistsError('Choose a new review output folder')
    raw_path=source/(prefix+'.csv')
    rows,t,acc,gyro,meta,transport=checked_n0(raw_path)
    derived_path=source/(prefix+'.attitude.csv');live_path=source/(prefix+'.live.json')
    derived_bytes=derived_path.read_bytes();live_bytes=live_path.read_bytes()
    live=json.loads(live_bytes.decode('utf-8'))
    require(live['schema']=='tung.crc_attitude.live.v1','live schema')
    require(live['status']==live['raw_status']=='complete','live/raw completion')
    require(live['raw_error'] is None and live['filter_error'] is None,'live error')
    require(live['online_bias_adaptation'] is False,'online bias was not expected')
    require(live['transport_pass'] is True and live['run_end_reason']=='duration','live QC/end')
    require(live['processed_rows']==live['raw_frames']==len(rows),'live/raw counts')
    require(live['processed_equals_saved_raw_frames'] is True,'live count flag')
    require(live['derived_csv_sha256']==hashlib.sha256(derived_bytes).hexdigest(),'derived hash')
    kp=live['kp_per_s']
    require(type(kp) in (int,float) and math.isfinite(kp) and kp>=0,'invalid gain')
    batch=estimate(t,acc,gyro,kp)
    import io
    derived=list(csv.DictReader(io.StringIO(derived_bytes.decode('utf-8'))))
    require(len(derived)==len(rows),'derived rows')
    for raw,state in zip(rows,derived):
        for key in ('boot_id','frame_seq','read_seq','t_read_us'):
            require(int(state[key])==int(raw[key]),'derived identity field: '+key)
    fields=['t_s','qw','qx','qy','qz','roll_deg','pitch_deg','yaw_initial_zero_deg',
            'roll_gyro_deg','pitch_gyro_deg','yaw_gyro_deg','acc_norm_g']
    observed=np.array([[float(row[k]) for k in fields] for row in derived])
    require(np.isfinite(observed).all(),'nonfinite derived values')
    expected=np.column_stack((t,batch['q'],batch['euler'],batch['euler_gyro'],batch['acc_norm']))
    differences=np.max(abs(observed-expected),axis=0)
    limits=np.array([1e-8]+[1e-10]*4+[1e-7]*6+[1e-10])
    require(np.all(differences<=limits),'live/batch mismatch: '+str(dict(zip(fields,differences.tolist()))))
    require(abs(live['span_s']-float(t[-1]))<1e-9,'live span')
    require(np.max(abs(np.asarray(live['last_euler_deg'])-batch['euler'][-1]))<1e-8,'last Euler summary')
    qnorm_error=float(np.max(abs(np.linalg.norm(observed[:,1:5],axis=1)-1)))
    require(qnorm_error<1e-9,'quaternion normalization')
    files=dict(transport['files'])
    files['attitude.csv']=dict(bytes=len(derived_bytes),sha256=hashlib.sha256(derived_bytes).hexdigest())
    files['live.json']=dict(bytes=len(live_bytes),sha256=hashlib.sha256(live_bytes).hexdigest())
    result=dict(status='PASS_LIVE_CAPTURE_AND_BATCH_PARITY',files=files,
                frames=len(rows),raw_csv_rows=transport['csv_rows'],derived_rows=len(derived),
                run_duration_s=transport['run_duration_s'],observed_span_s=float(t[-1]),
                mcu_read_hz=transport['mcu_read_hz'],read_interval_us=transport['read_interval_us'],
                complete_crc_packets=transport['crc_accepted_packets'],event_packets=transport['event_packets'],
                rejected_blocks=transport['rejected_blocks_total'],trailing_bytes=transport['trailing_bytes'],
                sensor_counter_wraps=transport['sensor_counter_wraps'],
                live_and_offline_max_difference=dict(zip(fields,differences.tolist())),
                printed_quaternion_norm_max_error=qnorm_error,
                initial_euler_deg=batch['euler'][0].tolist(),final_euler_deg=batch['euler'][-1].tolist(),
                euler_min_deg=np.min(batch['euler'],axis=0).tolist(),euler_max_deg=np.max(batch['euler'],axis=0).tolist(),
                gravity_norm_gate_fraction=float(np.mean(batch['gravity_correction_eligible'])),
                accel_norm_min_g=float(np.min(batch['acc_norm'])),accel_norm_max_g=float(np.max(batch['acc_norm'])),
                transport_review=transport,
                checks=['Independent binary CRC/schema and full CSV/event/metadata reconciliation',
                        'Six-file count/hash/identity/time alignment',
                        'Batch orientation recomputed from verified raw counts and fixed session bias',
                        'All live quaternion/Euler/gyro-only/norm rows match batch within printed precision',
                        'Prior session labels restricted to pre-OPEN handshake; 24-bit sensor counter handled modulo'],
                limits=['One physical live recording; no independent angle or absolute yaw reference',
                        'No screen recording here; responsiveness, pose appearance and GUI latency require user observation',
                        'Motion/linear acceleration present; this is not a static noise test',
                        'No auto-reconnect, 8-node SPI/synchronization or curve accuracy established',
                        'Numeric agreement of two implementations is not sensor angle accuracy'])
    if out is not None:
        out.mkdir(parents=True,exist_ok=False)
        (out/(prefix+'_live_review.json')).write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
        if plot:
            import matplotlib
            matplotlib.use('Agg')
            import matplotlib.pyplot as plt
            fig,axes=plt.subplots(4,1,figsize=(11,10),sharex=True,layout='constrained')
            for k,name in enumerate(('Roll','Pitch','Yaw (initial zero)')):
                axes[k].plot(t,observed[:,5+k],label='Saved live estimate',color='#2377a4',lw=1.2)
                axes[k].plot(t,batch['euler'][:,k],label='Offline recomputation',color='#ca8b30',lw=.8,ls='--')
                axes[k].plot(t,batch['euler_gyro'][:,k],label='Gyro only',color='#a75459',lw=.65,alpha=.8)
                axes[k].set_ylabel(name+' (deg)');axes[k].legend(fontsize=8,loc='upper right')
            axes[3].plot(t,batch['acc_norm'],color='#087e8b',lw=.7)
            axes[3].axhspan(.9,1.1,color='#8abb96',alpha=.2);axes[3].set_ylabel('Accel norm (g)')
            axes[3].set_xlabel('MCU read time from first N0 record (s)')
            for ax in axes:ax.grid(alpha=.2)
            fig.suptitle('One-node live / offline consistency — no independent angular ground truth')
            fig.savefig(out/(prefix+'_live_review.png'),dpi=150);plt.close(fig)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input-dir',type=Path,required=True);p.add_argument('--prefix',default='live_crc_01')
    p.add_argument('--out',type=Path,required=True);p.add_argument('--plot',action='store_true')
    args=p.parse_args();r=review(args.input_dir,args.prefix,args.out,args.plot)
    print(json.dumps({k:r[k] for k in ('status','frames','raw_csv_rows','derived_rows','run_duration_s',
                                     'mcu_read_hz','sensor_counter_wraps','live_and_offline_max_difference')},indent=2))


if __name__=='__main__':main()
