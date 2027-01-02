"""Opt-in SPI8 bias hold. All fixtures in this module are synthetic host tests."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch

import numpy as np

import kiem_tra_demo_bmi270 as qc
import spi8_bias_study as study
import spi8_workflow as w
from spi8_fast_viewer import FastViewer

LAYOUT = dict(schema="tung.spi8.layout.v1", distances_mm=[64.]*7,
              tangent_sensor_axes=["+Y"]*8, flat_alignment_confirmed=True, ruler_resolution_mm=1.)
FLAG = "--hold-bias-after-verify"


def batch(us):
    return [(i, w.CS[i], 1, us+i*200, 0, 0, 0, 8192, 0, 0, 0) for i in range(8)]


def static(start):
    return np.column_stack((np.arange(6000)*.01+start,
                            np.tile([0, 0, 8192, 0, 0, 0], (6000, 1))))


class LiveBiasTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.layout = self.root/"layout.json"
        self.layout.write_text(json.dumps(LAYOUT))

    def analyzer(self, hold=True):
        a = w.Analyzer("demo", LAYOUT, self.root, align_time=True, hold_bias=hold,
                       shock_preview=True)
        a.open()
        self.addCleanup(a.close)
        a.begin(0)
        a.fit = [static(5)]*8
        a.rows(batch(124990000))
        self.assertIsNone(a.error)
        a.verify = [static(65) for _ in range(8)]
        return a

    def test_all_eight_hold_only_after_verified_without_reset(self):
        a = self.analyzer()
        for i, f in enumerate(a.filters):
            f.ekf.bias_rad_s[:] = [.0001, -.0002, .0001*i]
            self.assertFalse(f.ekf.held)
        prior = [f.ekf.bias_rad_s.copy() for f in a.filters]
        a.rows(batch(125000000))
        self.assertIsNone(a.error)
        self.assertTrue(a.report()["gates"]["residual_bias_held"])
        for i, f in enumerate(a.filters):
            self.assertTrue(f.ekf.held)
            np.testing.assert_array_equal(prior[i], f.ekf.bias_rad_s)
            np.testing.assert_array_equal(np.degrees(prior[i]), a.held_bias_dps[i])
        # A changed state cannot silently be logged as held.
        a.filters[-1].ekf.bias_rad_s[0] += .0001
        self.assertFalse(a.report()["gates"]["residual_bias_held"])

    def test_one_failed_node_keeps_all_unheld(self):
        a = self.analyzer()
        a.verify[-1][:, 4] = 10
        a.rows(batch(125000000))
        self.assertIn("BIAS VERIFY failed", a.error)
        self.assertIsNone(a.held_bias_dps)
        self.assertFalse(any(f.ekf.held for f in a.filters))
        self.assertFalse(a.report()["gates"]["residual_bias_held"])

    def test_default_remains_original(self):
        a = self.analyzer(False)
        a.rows(batch(125000000))
        self.assertTrue(all(type(f.ekf) is w.AttitudeEKF for f in a.filters))
        self.assertNotIn("residual_bias_held", a.report()["gates"])
        self.assertEqual(w.recorded_policy({}), w.CONTINUOUS)

    def test_shock_preview_cannot_change_held_state_or_pass(self):
        a = self.analyzer()
        a.rows(batch(125000000))
        # Advance all last timestamps together to the demo boundary, without
        # synthesizing five seconds of irrelevant stationary updates.
        for f in a.filters:
            f.last += 5.
            t, gyro = f.ekf.previous
            f.ekf.previous = (t+5., gyro)
        rows = batch(130010000)
        rows[0] = (*rows[0][:-1], 32767)
        a.rows(rows)
        self.assertIsNotNone(a.preview)
        self.assertIsNone(a.error)
        self.assertTrue(all(f.ekf.held for f in a.preview.filters))
        self.assertIsNot(a.preview.filters[0].ekf, a.filters[0].ekf)
        self.assertFalse(a.report()["gates"]["filter_completed"])

    def test_cli_modes_and_legacy_default(self):
        for mode, extra in (("harness", []), ("yaw-demo", []), ("demo", ["--record-only"])):
            with self.subTest(mode=mode), patch.object(sys, "argv", [
                    "test", "run", "--mode", mode, "--out", str(self.root/"out"),
                    "--layout", str(self.layout), FLAG, *extra]), patch.object(w, "run_live") as live:
                with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                    w.main()
                live.assert_not_called()
        for opts in ([], [FLAG]):
            with patch.object(sys, "argv", ["test", "run", "--mode", "demo",
                    "--layout", str(self.layout), "--out", str(self.root/"out"), *opts]), \
                    patch.object(w, "run_live") as live:
                w.main()
                self.assertEqual(live.call_args.args[0].hold_bias_after_verify, bool(opts))

    def test_replay_policy_inherits_and_rejects_unknown(self):
        for i, policy in enumerate((None, w.CONTINUOUS, w.HOLD, "unknown")):
            meta = {} if policy is None else {"bias_policy": policy}
            (self.root/"workflow.json").write_text(json.dumps(meta))
            args = ["test", "replay", "--mode", "demo", "--source", str(self.root),
                    "--out", str(self.root/str(i)), "--layout", str(self.layout), "--align-time"]
            with patch.object(sys, "argv", args), patch.object(w, "replay_rows",
                       side_effect=RuntimeError("replay reached")) as replay:
                if policy == "unknown":
                    with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                        w.main()
                    replay.assert_not_called()
                else:
                    with self.assertRaisesRegex(RuntimeError, "replay reached"):
                        w.main()
                    self.assertEqual(replay.call_args.args[1].hold_bias, policy == w.HOLD)

    def test_qc_requires_held_gate_and_eight_finite_vectors(self):
        gates = dict.fromkeys(("raw_transport", "filter_completed", "bias_fit_8",
            "bias_verify_8", "heading_drift_60s", "output_20hz", "all_rows_processed",
            "aligned_brackets_valid", "residual_bias_held"), True)
        analysis = dict(gates=gates, time_alignment={"method": "read_time_slerp"},
                        hold_from_s=125, held_residual_bias_dps=[[0.]*3 for _ in range(8)])
        meta = dict(bias_policy=w.HOLD, analysis=analysis, status="PASS", gates=gates, live=False)
        self.assertTrue(qc.workflow_ok(meta))
        self.assertFalse(qc.workflow_ok(dict(meta, bias_policy=w.CONTINUOUS)))
        gates.pop("residual_bias_held")
        self.assertFalse(qc.workflow_ok(meta))
        gates["residual_bias_held"] = True
        analysis["held_residual_bias_dps"][7][1] = float('nan')
        self.assertFalse(qc.workflow_ok(meta))

    def test_qc_does_not_pool_modes(self):
        common = dict(raw_audit={"checked":True}, layout=LAYOUT, cs_gpio=list(w.CS),
                      calibration_workflow_sha256=None, sample_origin="SYNTHETIC_ONLY",
                      cue_profile="rigid", time_alignment=None, return_by_frame={"MEKF_N0":{}})
        report = qc.summarize([dict(common, serial_sha256="one"),
                               dict(common, serial_sha256="two", bias_policy=w.HOLD)], True)
        self.assertIsNone(report["repeatability"])
        self.assertIn("không đồng nhất", report["repeatability_note"])

    def test_viewer_title_with_and_without_damping(self):
        viewer = FastViewer.__new__(FastViewer)
        viewer.root = Mock()
        viewer.show_bias_policy()
        self.assertIn("VERIFY", viewer.root.title.call_args.args[0])
        viewer.enable_damping()
        viewer.show_bias_policy()
        self.assertIn("80 ms", viewer.root.title.call_args.args[0])
        self.assertIn("VERIFY", viewer.root.title.call_args.args[0])

    def test_run_thread_selects_experiment_before_opening_port(self):
        # Exercise the real CLI, GUI selection, queue and VERIFY handling.
        # No live timing or real hardware is claimed. Stop before demo frames.
        out = self.root/"live"
        args = ["test", "run", "--mode", "demo", "--layout", str(self.layout),
                "--out", str(out), "--fast-gui", "--align-time", "--rigid-cues",
                "--shock-preview", FLAG]
        viewer = Mock(closed=False, damping_ms=80, preview_rendered=0)
        viewer.tick.return_value = None
        port = Mock()
        port.Serial.return_value = contextlib.nullcontext(Mock())
        ready = threading.Event()
        actual = w.Analyzer
        instances = []

        def make(*args, **kwargs):
            a = actual(*args, **kwargs)
            instances.append(a)
            a.fit = [static(5)]*8
            process = a.rows
            def send(rows):
                process(rows)
                if rows[0][3] < 125000000:
                    a.verify = [static(65)]*8
                ready.set()
            a.rows = send
            return a

        def capture(_, dest, nonce, **kw):
            dest.mkdir()
            for f in ("serial.bin", "samples.csv", "report.json"):
                (dest/f).touch()
            kw["on_start"](0)
            for us in (124990000, 125000000):
                ready.clear()
                kw["on_batch"](batch(us))
                if not ready.wait(10):
                    raise RuntimeError("worker timeout")
            return dict(nodes={str(i):dict(records=2) for i in range(8)})

        def finish(mode, dest, raw, analyzer, extra):
            self.assertTrue(analyzer.report()["gates"]["residual_bias_held"])
            self.assertEqual(extra["cue_profile"], "rigid")
            self.assertTrue(extra["gui"]["shock_preview_enabled"])
            return {"status":"FAIL"}  # synthetic prefix only

        import time
        sleep = time.sleep
        with patch.object(sys, "argv", args), patch.dict(sys.modules, {"serial":port}), \
                patch("spi8_fast_viewer.FastViewer", return_value=viewer), \
                patch.object(w, "Analyzer", side_effect=make), patch.object(w, "capture", capture), \
                patch.object(w, "finalize", finish), patch.object(w.time, "sleep",
                    side_effect=lambda delay: sleep(min(delay, .005))):
            self.assertEqual(w.main(), 1)
        viewer.show_bias_policy.assert_called_once()
        self.assertTrue(instances[0].hold_bias)
        viewer.destroy.assert_called_once()

    def test_study_matches_selected_recorded_method_and_keeps_cf(self):
        # Identical frame clock, deliberately different candidate and stock orientations.
        rows = np.zeros((16, 11), dtype=int)
        rows[:, 0] = np.arange(16) % 8
        rows[:, 3] = np.repeat([130000000, 130010000], 8)
        rows[:, 7] = 8192
        results = [study.replay_node((rows[rows[:, 0] == n], 65000000, [0]*3, "+Y"))
                   for n in range(8)]
        for result in results:
            result[0][:, 2] = w.qaxis((0, 0, 1), .1)
        record = dict(t_s=130.005, t_eval_us=130020000, status="OK",
                      time_alignment=dict(target_us=130005000, bounds_us=[[130000000, 130010000]]*8))
        for key in qc.FIELDS.values():
            record[key] = [[.064*i, 0., 0.] for i in range(8)]
        record["points_m"] = [[.064*i*np.cos(.1), .064*i*np.sin(.1), 0.] for i in range(8)]
        path = self.root/"curve.jsonl"
        path.write_text(json.dumps(record))
        args = self.root, rows, results, [.064]*7
        _, _, err = study.aligned_curves(*args, policy=w.HOLD)
        self.assertLess(err, 1e-8)
        with self.assertRaisesRegex(ValueError, "reproduced"):
            study.aligned_curves(*args)
        record["baseline_points_m"][7][1] = .003
        path.write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError, "reproduced"):
            study.aligned_curves(*args, policy=w.HOLD)
