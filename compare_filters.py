"""B4.8 reproducible PC-only comparisons; never opens COM or changes firmware.

demo: analytic SYNTHETIC truth, including deliberately misleading acceleration.
capture: original complete four-file CRC capture, no independent angle truth.
"""
import argparse
from collections import Counter
from dataclasses import asdict
import base64
import csv
import html
import json
import math
from pathlib import Path
import tempfile

import numpy as np

from attitude_core import estimate, up_in_body
from attitude_ekf import BACKEND, EKFConfig, estimate_ekf


def synthetic_case(name):
    """Independent closed-form Euler/body-rate oracle, not EKF propagation."""
    rng = np.random.default_rng(27048)
    t = np.arange(2001)*.01
    if name == 'smooth_rotation_irregular_dt':
        t = np.r_[0., np.cumsum(np.tile([.008, .012], 1000))]
    rpy = np.zeros((len(t), 3)); derivative = np.zeros_like(rpy)
    if name == 'smooth_rotation_irregular_dt':
        amplitude = np.radians([25., 18., 30.]); frequency = np.array([.4, .3, .2])
        rpy = np.sin(t[:, None]*frequency)*amplitude
        derivative = np.cos(t[:, None]*frequency)*frequency*amplitude
    r, p, y = rpy.T
    rd, pd, yd = derivative.T
    cr, cp, cy = np.cos(r/2), np.cos(p/2), np.cos(y/2)
    sr, sp, sy = np.sin(r/2), np.sin(p/2), np.sin(y/2)
    truth = np.column_stack((cr*cp*cy+sr*sp*sy, sr*cp*cy-cr*sp*sy,
                             cr*sp*cy+sr*cp*sy, cr*cp*sy-sr*sp*cy))
    gyro = np.degrees(np.column_stack((rd-yd*np.sin(p),
                       pd*np.cos(r)+yd*np.sin(r)*np.cos(p),
                       -pd*np.sin(r)+yd*np.cos(r)*np.cos(p))))
    acc = np.column_stack((-np.sin(p), np.sin(r)*np.cos(p), np.cos(r)*np.cos(p)))
    note = 'Analytic stationary reference; zero initial yaw.'
    if name == 'static_residual_bias':
        gyro += [.2, -.1, .1]
        note = 'Residual AFTER an independent fixed calibration; no truth bias fed to EKF.'
    elif name == 'static_noise':
        gyro += rng.normal(0, .04, gyro.shape)
        acc += rng.normal(0, .002, acc.shape)
        note = 'Independent seeded white noise, not a measured BMI270 noise model.'
    elif name == 'smooth_rotation_irregular_dt':
        gyro += [.08, -.05, .03] + rng.normal(0, .04, gyro.shape)
        acc += rng.normal(0, .002, acc.shape)
        note = 'Analytic 3D orientation/body rate; alternating 8/12 ms reads.'
    elif name == 'horizontal_acceleration_pulse':
        acc[(t >= 6) & (t < 8), 0] += .35
        note = 'Stationary attitude, 0.35 g translation; norm remains inside 0.9..1.1 g.'
    elif name == 'slow_false_gravity':
        false_angle = np.radians(8.)*np.minimum(t/10, 1)
        acc = np.column_stack((np.zeros_like(t), np.sin(false_angle), np.cos(false_angle)))
        note = ('Adversarial translation f=h_false-h_true; exactly 1 g norm, stationary attitude. '
                'Slow false gravity may be accepted and EKF can be worse than complementary.')
    elif name == 'yaw_bias_unobservable':
        gyro[:, 2] += .15
        note = 'Stationary, residual bias parallel to gravity; no absolute yaw observation.'
    else:
        raise ValueError('Unknown synthetic case: '+str(name))
    # All three filters get the SAME accel initialization, yaw=0 and corrected gyro.
    # Noise on the first accel affects all initial tilts equally; truth is never a seed.
    return t, acc, gyro, truth, note


