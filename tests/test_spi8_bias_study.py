"""Host diagnostics only. No recorded subject or hardware data in these tests."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

import spi8_bias_study as s


class BiasExperiments(unittest.TestCase):
    def test_identical_before_verify_boundary_and_no_reset(self):
        a = s.AttitudeEKF()
        b = s.HeldBias("hold_after_verify")
        for t in np.arange(124, 124.99, .01):
            A = a.update(t, [0, 0, 1], [.15, 0, 0])
            B = b.update(t, [0, 0, 1], [.15, 0, 0])
            np.testing.assert_array_equal(A["q"], B["q"])
            np.testing.assert_array_equal(a.P, b.P)
        prior = b.bias_rad_s.copy()
        self.assertGreater(np.linalg.norm(prior), 0.)
        out = b.update(125., [0, 0, 1], [.15, 0, 10])
        self.assertTrue(out["accel_update_accepted"])
        self.assertTrue(b.held)
        np.testing.assert_array_equal(prior, b.bias_rad_s)
        self.assertGreater(abs(out["q"][3]), 1e-6)
        self.assertEqual(a.config, b.config)
        self.assertIs(type(s.w.LiveNode([0]*3, "+Y").ekf), s.AttitudeEKF)

    def test_fit_only_keeps_covariance_and_zero_residual_bias(self):
        a = s.HeldBias("fit_only")
        for n in range(120):
            a.update(n / 100, [0, 0, 1], [1, .02, 4])
        np.testing.assert_array_equal(a.bias_rad_s, np.zeros(3))
        self.assertTrue(np.allclose(a.P, a.P.T))
        self.assertGreater(np.linalg.eigvalsh(a.P).min(), 0)
        self.assertGreater(a.P[3, 3], np.radians(a.config.initial_residual_bias_std_dps)**2)

    def test_same_innovation_guards_and_time_gap_latch(self):
        for x in ([0, 0, 1.3], [1, 0, 0], [.22, 0, .976], [.001, 0, 1]):
            states = []
            for model in (s.AttitudeEKF(), s.HeldBias("fit_only")):
                model.update(0, [0, 0, 1], [0]*3)
                update = model.update(.01, x, [0]*3)
                states.append((update["accel_update_reason"], update["nis"]))
                with self.assertRaises(ValueError):
                    model.update(.1, x, [0]*3)
                self.assertTrue(model.failed)
            self.assertEqual(states[0], states[1])

    def test_node_fork_and_original_flat_guard(self):
        rows = np.zeros((30, 11), dtype=int)
        rows[:, 3] = 124850000 + np.arange(30)*10000
        rows[:, 7] = 8192
        rows[:, 8] = 24
        args = rows, 0, [0., 0., 0.], "+Y"
        q, z, accepted = s.replay_node(args)
        self.assertEqual(q.shape, (30, 4, 4))
        np.testing.assert_array_equal(q[:15, 0], q[:15, 2])
        np.testing.assert_array_equal(accepted[:15, 0], accepted[:15, 1])
        np.testing.assert_array_equal(z[:, 2], 0.)
        rows[0, 6:8] = [8192, 0]
        with self.assertRaisesRegex(ValueError, "flat"):
            s.replay_node(args)
        rows[0, 6:8] = [0, 8192]
        rows[10, 8] = 32767
        with self.assertRaisesRegex(ValueError, "saturation"):
            s.replay_node(args)

    def test_real_alignment_pipeline_on_known_flat_fixture_and_tamper(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        rows = np.zeros((16, 11), dtype=int)
        rows[:, 0] = np.arange(16) % 8
        rows[:, 3] = np.repeat([130000000, 130010000], 8)
        rows[:, 7] = 8192
        with self.assertRaisesRegex(ValueError, "history"):
            s.replay_node((rows[::8], 0, [0]*3, "+Y"))
        results = [s.replay_node((rows[rows[:, 0] == n], 65000000, [0]*3, "+Y")) for n in range(8)]
        record = dict(t_s=130.005, t_eval_us=130020000, status="OK",
                      time_alignment=dict(target_us=130005000, bounds_us=[[130000000, 130010000]]*8))
        for key in s.qc.FIELDS.values():
            record[key] = [[.064*n, 0., 0.] for n in range(8)]

        def check():
            (root/"curve.jsonl").write_text(json.dumps(record))
            return s.aligned_curves(root, rows, results, [.064]*7)

        _, data, error = check()
        self.assertLess(error, 1e-8)
        np.testing.assert_allclose(data[0, :, :, 7, 0], 448.)
        record["points_m"][7][1] = .012
        with self.assertRaisesRegex(ValueError, "reproduced"):
            check()
        record["time_alignment"]["bounds_us"] = []
        with self.assertRaisesRegex(ValueError, "bracket"):
            check()

    def test_bad_windows_excluded_and_duplicate_rejected(self):
        t = np.arange(130, 190, .1)
        data = np.zeros((len(t), 2, 8, 3))
        data[:, :, :, 0] = np.arange(8)*64
        data[t >= 180, :, 7, 1] = -10.
        def trial(digest, eligible):
            return dict(folder=digest, serial_sha256=digest, sample_origin="SYNTHETIC_ONLY",
                        methods={k: s.describe(t, data, eligible) for k in s.METHODS})
        bad, good = trial("a", False), trial("b", True)
        self.assertIsNone(bad["methods"]["MEKF"]["N0"]["return_metrics"])
        self.assertEqual(bad["methods"]["MEKF"]["N0"]["diagnostic_delta_y_mm"][-1], -10.)
        self.assertEqual(s.paired_summary([good, bad])["paired_folders"], ["b"])
        self.assertEqual(s.paired_summary([good, bad])["MEKF"]["N7_mean_mm"], 10.)
        self.assertIsNone(s.paired_summary([bad])["MEKF"]["N7_mean_mm"])
        with self.assertRaises(ValueError):
            s.paired_summary([good, good])

    def test_output_does_not_overwrite_or_add_to_source(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stderr(io.StringIO()):
            folder = Path(temp)/"sample"
            folder.mkdir()
            old = Path(temp)/"result.json"
            old.write_text("existing")
            for dest in (old, folder/"new.json"):
                with self.assertRaises(SystemExit):
                    s.main([str(folder), "--out", str(dest)])
            self.assertEqual(old.read_text(), "existing")
            self.assertFalse(list(folder.iterdir()))

    def test_paired_report_preserves_source_and_rejects_mixed_data(self):
        from unittest.mock import patch
        audit = dict(eligible_for_window_checks=True, derived_hashes_verified=True,
                     raw_audit=dict(checked=True, raw_sha256={}), curve_coverage=dict(rejected={}, frames=600),
                     live=True, replay=False, layout=dict(distances_mm=[64]*7),
                     gravity=dict(phase_totals=dict(demo_all=dict(accepted=2, eligible=3))),
                     serial_sha256="trial1", sample_origin="SYNTHETIC_ONLY", status="PASS",
                     return_by_frame={"MEKF_N0": {}}, derived_sha256={}, workflow_sha256="test",
                     static_holds={})
        times = np.arange(130, 190, .1)
        frames = np.zeros((len(times), 4, 2, 8, 3))
        frames[:, :, :, :, 0] = np.arange(8)*64
        summary = {m: dict(accepted=2, attempted=3, verify_heading_ok=True) for m in s.METHODS}
        with patch.object(s, "aligned_curves", return_value=(times, frames, 0.)), \
                patch.object(s, "diagnostics", return_value=summary):
            result = s.analyze(Path("fixture1"), audit, None, None, None)
        other = dict(result, folder="fixture2", serial_sha256="trial2")
        report = s.paired_summary([result, other])
        self.assertEqual(report["paired_folders"], ["fixture1", "fixture2"])
        self.assertEqual(report["fit_only"]["N7_sample_sd_mm"], 0.)
        json.dumps(report, allow_nan=False)
        with self.assertRaises(ValueError):
            s.paired_summary([result, dict(other, sample_origin="unverified")])
        with self.assertRaises(ValueError):
            s.require_source(dict(audit, derived_hashes_verified=False))
