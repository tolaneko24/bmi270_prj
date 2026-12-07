"""B4.7.2: SYNTHETIC raw counts -> CRC decode -> 8 filters -> curve preview.

No COM access or firmware upload. All dimensions, bias data and external heading
calibrations here are simulated. This program refuses an existing output folder.
"""
import argparse
from collections import Counter
import contextlib
import csv
from dataclasses import replace
import io
import json
import math
from pathlib import Path

import numpy as np

from attitude8 import SyntheticAttitudeBank
from curve8 import evaluated_scene, layout, write_bundle
from curve_geometry import qconjugate, qmul
from protocol8 import Frame, Node, Status, StreamDecoder, encode

ACC_SCALE = 8192.
GYRO_SCALE = 65.536
SAMPLE_US = 10000
BOOT = 1
SESSION = 'synthetic-ahrs8-demo'


def reference_quaternion(roll, pitch, yaw):
    """Analytic trajectory oracle; does not call the estimator integrator."""
    cr, sr = math.cos(roll / 2), math.sin(roll / 2)
    cp, sp = math.cos(pitch / 2), math.sin(pitch / 2)
    cy, sy = math.cos(yaw / 2), math.sin(yaw / 2)
    return [cr * cp * cy + sr * sp * sy, sr * cp * cy - cr * sp * sy,
            cr * sp * cy + sr * cp * sy, cr * cp * sy - sr * sp * cy]


def rotation(q):
    w, x, y, z = np.asarray(q, dtype=float)
    return np.array([[1 - 2*(y*y + z*z), 2*(x*y - w*z), 2*(x*z + w*y)],
                     [2*(x*y + w*z), 1 - 2*(x*x + z*z), 2*(y*z - w*x)],
                     [2*(x*z - w*y), 2*(y*z + w*x), 1 - 2*(x*x + y*y)]])


def trajectory(node_id, t):
    """Smooth independent Euler trajectories and exact body angular rates.

    Acceleration is gravity only, i.e. an ideal attitude signal. Translational
    acceleration, tissue slip, thermal drift and bus timing are NOT modeled.
    """
    t = max(0., t)
    w = math.pi / 2
    excursion = (1 - math.cos(w*t)) / 2
    derivative = w * math.sin(w*t) / 2
    amplitudes = np.array([.12 + .015*node_id, -.24 + .055*node_id,
                           .08 + .025*node_id])
    initial = np.array([.035*node_id, -.21 + .06*node_id, .09*node_id])
    roll, pitch, yaw = initial + amplitudes*excursion
    rd, pd, yd = amplitudes*derivative
    body_rates = [rd - yd*math.sin(pitch),
                  pd*math.cos(roll) + yd*math.sin(roll)*math.cos(pitch),
                  -pd*math.sin(roll) + yd*math.cos(roll)*math.cos(pitch)]
    q_ws = reference_quaternion(roll, pitch, yaw)
    specific_force = rotation(q_ws).T @ np.array([0., 0., 1.])
    return q_ws, specific_force, np.degrees(body_rates)


def simulated_true_biases():
    return np.array([[-.08 - .025*i, -.35 + .02*i, -.16 + .013*i] for i in range(8)])


