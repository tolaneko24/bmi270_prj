"""Synthetic multi-node processing tests; no hardware or absolute-heading claim."""
import contextlib
from dataclasses import replace
import io
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from attitude8 import SyntheticAttitudeBank
from attitude_core import estimate
from curve_pipeline import process_frame
from protocol8 import Frame, Node, Status, StreamDecoder, cobs_decode, cobs_encode, encode
from simulate_attitude8 import (ACC_SCALE, GYRO_SCALE, SESSION, build_demo,
                                calibration_data, make_bank, raw_frame, rotation,
                                scene_layout, simulated_true_biases, trajectory, write_demo)


class BankTests(unittest.TestCase):
    def bank(self):
        return make_bank(simulated_true_biases(), scene_layout())

    def test_each_node_matches_batch_math_with_its_own_bias_and_clock(self):
        bank = self.bank()
        frames = []
        for k in range(81):
            frame = raw_frame(k)
            # Each node has a different dt; a shared frame dt would fail parity.
            nodes = tuple(replace(n, t_read_us=n.t_read_us + k*n.node_id*3) for n in frame.nodes)
            frames.append(replace(frame, nodes=nodes))
        outputs = [bank.update(f, session_id=SESSION)[0] for f in frames]
        for i in range(8):
            times = np.array([f.nodes[i].t_read_us for f in frames]) * 1e-6
            axes = np.array([f.nodes[i].axes for f in frames])
            expected = estimate(times, axes[:, :3]/ACC_SCALE,
                                axes[:, 3:]/GYRO_SCALE - simulated_true_biases()[i])
            np.testing.assert_allclose([o['nodes'][i]['q_bs'] for o in outputs],
                                       expected['q'], atol=2e-12, rtol=2e-12)

    def test_eight_distinct_constant_yaw_rates_have_analytic_angles(self):
        bank = make_bank(np.zeros((8, 3)), scene_layout())
        for k in range(101):
            nodes = tuple(Node(i, 0, 0, k + 1, 1000000+k*10000+i*100, 0,
                               (0, 0, 8192, 0, 0, round((i+1)*15*GYRO_SCALE))) for i in range(8))
            orient, _ = bank.update(Frame(k, 1, 1000000+k*10000, True, nodes), session_id=SESSION)
        for i, node in enumerate(orient['nodes']):
            R = rotation(node['q_bs'])
            yaw = math.degrees(math.atan2(R[1, 0], R[0, 0]))
            expected = round((i+1)*15*GYRO_SCALE)/GYRO_SCALE
            self.assertAlmostEqual(yaw, expected, places=9)

    def test_bias_subtracted_exactly_once_and_input_configuration_is_copied(self):
        bias = np.tile(np.array([1., 2., 3.])/GYRO_SCALE, (8, 1))
        bank = make_bank(bias, scene_layout())
        bias[:] = 999  # Cannot mutate a running context through caller-owned memory.
        for k in range(4):
            nodes = tuple(Node(i, 0, 0, k+1, 1000000+k*10000+i*100, 0,
                               (0, 0, 8192, 1, 2, 3)) for i in range(8))
            orient, _ = bank.update(Frame(k, 1, 1000000+k*10000, True, nodes), session_id=SESSION)
        for node in orient['nodes']:
            np.testing.assert_allclose(node['q_bs'], [1., 0., 0., 0.], atol=1e-15)

    def test_reordered_records_are_mapped_by_id(self):
        a, b = self.bank(), self.bank()
        for k in range(5):
            frame = raw_frame(k)
            x = a.update(frame, session_id=SESSION)[0]
            y = b.update(replace(frame, nodes=frame.nodes[::-1]), session_id=SESSION)[0]
            self.assertEqual(x, y)

    def test_dropout_clears_one_node_and_does_not_change_other_filters(self):
        a, reference = self.bank(), self.bank()
        for k in range(5):
            raw = raw_frame(k)
            altered = raw
            if k == 2:
                nodes = list(raw.nodes)
                nodes[4] = replace(nodes[4], status=Status.OFFLINE, axes=(0,)*6, sensor_time=0)
                altered = replace(raw, nodes=tuple(nodes))
            result, _ = a.update(altered, session_id=SESSION)
            clean, _ = reference.update(raw, session_id=SESSION)
            for i in range(8):
                if i != 4:
                    self.assertEqual(result['nodes'][i], clean['nodes'][i])
            if k >= 2:
                self.assertIsNone(result['nodes'][4]['q_bs'])
                self.assertIsNone(a.filters[4].q)
                curve = process_frame(result, scene_layout())
                self.assertEqual(curve['status'], 'INSUFFICIENT_NODES')
                self.assertEqual(curve['points_m'], [])

    def test_local_sequence_time_rail_and_zero_acc_faults_latch(self):
        for kind in ('seq', 'duplicate_time', 'long_time_gap', 'rail', 'zero', 'not_ready'):
            with self.subTest(kind=kind):
                bank = self.bank()
                bank.update(raw_frame(0), session_id=SESSION)
                frame = raw_frame(1)
                nodes = list(frame.nodes)
                node = nodes[3]
                if kind == 'seq': node = replace(node, read_seq=8)
                if kind == 'duplicate_time': node = replace(node, t_read_us=1010000, read_seq=2)
                if kind == 'long_time_gap': node = replace(node, t_read_us=node.t_read_us+60000)
                if kind == 'rail': node = replace(node, axes=(32767, 0, 8192, 0, 0, 0))
                if kind == 'zero': node = replace(node, axes=(0,)*6)
                if kind == 'not_ready': node = replace(node, status=Status.NOT_READY, axes=(0,)*6, sensor_time=0)
                # At the second frame N3 normally reads 1,010,300 us. Use its
                # previous 1,000,300 us by shifting batch start to keep format valid.
                if kind == 'duplicate_time':
                    node = replace(node, t_read_us=1000300)
                    frame = replace(frame, t_frame_us=1000001)
                nodes[3] = node
                result, _ = bank.update(replace(frame, nodes=tuple(nodes)), session_id=SESSION)
                self.assertEqual(result['nodes'][3]['status'], 'INVALID')
                later, _ = bank.update(raw_frame(2), session_id=SESSION)
                self.assertIsNone(later['nodes'][3]['q_bs'])
                self.assertTrue(all(n['status'] == 'OK' for n in later['nodes'] if n['node_id'] != 3))

    def test_source_boot_session_and_frame_changes_block_entire_stream(self):
        for kind in ('measured', 'boot', 'session', 'seq', 'time', 'duplicate_id'):
            bank = self.bank()
            bank.update(raw_frame(0), session_id=SESSION)
            frame, session = raw_frame(1), SESSION
            if kind == 'measured': frame = replace(frame, synthetic=False)
            if kind == 'boot': frame = replace(frame, boot_id=2)
            if kind == 'session': session = 'new-session'
            if kind == 'seq': frame = replace(frame, frame_seq=9)
            if kind == 'time': frame = replace(frame, t_frame_us=1000000)
            if kind == 'duplicate_id': frame = replace(frame, nodes=frame.nodes[:-1]+(frame.nodes[0],))
            with self.assertRaises(ValueError): bank.update(frame, session_id=session)
            self.assertTrue(all(t.q is None for t in bank.filters))
            with self.assertRaisesRegex(ValueError, 'STREAM_BLOCKED'):
                bank.update(raw_frame(2), session_id=SESSION)
            with self.assertRaisesRegex(ValueError, 'STREAM_BLOCKED'):
                bank.restart_node(0, bias_dps=[0, 0, 0], epoch='new')

    def test_explicit_restart_invalidates_old_heading_and_cannot_reuse_epoch(self):
        cfg = scene_layout()
        bank = self.bank()
        bank.update(raw_frame(0), session_id=SESSION)
        old = cfg['orientation_epochs'][4]
        with self.assertRaises(ValueError): bank.restart_node(4, bias_dps=[0]*3, epoch=old)
        bank.restart_node(4, bias_dps=simulated_true_biases()[4], epoch='new-reference')
        orient, _ = bank.update(raw_frame(1), session_id=SESSION)
        result = process_frame(orient, cfg)
        self.assertEqual(result['status'], 'CALIBRATION_EPOCH_MISMATCH')
        self.assertEqual(result['points_m'], [])
        with self.assertRaises(ValueError): bank.restart_node(4, bias_dps=[0]*3, epoch=old)
        with self.assertRaises(ValueError): bank.restart_node(4, bias_dps=[0]*3, epoch='new-reference')

    def test_frame_and_node_uint32_sequence_wrap_is_accepted(self):
        bank = self.bank()
        first, second = raw_frame(0), raw_frame(1)
        first = replace(first, frame_seq=0xffffffff,
                        nodes=tuple(replace(n, read_seq=0xffffffff) for n in first.nodes))
        second = replace(second, frame_seq=0,
                         nodes=tuple(replace(n, read_seq=0) for n in second.nodes))
        bank.update(first, session_id=SESSION)
        orient, _ = bank.update(second, session_id=SESSION)
        self.assertTrue(all(n['status'] == 'OK' for n in orient['nodes']))

    def test_crc_rejection_leads_to_visible_frame_gap_not_silent_integration(self):
        frames = [raw_frame(k) for k in range(3)]
        corrupt = bytearray(cobs_decode(encode(frames[1])[:-1]))
        corrupt[60] ^= 1
        wire = encode(frames[0]) + cobs_encode(corrupt) + b'\0' + encode(frames[2])
        decoder = StreamDecoder()
        decoded = decoder.feed(wire)
        decoder.finish()
        self.assertEqual(decoder.stats['crc_errors'], 1)
        self.assertEqual([f.frame_seq for f in decoded], [0, 2])
        bank = self.bank()
        bank.update(decoded[0], session_id=SESSION)
        with self.assertRaisesRegex(ValueError, 'FRAME_SEQUENCE_GAP'):
            bank.update(decoded[1], session_id=SESSION)

    def test_invalid_bank_configuration_is_rejected(self):
        config = dict(session_id=SESSION, boot_id=1, biases_dps=np.zeros((8, 3)),
                      epochs=[str(i) for i in range(8)])
        for field, value in [('biases_dps', [[0, 0, 0]]), ('biases_dps', np.full((8, 3), np.nan)),
                             ('accel_counts_per_g', 0), ('gyro_counts_per_dps', float('inf')),
                             ('kp', -1), ('boot_id', True), ('epochs', ['']*8)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                SyntheticAttitudeBank(**dict(config, **{field: value}))


class DemoTests(unittest.TestCase):
    def test_analytic_body_rate_oracle_agrees_with_matrix_derivative(self):
        # R^T dR/dt = skew(omega_body), independent of quaternion propagation.
        for i in range(8):
            t, h = 1.234, 1e-6
            q, _, rates = trajectory(i, t)
            derivative = (rotation(trajectory(i, t+h)[0]) - rotation(trajectory(i, t-h)[0]))/(2*h)
            skew = rotation(q).T @ derivative
            measured = np.array([skew[2, 1], skew[0, 2], skew[1, 0]])
            np.testing.assert_allclose(measured, np.radians(rates), atol=1e-9, rtol=1e-8)

    def test_bias_fit_and_verification_use_separate_retained_windows(self):
        data, estimates = calibration_data()
        for i, report in enumerate(data['reports']):
            fit = np.array(data['fit_axes_by_node'][i])[:, 3:]/GYRO_SCALE
            verify = np.array(data['verify_axes_by_node'][i])[:, 3:]/GYRO_SCALE
            self.assertFalse(np.array_equal(fit, verify))
            np.testing.assert_allclose(estimates[i], fit.mean(axis=0), atol=1e-15)
            np.testing.assert_allclose(report['residual_dps'], (verify-estimates[i]).mean(axis=0), atol=1e-15)
            self.assertTrue(report['pass_synthetic_verify'])

    def test_clean_accuracy_and_faults_are_scoped_to_simulation(self):
        scenes, artifacts, calibration, summary = build_demo()
        self.assertTrue(summary['pass_synthetic_pipeline'])
        self.assertEqual(len(scenes), 5)
        self.assertFalse(summary['hardware_eight_node_validated'])
        self.assertFalse(summary['spi_tested'])
        self.assertFalse(summary['kalman_implemented'])
        self.assertEqual(artifacts['clean']['stats']['status_counts'], {'OK': 401})
        self.assertEqual(artifacts['recalibrated_restart']['stats']['status_counts'], {'OK': 51})
        for scene in scenes:
            for result in scene['results']:
                if result['status'] != 'OK': self.assertEqual(result['points_m'], [])

    def test_output_records_labels_raw_roundtrip_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)/'synthetic'
            with contextlib.redirect_stdout(io.StringIO()):
                summary = write_demo(out)
            self.assertEqual(summary['frames'], 695)
            self.assertEqual(summary['status_counts'], {'OK': 542, 'INSUFFICIENT_NODES': 102, 'CALIBRATION_EPOCH_MISMATCH': 51})
            self.assertTrue((out/'calibration_SYNTHETIC.json').exists())
            for name, stats in summary['scenes'].items():
                decoder = StreamDecoder()
                decoded = decoder.feed((out/name/'raw8_SYNTHETIC.serial.bin').read_bytes())
                decoder.finish()
                self.assertEqual(len(decoded), stats['raw_frames'])
                self.assertTrue(all(frame.synthetic for frame in decoded))
            before = (out/'summary.json').read_bytes()
            with self.assertRaises(FileExistsError): write_demo(out)
            self.assertEqual(before, (out/'summary.json').read_bytes())

    @unittest.skipUnless(shutil.which('node'), 'optional Node VM unavailable')
    def test_all_new_preview_frames_obey_render_gate_in_node_vm(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)/'synthetic'
            with contextlib.redirect_stdout(io.StringIO()): write_demo(out)
            run = subprocess.run(['node', str(ROOT/'tools/check_curve8_preview.cjs'),
                                  str(out/'curve8_pipeline.html')], check=True, capture_output=True, text=True)
            report = json.loads(run.stdout)
            self.assertEqual(report['status'], 'PASS_NODE_VM_ONLY')
            self.assertEqual(report['scenes'], 5)
            self.assertEqual(report['accepted'], 542)
            self.assertEqual(report['rejected'], 153)


if __name__ == '__main__':
    unittest.main()
