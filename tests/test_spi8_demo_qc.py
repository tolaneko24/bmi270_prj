"""Additional host checks. No sensor, serial device, GUI or real timing needed."""
import csv
import tempfile
import unittest
from pathlib import Path

import spi8_workflow as w

LAYOUT = dict(distances_mm=[64.] * 7, tangent_sensor_axes=["+Y"] * 8)


class DemoQCTests(unittest.TestCase):
    def report(self, times):
        a = w.Analyzer("demo", LAYOUT, ".")
        a.frame_times = times
        a.valid = a.frames = len(times)
        return a.report()

    def test_first_15_seconds_missing(self):
        r = self.report([145 + i/30 for i in range(1350)])
        self.assertEqual(r["first_valid_frame_gap_s"], 15)
        self.assertFalse(r["gates"]["output_20hz"])

    def test_last_15_seconds_missing(self):
        r = self.report([130 + i/30 for i in range(1350)])
        self.assertEqual(r["valid_per_requested_demo_second"], 22.5)
        self.assertAlmostEqual(r["last_valid_frame_gap_s"], 15.033333)
        self.assertEqual(r["max_valid_frame_gap_s"], r["last_valid_frame_gap_s"])
        self.assertFalse(r["gates"]["output_20hz"])

    def test_middle_outage(self):
        r = self.report([130 + i/30 for i in range(1800) if not 600 <= i < 630])
        self.assertGreater(r["max_valid_frame_gap_s"], 1)
        self.assertFalse(r["gates"]["output_20hz"])

    def test_zero_one_frame_and_whole_window(self):
        for times in ([], [170.]):
            self.assertFalse(self.report(times)["gates"]["output_20hz"])
        r = self.report([130 + i/20 for i in range(1200)])
        self.assertTrue(r["gates"]["output_20hz"])
        self.assertEqual(r["max_valid_frame_gap_s"], .05)
        self.assertTrue(r["frame_gap_includes_edges"])

    def test_microsecond_boundary(self):
        base = [130 + i/25 for i in range(1500)]
        for delta, expected in ((0, True), (1e-6, False)):
            head = [130.15 + delta] + base[4:]
            tail = base[:-3] + [189.85 - delta]
            mid = base[:501] + [150.15 + delta] + base[504:]
            for times in (head, tail, mid):
                self.assertEqual(self.report(times)["gates"]["output_20hz"], expected)

    def test_other_durations_and_bad_timestamps(self):
        self.assertEqual(w.coverage_gaps([130.015, 259.95], 130, 260)[:2], (.015, .05))
        for times in ([129.0], [191.], [135., 134.], [135., 135.], [float("nan")]):
            with self.assertRaises(ValueError):
                w.coverage_gaps(times, 130, 190)

    def test_gui_intervals_are_host_only(self):
        for times in ([], [1.]):
            self.assertTrue(all(v is None for v in w.render_intervals(times).values()))
        m = w.render_intervals([1., 1.01, 1.04])
        self.assertAlmostEqual(m["distinct_render_interval_ms_max"], 30)
        self.assertAlmostEqual(m["distinct_render_interval_ms_p95"], 29)

    def test_yaw_full_window_and_count_mismatch(self):
        a = w.Analyzer("yaw-demo", LAYOUT, ".")
        a.frame_times = [130+i/20 for i in range(2600)]
        a.valid = a.frames = 2600
        r = a.report()
        self.assertTrue(r["gates"]["output_20hz"])
        self.assertEqual(r["valid_per_requested_demo_second"], 20)
        a.valid += 1
        self.assertFalse(a.report()["gates"]["output_20hz"])
        a.frame_times = []
        self.assertFalse(a.report()["gates"]["output_20hz"])

    def test_mcu_resolution_and_half_open_window(self):
        for times in ([130, 130.0000001], [190], [float("inf")], [[130, 131]]):
            with self.assertRaises(ValueError):
                w.coverage_gaps(times, 130, 190)
        for window in ((130, 130), (130, float("nan")), (190, 130)):
            with self.assertRaises(ValueError):
                w.coverage_gaps([], *window)
        self.assertEqual(w.coverage_gaps([130.000744, 189.96879], 130, 190)[:2],
                         (.000744, .03121))

    def test_gui_invalid_host_times(self):
        for times in ([2., 1.], [0., float("nan")]):
            with self.assertRaises(ValueError):
                w.render_intervals(times)

    def test_rigid_cues_only_change_prompts_after_bias(self):
        for t in (0., 5., 65., 125., 129.99):
            self.assertEqual(w.cues("demo", t), w.cues("demo", t, rigid=True))
        for t, word in ((130, "ngang"), (140, "dựng"), (150, "đứng"), (165, "hạ"), (180, "ngang")):
            self.assertIn(word, w.cues("demo", t, rigid=True))
            self.assertNotIn("GÁ CỨNG", w.cues("demo", t))
        self.assertEqual(w.run_seconds("demo"), 190)

    def test_csv_preserves_fields_and_blank_nis(self):
        with tempfile.TemporaryDirectory() as d:
            a = w.Analyzer("demo", LAYOUT, d)
            a.begin(0)
            a.fit_report = [dict(stillness_gate=True)] * 8
            a.filters = [w.LiveNode([0, 0, 0], "+Y") for _ in range(8)]
            a.open()
            try:
                for i, z in enumerate((8192, 8192, 12288)):
                    a.row((0, w.CS[0], i+1, 65_000_000+i*10000, 0, 0, 0, z, 0, 0, 0))
            finally:
                a.close()
            with (Path(d)/"orientation.csv").open(newline="") as f:
                reader = csv.DictReader(f)
                self.assertEqual(reader.fieldnames[-5:], [
                    "gravity_update", "gravity_reason", "nis", "innovation_deg", "acc_norm_g"])
                rows = list(reader)
            self.assertEqual(rows[0]["nis"], "")
            self.assertEqual(rows[0]["gravity_reason"], "INITIALIZED_FROM_ACCEL")
            self.assertEqual(float(rows[1]["nis"]), 0.)
            self.assertEqual(float(rows[1]["innovation_deg"]), 0.)
            self.assertEqual(rows[2]["gravity_reason"], "ACCEL_NORM_REJECTED")
            self.assertEqual(rows[2]["nis"], "")
            self.assertAlmostEqual(float(rows[2]["acc_norm_g"]), 1.5)


if __name__ == "__main__":
    unittest.main()