def error_metrics(q, truth):
    # Quaternion sign invariant geodesic; tilt ignores absolute yaw.
    dot = np.clip(np.abs(np.sum(q*truth, axis=1)), 0., 1.)
    rotation_error = np.degrees(2*np.arccos(dot))
    a = np.array([up_in_body(x) for x in q])
    b = np.array([up_in_body(x) for x in truth])
    tilt_error = np.degrees(np.arccos(np.clip(np.sum(a*b, axis=1), -1., 1.)))
    return dict(rotation_rmse_deg=float(np.sqrt(np.mean(rotation_error**2))),
                rotation_max_deg=float(np.max(rotation_error)),
                tilt_rmse_deg=float(np.sqrt(np.mean(tilt_error**2))),
                tilt_max_deg=float(np.max(tilt_error)))


def compare(t, acc, gyro, truth=None):
    baseline = estimate(t, acc, gyro, kp=2.)
    ekf = estimate_ekf(t, acc, gyro)
    quaternions = {'gyro_only': baseline['q_gyro'], 'complementary': baseline['q'], 'ekf': ekf['q']}
    eulers = {'gyro_only': baseline['euler_gyro'], 'complementary': baseline['euler'], 'ekf': ekf['euler']}
    metrics = {}
    for name, values in eulers.items():
        metrics[name] = dict(final_minus_initial_euler_deg=(values[-1]-values[0]).tolist(),
                             temporal_euler_std_deg=np.std(values, axis=0).tolist(),
                             quaternion_norm_max_error=float(np.max(abs(np.linalg.norm(quaternions[name], axis=1)-1))))
        if truth is not None:
            metrics[name].update(error_metrics(quaternions[name], truth))
    summary = dict(records=len(t), span_s=float(t[-1]-t[0]),
                   metrics=metrics, ekf_update_reasons=dict(Counter(ekf['accel_update_reason'])),
                   final_causal_residual_bias_dps=ekf['residual_bias_dps'][-1].tolist(),
                   covariance_diagonal_min=float(ekf['covariance_diag'].min()),
                   covariance_diagonal_max=float(ekf['covariance_diag'].max()),
                   angle_truth_available=truth is not None)
    return summary, baseline, ekf