def calibration_data(samples=600):
    """Independent static fit/verify windows, 6 simulated seconds each at 100 Hz.

    These short synthetic windows are NOT replacements for the physical 60 s
    calibration and 60 s verification. All raw counts are retained in output.
    """
    rng = np.random.default_rng(270)
    fit, verify, reports, estimates = [], [], [], []
    for identity, bias in enumerate(simulated_true_biases()):
        gravity = trajectory(identity, 0.)[1]
        windows = []
        for _ in range(2):
            acc = gravity + rng.normal(0., .0005, (samples, 3))
            gyro = bias + rng.normal(0., .02, (samples, 3))
            windows.append(np.rint(np.column_stack([acc*ACC_SCALE, gyro*GYRO_SCALE])).astype(int))
        estimate = windows[0][:, 3:].mean(axis=0) / GYRO_SCALE
        residual = windows[1][:, 3:] / GYRO_SCALE - estimate
        norm = np.linalg.norm(windows[1][:, :3] / ACC_SCALE, axis=1)
        gate = bool(np.max(np.abs(residual.mean(axis=0))) < .05
                    and np.max(residual.std(axis=0, ddof=1)) < .1
                    and abs(norm.mean() - 1.) < .05 and norm.std(ddof=1) < .01)
        reports.append(dict(node_id=identity, bias_dps=estimate.tolist(),
                            residual_dps=residual.mean(axis=0).tolist(),
                            verify_std_dps=residual.std(axis=0, ddof=1).tolist(),
                            fit_samples=samples, verify_samples=samples, pass_synthetic_verify=gate))
        fit.append(windows[0].tolist())
        verify.append(windows[1].tolist())
        estimates.append(estimate.tolist())
    return dict(mode='SYNTHETIC', samples_per_window=samples,
                simulated_window_seconds=samples*.01, raw_axes_unit='int16_counts',
                accel_counts_per_g=ACC_SCALE, gyro_counts_per_dps=GYRO_SCALE,
                fit_axes_by_node=fit, verify_axes_by_node=verify,
                reports=reports), estimates


def scene_layout():
    cfg = layout('SYNTHETIC', SESSION, BOOT)
    cfg['world_frame_id'] = 'W-synthetic-known-external-reference'
    cfg['orientation_epochs'] = [f'synthetic-N{i}-epoch0' for i in range(8)]
    for i in range(8):
        q_ws, gravity, _ = trajectory(i, 0.)
        q_bs0 = reference_quaternion(math.atan2(gravity[1], gravity[2]),
                                     math.atan2(-gravity[0], math.hypot(gravity[1], gravity[2])), 0.)
        # Known external reference in simulation, never an estimator truth seed.
        # Initial tilt is still estimated from quantized accelerometer counts.
        cfg['q_wb_by_node'][i] = qmul(q_ws, qconjugate(q_bs0))
        cfg['q_sc_by_node'][i] = reference_quaternion(.03*i, .02*i, .6 if i == 3 else 0.)
    return cfg


def make_bank(biases, cfg):
    return SyntheticAttitudeBank(session_id=cfg['session_id'], boot_id=cfg['boot_id'],
                                 biases_dps=biases, epochs=cfg['orientation_epochs'])


def raw_frame(index, *, noise=True):
    rng = np.random.default_rng(10000 + index)
    start = 1000000 + index*SAMPLE_US
    nodes = []
    for i, bias in enumerate(simulated_true_biases()):
        read = start + 100*i
        _, acc, gyro = trajectory(i, max(0., (read - 1001000)*1e-6))
        if noise:
            acc = acc + rng.normal(0., .0004, 3)
            gyro = gyro + rng.normal(0., .015, 3)
        axes = tuple(int(x) for x in np.rint(np.r_[acc*ACC_SCALE, (gyro + bias)*GYRO_SCALE]))
        nodes.append(Node(i, Status.OK, 0, index + 1, read,
                          int(read / 39.0625) & 0xffffff, axes))
    return Frame(index, BOOT, start, True, tuple(nodes))


def decoded_roundtrip(frames):
    wire = b''.join(encode(frame) for frame in frames)
    decoder = StreamDecoder()
    decoded = []
    for position in range(0, len(wire), 137):
        decoded.extend(decoder.feed(wire[position:position + 137]))
    decoder.finish()
    if decoded != frames or decoder.stats['rejected'] or decoder.stats['truncated_eof']:
        raise ValueError('SYNTHETIC protocol roundtrip failed')
    return decoded, wire, dict(decoder.stats)


def truth_points(frame, cfg):
    tangents, rotations = [], []
    by_id = {node.node_id: node for node in frame.nodes}
    for identity in cfg['node_order']:
        t = max(0., (by_id[identity].t_read_us - 1001000)*1e-6)
        R = rotation(trajectory(identity, t)[0])
        rotations.append(R)
        tangents.append(R @ rotation(cfg['q_sc_by_node'][identity]) @ [1., 0., 0.])
    # Exact discrete trapezoidal model reference, not a continuous-shape oracle.
    points = [np.zeros(3)]
    for i, distance in enumerate(cfg['distances_m']):
        points.append(points[-1] + distance*(tangents[i] + tangents[i+1])/2)
    return np.asarray(points), rotations


