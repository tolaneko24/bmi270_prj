"""Extended demo schedule, no serial hardware."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np

import kiem_tra_demo_bmi270 as qc
import spi8_bias_study as study
import spi8_workflow as w


class RigidLongTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.layout = dict(schema="tung.spi8.layout.v1", distances_mm=[64]*7,
                           tangent_sensor_axes=["+Y"]*8, flat_alignment_confirmed=True,
                           ruler_resolution_mm=1)
        w.write_json(self.root/"layout.json", self.layout)

    def test_cues_have_countdown_and_keep_initialization(self):
        for t in (0, 5, 65, 124.9, 125, 129.99):
            self.assertEqual(w.cues("demo", t), w.cues("demo", t, rigid_long=True))
        for t, action, remaining in [(130, "Nằm ngang", 10), (140, "DỰNG", 30),
                                     (169.99, "DỰNG", 1), (170, "GIỮ ĐỨNG", 20),
                                     (189.5, "GIỮ ĐỨNG", 1), (190, "HẠ", 30),
                                     (219.9, "HẠ", 1), (220, "GIỮ NGANG", 20),
                                     (239.99, "GIỮ NGANG", 1)]:
            text = w.cues("demo", t, rigid_long=True)
            self.assertIn(action, text)
            self.assertIn(f"còn {remaining} s", text)
        self.assertIn("SAVED", w.cues("demo", 240, rigid_long=True))

    def test_only_demo_extends_and_metadata_must_agree(self):
        self.assertEqual(w.demo_seconds({}), 190)
        self.assertEqual(w.demo_seconds(dict(cue_profile="rigid")), 190)
        self.assertEqual(w.demo_seconds(dict(cue_profile="rigid_long", requested_seconds=240)), 240)
        for meta in [dict(cue_profile="rigid_long"), dict(cue_profile="rigid_long", requested_seconds=190),
                     dict(requested_seconds=240), dict(cue_profile="rigid", requested_seconds=240)]:
            with self.assertRaises(ValueError):
                w.demo_seconds(meta)
        with self.assertRaises(ValueError):
            w.Analyzer("yaw-demo", self.layout, self.root, rigid_long=True)

    def test_run_requests_240_and_shock_preview_never_gives_flexible_cue(self):
        out = self.root/"run"
        args = ["tool", "run", "--mode", "demo", "--layout", str(self.root/"layout.json"),
                "--out", str(out), "--rigid-long", "--hold-bias-after-verify",
                "--align-time", "--fast-gui", "--shock-preview", "--n0-cs3"]
        serial = Mock()
        serial.Serial.return_value = contextlib.nullcontext(Mock())
        viewer = Mock(closed=False, damping_ms=80, preview_rendered=0)
        viewer.tick.return_value = None
        def capture(port, dest, nonce, **kw):
            dest.mkdir()
            for f in ("serial.bin", "samples.csv", "report.json"):
                (dest/f).touch()
            kw["on_start"](0)
            kw["on_batch"]([(0,3,1,175000000,0,0,0,8192,0,0,0)])
            return dict(nodes={str(i):dict(records=0) for i in range(8)})
        log = io.StringIO()
        with patch.object(sys, "argv", args), patch.dict(sys.modules, {"serial":serial}), \
             patch("spi8_fast_viewer.FastViewer", return_value=viewer), patch.object(w.time,"sleep"), \
             patch.object(w, "capture", side_effect=capture) as collect, \
             patch.object(w.Analyzer, "rows"), patch.object(w, "finalize", return_value={"status":"FAIL"}) as finish, \
             contextlib.redirect_stdout(log):
            self.assertEqual(w.main(), 1)  # Incomplete mock capture
        self.assertEqual(collect.call_args.kwargs["seconds"], 240)
        self.assertEqual(collect.call_args.kwargs["cs_map"][0], 3)
        self.assertTrue(finish.call_args.args[3].hold_bias)
        self.assertEqual(finish.call_args.args[4]["cue_profile"], "rigid_long")
        self.assertNotIn("rút kê", log.getvalue())

    def test_cli_replay_inherits_profile(self):
        w.write_json(self.root/"workflow.json", dict(cue_profile="rigid_long", requested_seconds=240, bias_policy=w.HOLD))
        args = ["tool", "replay", "--mode", "demo", "--layout", str(self.root/"layout.json"),
                "--source", str(self.root), "--out", str(self.root/"replay"), "--align-time"]
        with patch.object(sys, "argv", args), patch.object(w, "replay_rows", side_effect=RuntimeError("stop")) as replay:
            with self.assertRaisesRegex(RuntimeError, "stop"):
                w.main()
            analyzer = replay.call_args.args[1]
            self.assertEqual(analyzer.duration, 240)
            self.assertTrue(analyzer.hold_bias)

    def test_old_and_new_windows_are_separate_and_fixed(self):
        win, _ = qc.phases(True, w.LONG_HOLDS, end=240)
        self.assertEqual(win["demo_all"], (130, 240))
        self.assertEqual(win["flat_end"], (232, 238))
        self.assertEqual(win["upright"], (178, 187))
        self.assertEqual(qc.phases(True)[0]["flat_end"], (183, 189))
        self.assertNotIn("flat_end", qc.phases(False, w.LONG_HOLDS, end=240)[0])
        w.write_json(self.root/"workflow.json", dict(mode="demo", cue_profile="rigid_long", requested_seconds=240))
        with self.assertRaisesRegex(ValueError, "240"):
            qc.audit(self.root, True, rigid=w.RIGID_HOLDS)

    def test_coverage_and_gui_must_cover_110_seconds(self):
        times = np.arange(130, 190, .04).tolist()
        self.assertFalse(qc.quality(times, 130, 240)["coverage_20hz_gap_150ms"])
        gates = dict.fromkeys(("raw_transport", "filter_completed", "bias_fit_8", "bias_verify_8",
            "heading_drift_60s", "output_20hz", "all_rows_processed", "aligned_brackets_valid",
            "processing_complete", "gui_distinct_rendered_20hz"), True)
        meta = dict(requested_seconds=240, cue_profile="rigid_long", status="PASS", gates=gates,
                    analysis=dict(gates=gates, time_alignment=True, valid_frames=4000), live=True)
        for frames, rate, ok in [(1800, 30, False), (2199, 2199/110, False), (2200, 20, True)]:
            meta["gui"] = dict(distinct_rendered_frames=frames, rendered_per_demo_second=rate)
            self.assertEqual(qc.workflow_ok(meta), ok)

    def test_mixed_schedules_are_not_pooled(self):
        with self.assertRaisesRegex(ValueError, "lịch đo"):
            study.paired_summary([dict(serial_sha256="a", sample_origin="SYNTHETIC_ONLY"),
                                  dict(serial_sha256="b", sample_origin="SYNTHETIC_ONLY", holds_s=w.LONG_HOLDS)])

    def test_bias_study_uses_last_hold_only(self):
        t = np.arange(130, 240, .1)
        data = np.zeros((len(t), 2, 8, 3))
        data[:, :, :, 0] = np.arange(8)*64
        data[(t>=183)&(t<189), :, 7, 1] = 30
        data[t>=232, :, 7, 1] = 2
        stats = study.describe(t, data, True, w.LONG_HOLDS)
        self.assertEqual(stats["N0"]["return_metrics"]["N7_displacement_mm"], 2)
        self.assertIsNone(study.describe(t, data, False, w.LONG_HOLDS)["N0"]["return_metrics"])