def save_csv(path, t, baseline, ekf):
    with path.open('x', encoding='utf-8', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(['t_mcu_relative_s']+
                        [f'{backend}_{axis}_deg' for backend in ('gyro', 'complementary', 'ekf')
                         for axis in ('roll', 'pitch', 'yaw_relative')]+
                        ['ekf_qw','ekf_qx','ekf_qy','ekf_qz']+
                        ['ekf_residual_bias_'+a+'_dps' for a in ('x','y','z')]+
                        ['ekf_P_'+a for a in ('theta_x','theta_y','theta_z','bias_x','bias_y','bias_z')]+
                        ['ekf_gravity_update','ekf_reason','ekf_nis','ekf_innovation_deg'])
        for i, time in enumerate(t):
            writer.writerow([time,*baseline['euler_gyro'][i],*baseline['euler'][i],*ekf['euler'][i],
                             *ekf['q'][i],*ekf['residual_bias_dps'][i],*ekf['covariance_diag'][i],
                             int(ekf['accel_update_accepted'][i]),ekf['accel_update_reason'][i],
                             ekf['nis'][i],ekf['innovation_deg'][i]])


def save_plot(path, t, baseline, ekf, title, truth=None):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from attitude_core import to_euler
    fig, axes = plt.subplots(4, 1, figsize=(11, 10), sharex=True, layout='constrained')
    for i, name in enumerate(('Roll', 'Pitch', 'Yaw relative')):
        for label, values in [('Gyro only',baseline['euler_gyro']),
                              ('Complementary',baseline['euler']), ('EKF',ekf['euler'])]:
            axes[i].plot(t, values[:, i], lw=.9, label=label)
        if truth is not None:
            axes[i].plot(t, to_euler(truth)[:, i], 'k--', lw=1, label='SYNTHETIC truth')
        axes[i].set_ylabel(name+' (deg)');axes[i].grid(alpha=.25)
    for i, name in enumerate(('x','y','z')):
        axes[3].plot(t, ekf['residual_bias_dps'][:,i], label='Residual bias '+name)
    axes[0].legend(fontsize=8);axes[3].legend(fontsize=8)
    axes[3].set_ylabel('deg/s');axes[3].set_xlabel('MCU/synthetic read time (s)')
    axes[3].grid(alpha=.25);fig.suptitle(title,fontsize=11)
    fig.savefig(path,dpi=130);plt.close(fig)


def bank_smoke():
    """Actual encode/decode -> eight independent EKFs -> guarded curve, SYNTHETIC."""
    from attitude8_ekf import SyntheticEKFBank
    from curve_pipeline import process_frame
    from simulate_attitude8 import (SESSION, decoded_roundtrip, raw_frame, scene_layout,
                                   simulated_true_biases, truth_points)
    from curve_geometry import error_metrics as curve_error_metrics
    from dataclasses import replace
    from protocol8 import Status
    cfg = scene_layout()
    bank = SyntheticEKFBank(session_id=SESSION,boot_id=1,biases_dps=simulated_true_biases(),
                            epochs=cfg['orientation_epochs'])
    frames, _, decoder = decoded_roundtrip([raw_frame(k) for k in range(121)])
    counts = Counter();max_node_rmse = 0.
    for frame in frames:
        oriented, _ = bank.update(frame,session_id=SESSION)
        result = process_frame(oriented,cfg);counts[result['status']] += 1
        if result['status'] == 'OK':
            points, _ = truth_points(frame,cfg)
            metrics = curve_error_metrics(result['points_m'],points)
            max_node_rmse = max(max_node_rmse,metrics['node_rmse_mm'])
    frame = raw_frame(121);nodes=list(frame.nodes)
    nodes[3] = replace(nodes[3],status=Status.OFFLINE,axes=(0,)*6,sensor_time=0)
    missing,_ = bank.update(replace(frame,nodes=tuple(nodes)),session_id=SESSION)
    blocked = process_frame(missing,cfg)
    return dict(mode='SYNTHETIC',backend=BACKEND,valid_curve_status_counts=dict(counts),
                decoder=decoder, max_discrete_node_rmse_mm=max_node_rmse,
                dropout_status=blocked['status'],dropout_points=len(blocked['points_m']),
                note='Known synthetic mounting/common heading, 7 x 5 cm. Not physical geometry, skin, ADC sync or 8 SPI.')


def write_result(out, build):
    out = Path(out)
    if out.exists():
        raise FileExistsError('Choose a new output directory; existing results are kept')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='ekf-stage-',dir=out.parent) as tmp:
        stage=Path(tmp)/'result';stage.mkdir()
        summary=build(stage)
        (stage/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
        sections=[]
        for path in sorted(stage.glob('*.png')):
            encoded=base64.b64encode(path.read_bytes()).decode('ascii')
            sections.append('<h2>'+html.escape(path.stem)+'</h2><img style="width:100%;max-width:1100px" src="data:image/png;base64,'+encoded+'">')
        (stage/'comparison.html').write_text('<!doctype html><meta charset="utf-8"><title>B4.8 EKF comparison</title>'
            '<body style="font-family:system-ui;margin:24px"><h1>B4.8 / '+html.escape(summary['mode'])+'</h1>'
            '<p>PC offline. Six axes: no absolute yaw; no independent angle truth for captures. '
            'Temporal variation is not accuracy. All filters use identical inputs and initialization.</p>'
            +''.join(sections)+'<details><summary>Summary / settings / limitations</summary><pre style="white-space:pre-wrap">'
            +html.escape(json.dumps(summary,indent=2,ensure_ascii=False))+'</pre></details></body>',encoding='utf-8')
        if out.exists():raise FileExistsError('Output appeared during processing')
        stage.rename(out)
    return summary


def settings(mode):
    return dict(schema='tung.ekf_comparison.v1',status='complete',mode=mode,backend=BACKEND,
                ekf_config=asdict(EKFConfig()),complementary_kp_per_s=2.,numpy_version=np.__version__,
                input_gyro='Fixed independently calibrated session bias removed exactly once before all filters',
                initialization='Same first-accel tilt and zero-yaw convention; no truth quaternion seed',
                tuning='Defaults fixed before scoring; no automatic optimization or retrospective bias fit',
                evaluation_scope='Development/regression cases, not a blinded held-out performance study; gain constraint revised after diagnostics',
                limitations=['No absolute yaw, position or skin-slip correction.',
                    'Normalized acceleration is not always gravity; slow linear acceleration can defeat gates.',
                    'Noise/covariance defaults are engineering assumptions, not calibrated confidence intervals.',
                    'No quantitative phase-lag, thermal model, correlated-noise calibration or physical 8-SPI test yet.'])


def demo(out, plot=True):
    def build(stage):
        summary=settings('SYNTHETIC');summary['seed']=27048;summary['cases']={}
        for name in ('static_residual_bias','static_noise','smooth_rotation_irregular_dt',
                     'horizontal_acceleration_pulse','slow_false_gravity','yaw_bias_unobservable'):
            t,acc,gyro,truth,note=synthetic_case(name)
            case,baseline,ekf=compare(t,acc,gyro,truth);case['note']=note
            summary['cases'][name]=case
            save_csv(stage/(name+'.csv'),t,baseline,ekf)
            if plot:save_plot(stage/(name+'.png'),t,baseline,ekf,'SYNTHETIC / '+name,truth)
        summary['eight_node_pipeline']=bank_smoke()
        return summary
    return write_result(out,build)


def capture(csv_path,out,plot=True):
    from attitude_crc import checked_n0
    def build(stage):
        rows,t,acc,gyro,meta,review=checked_n0(csv_path)
        result,baseline,ekf=compare(t,acc,gyro)
        summary=settings('ONE_NODE_CAPTURE_NO_ANGLE_TRUTH');summary.update(result)
        summary.update(input_files=review['files'],source_session_id=meta['session_id'],
                       source_boot_id=meta['boot_id'],fixed_session_bias_dps=meta['bias_dps'],
                       transport_pass=all(review['recomputed_run_gates'].values()),
                       timebase='MCU read-begin, not ADC or host arrival timestamp',
                       interpretation='Temporal std/change describe this record; not noise unless static, not angular error/RMSE.')
        (stage/'transport_review.json').write_text(json.dumps(review,indent=2,allow_nan=False)+'\n',encoding='utf-8')
        save_csv(stage/'filter_comparison.csv',t,baseline,ekf)
        if plot:save_plot(stage/'filter_comparison.png',t,baseline,ekf,'ONE I2C N0 / no independent angle truth')
        return summary
    return write_result(out,build)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    for name in ('demo','capture'):
        command=sub.add_parser(name)
        if name=='capture':command.add_argument('csv',type=Path)
        command.add_argument('--out',type=Path,required=True)
        command.add_argument('--no-plot',action='store_true')
    args=parser.parse_args()
    try:
        summary=demo(args.out,not args.no_plot) if args.command=='demo' else capture(args.csv,args.out,not args.no_plot)
    except (OSError,ValueError,KeyError,AssertionError) as error:
        parser.exit(1,'ERROR: '+str(error)+'\n')
    print(json.dumps(dict(status=summary['status'],mode=summary['mode'],backend=BACKEND),indent=2))
    print('SAVED:',args.out)
    print('Open comparison.html. No COM connection or firmware upload was performed.')


if __name__=='__main__':main()