def make_scene(kind, biases, count=81):
    cfg = scene_layout()
    bank = make_bank(biases, cfg)
    frames = [raw_frame(i) for i in range(count)]
    if kind == 'missing_node':
        raw = frames[30].nodes[4]
        nodes = list(frames[30].nodes)
        nodes[4] = replace(raw, status=Status.OFFLINE, sensor_time=0, axes=(0,)*6)
        frames[30] = replace(frames[30], nodes=tuple(nodes))
    if kind == 'node_read_gap':
        nodes = list(frames[30].nodes)
        nodes[2] = replace(nodes[2], read_seq=nodes[2].read_seq + 1)
        frames[30] = replace(frames[30], nodes=tuple(nodes))
    decoded, wire, decoder_stats = decoded_roundtrip(frames)
    orientations, diagnostics, angular_errors = [], [], []
    for index, frame in enumerate(decoded):
        if kind in ('restart_old_heading', 'recalibrated_restart') and index == 30:
            bank.restart_node(4, bias_dps=biases[4], epoch='synthetic-N4-epoch1')
            if kind == 'recalibrated_restart':
                q_ws, gravity, _ = trajectory(4, (frame.nodes[4].t_read_us - 1001000)*1e-6)
                ideal_tilt = reference_quaternion(math.atan2(gravity[1], gravity[2]),
                                                   math.atan2(-gravity[0], math.hypot(gravity[1], gravity[2])), 0.)
                cfg['orientation_epochs'][4] = 'synthetic-N4-epoch1'
                cfg['q_wb_by_node'][4] = qmul(q_ws, qconjugate(ideal_tilt))
        orient, diag = bank.update(frame, session_id=SESSION)
        diagnostics.append(dict(frame_seq=frame.frame_seq, nodes=diag))
        if kind == 'recalibrated_restart' and index < 30:
            continue  # Retained raw prefix establishes the other seven filter states.
        points, truth_rotations = truth_points(frame, cfg)
        orient['truth_nodes_m'] = points.tolist()
        orient['truth_curve_m'] = points.tolist()
        for node in orient['nodes']:
            i = node['node_id']
            if node['status'] != 'OK' or node['orientation_epoch'] != cfg['orientation_epochs'][i]:
                continue
            R = rotation(cfg['q_wb_by_node'][i]) @ rotation(node['q_bs'])
            cosine = np.clip((np.trace(R.T @ truth_rotations[i]) - 1)/2, -1., 1.)
            angular_errors.append(math.degrees(math.acos(float(cosine))))
        orientations.append(orient)
    notes = {
        'clean': 'Raw counts → CRC decode → 8 independent filters. Gravity-only simulation; known external heading/mount.',
        'missing_node': 'N4 OFFLINE at frame 30; later valid counts do not restore an unknown orientation interval.',
        'node_read_gap': 'N2 read sequence gap at frame 30; only N2 is latched invalid.',
        'restart_old_heading': 'N4 explicitly restarted at frame 30; old heading epoch must reject geometry.',
        'recalibrated_restart': 'New N4 epoch plus known SYNTHETIC external alignment at frame 30 restores geometry. Raw warmup prefix retained.',
    }
    scene = evaluated_scene(kind, orientations, cfg, notes[kind])
    errors = [max(math.dist(a, b) for a, b in zip(view['points_m'], orient['truth_nodes_m']))*1000
              for view, orient in zip(scene['results'], orientations) if view['status'] == 'OK']
    stats = dict(mode='SYNTHETIC', frames=len(orientations), raw_frames=count, raw_node_records=count*8,
                 status_counts=dict(Counter(r['status'] for r in scene['results'])),
                 max_orientation_error_deg=max(angular_errors, default=None),
                 max_node_error_mm=max(errors, default=None), decoder=decoder_stats)
    return scene, dict(wire=wire, diagnostics=diagnostics, stats=stats)


def global_fault_checks(biases):
    results = {}
    for fault in ('measured_source', 'boot_change', 'session_change', 'frame_gap', 'time_reversal'):
        cfg = scene_layout()
        bank = make_bank(biases, cfg)
        bank.update(raw_frame(0), session_id=SESSION)
        frame, session = raw_frame(1), SESSION
        if fault == 'measured_source': frame = replace(frame, synthetic=False)
        if fault == 'boot_change': frame = replace(frame, boot_id=BOOT + 1)
        if fault == 'session_change': session = 'another-context'
        if fault == 'frame_gap': frame = replace(frame, frame_seq=5)
        if fault == 'time_reversal': frame = replace(frame, t_frame_us=1000000)
        try:
            bank.update(frame, session_id=session)
        except ValueError as error:
            reason = str(error)
        else:
            reason = None
        try:
            bank.update(raw_frame(2), session_id=SESSION)
        except ValueError as error:
            remains_blocked = str(error).startswith('STREAM_BLOCKED')
        else:
            remains_blocked = False
        results[fault] = dict(rejected=reason is not None, reason=reason,
                              remains_blocked=remains_blocked)
    return results


def build_demo():
    calibration, biases = calibration_data()
    scenes, artifacts = [], {}
    for kind in ('clean', 'missing_node', 'node_read_gap', 'restart_old_heading', 'recalibrated_restart'):
        scene, artifact = make_scene(kind, biases, count=401 if kind == 'clean' else 81)
        scenes.append(scene)
        artifacts[kind] = artifact
    checks = global_fault_checks(biases)
    clean = artifacts['clean']['stats']
    faults_ok = all(
        all(r['status'] == 'OK' for r in scene['results'][:30])
        and all(r['status'] == ('CALIBRATION_EPOCH_MISMATCH' if scene['name'] == 'restart_old_heading'
                               else 'INSUFFICIENT_NODES') for r in scene['results'][30:])
        and all(not r['points_m'] for r in scene['results'][30:])
        for scene in scenes[1:4])
    gates = dict(independent_bias_verify=all(r['pass_synthetic_verify'] for r in calibration['reports']),
                 clean_all_frames_valid=clean['status_counts'] == {'OK': 401},
                 synthetic_orientation_error_under_0_5_deg=clean['max_orientation_error_deg'] < .5,
                 synthetic_discrete_curve_error_under_3_mm=clean['max_node_error_mm'] < 3.,
                 node_faults_clear_curve_and_latch=faults_ok,
                 explicit_synthetic_recalibration_restores_curve=artifacts['recalibrated_restart']['stats']['status_counts'] == {'OK': 51},
                 global_faults_block_stream=all(v['rejected'] and v['remains_blocked'] for v in checks.values()))
    summary = dict(stage='B4.7.2', mode='SYNTHETIC', pass_synthetic_pipeline=all(gates.values()),
                   gates=gates, scenes={k: v['stats'] for k, v in artifacts.items()}, global_fault_checks=checks,
                   hardware_eight_node_validated=False, spi_tested=False, kalman_implemented=False,
                   simulated_bias_window_s=6., physical_bias_protocol_changed=False,
                   error_scope='Known analytic attitude and discrete trapezoidal curve in an idealized simulation only',
                   limitations=['No translational acceleration, tissue slip or temperature model',
                                'Common heading and mounting supplied by known synthetic external reference',
                                'Read times are simulated; no ADC synchronization or bus-throughput evidence',
                                'Node restart requires a new epoch and explicit external heading recalibration'])
    return scenes, artifacts, calibration, summary


def write_demo(out):
    out = Path(out)
    if out.exists():
        raise FileExistsError('Choose a new output folder; no overwrite')
    scenes, artifacts, calibration, summary = build_demo()
    if not summary['pass_synthetic_pipeline']:
        raise ValueError('Synthetic checks failed: ' + json.dumps(summary['gates']))
    with contextlib.redirect_stdout(io.StringIO()):
        bridge = write_bundle(scenes, out, 'SYNTHETIC',
                              dict(stage='B4.7.2', input='synthetic raw counts decoded through protocol8 CRC',
                                   estimator='eight independent host complementary filters'))
    # Reuse the tested renderer; adapt only captions and initial selection for
    # the raw->AHRS demo. Exact matches fail visibly if the shared template changes.
    html_path = out/'curve8_pipeline.html'
    html = html_path.read_text(encoding='utf-8')
    captions = {
        'Tung — B4.7 orientation → curve': 'Tung — B4.7.2 SYNTHETIC raw → 8 AHRS → curve',
        '<h1>Hướng các node → đường cong 3D</h1>': '<h1>B4.7.2 · Dữ liệu 6 trục → 8 hướng quay → đường cong</h1>',
        'Nét đứt xám: tham chiếu giải tích, chỉ có trong SYNTHETIC.':
            'Nét đứt xám: tham chiếu của mô hình rời rạc đã biết, chỉ có trong SYNTHETIC.',
        'Sai lệch mm của demo là sai lệch tích phân hình học với hướng lý tưởng, không phải độ chính xác BMI270.':
            'Sai lệch mm ở đây so với mô hình rời rạc dùng hướng lý tưởng; gồm sai lệch ước lượng hướng trong mô phỏng. Đây chưa phải độ chính xác BMI270.',
        'let sceneIndex=DATA.scenes.length>1?1:0': 'let sceneIndex=0',
        'index=Math.floor(current().results.length/2)': 'index=0',
        'Bản xem offline. Không truy cập COM, không nạp ESP32, không lấy dữ liệu mạng.':
            'Bản xem offline B4.7.2. Mỗi frame mô phỏng cách nhau 10 ms; phát chậm 120 ms/frame để quan sát. Không truy cập COM, không nạp ESP32, không lấy dữ liệu mạng.',
    }
    for old, new in captions.items():
        if old not in html:
            raise ValueError('Shared preview template changed; caption adaptation needs review')
        html = html.replace(old, new)
    html_path.write_text(html, encoding='utf-8')
    summary.update(scene_count=bridge['scene_count'], frames=bridge['frames'], status_counts=bridge['status_counts'])
    summary['raw_frames_processed'] = sum(a['stats']['raw_frames'] for a in artifacts.values())
    summary['raw_node_records_processed'] = summary['raw_frames_processed']*8
    (out/'summary.json').write_text(json.dumps(summary, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    (out/'calibration_SYNTHETIC.json').write_text(json.dumps(calibration, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    for scene in scenes:
        artifact = artifacts[scene['name']]
        folder = out/scene['name']
        folder.mkdir()
        (folder/'raw8_SYNTHETIC.serial.bin').write_bytes(artifact['wire'])
        (folder/'diagnostics.jsonl').write_text(''.join(json.dumps(d) + '\n' for d in artifact['diagnostics']), encoding='utf-8')
        with (folder/'attitude8_SYNTHETIC.csv').open('w', encoding='utf-8', newline='') as stream:
            writer = csv.writer(stream)
            writer.writerow(['mode', 'frame_seq', 'node_id', 'status', 't_read_us', 'orientation_epoch', 'qw', 'qx', 'qy', 'qz'])
            for frame in scene['frames']:
                for node in frame['nodes']:
                    writer.writerow(['SYNTHETIC', frame['frame_seq'], node['node_id'], node['status'],
                                     node['t_read_us'], node['orientation_epoch'], *(node['q_bs'] or ['']*4)])
    print('=== TUNG / B4.7.2 / SYNTHETIC ONLY ===')
    print('Khong ket noi COM; khong doi day, khong nap firmware.')
    print(json.dumps(summary, indent=2, allow_nan=False))
    print('SAVED:', out/'curve8_pipeline.html')
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error('Output folder exists; use a new suffix such as _02')
    write_demo(args.out)


if __name__ == '__main__':
    main()
