"""Offline diagnostics. No physical measurements, display, serial port or GPIO."""
import contextlib
import copy
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import kiem_tra_demo_bmi270 as qc


def line():
    return np.array([[65.*i, 0., 0.] for i in range(8)])


def frames():
    return np.tile(line(), (2, 4, 1, 1))


def ref():
    return dict(independent_reference_confirmed=True, description="Synthetic ruler", unit="mm",
                source_type="planar_photo", axes="XZ", frame="world", uncertainty_mm=2,
                points_mm=line()[:, [0, 2]].tolist())


def session(digest):
    return dict(serial_sha256=digest, raw_audit=dict(checked=True),
        layout={"distances_mm": [65]*7}, cs_gpio=list(qc.w.CS), calibration_workflow_sha256=None,
        time_alignment=None, sample_origin="SYNTHETIC_ONLY", cue_profile="flexible",
        return_by_frame={k: qc.compare(frames()[:, 0], frames()[:, 0]) for k in qc.FIELDS})


class TestOffline(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.csv = self.root/"orientation.csv"
        self.curve = self.root/"curve.jsonl"
        self.basic = "node,t_s,gravity_update,gravity_reason"
        self.names = self.basic + ",nis,innovation_deg,acc_norm_g\n"
        self.windows = qc.phases(holds=[("flat", 132, 138)], motion=[(140, 148)])[0]

    def test_old_csv_and_empty_phases(self):
        self.csv.write_text(self.basic+"\n2,65,0,INITIALIZED_FROM_ACCEL\n2,65.01,1,GRAVITY_UPDATED\n")
        r = qc.orientation_stats(self.csv, self.windows)
        n2 = r["by_phase"]["VERIFY"]["N2"]
        self.assertEqual((n2["eligible"], n2["initialized_excluded"]), (1, 1))
        self.assertIsNone(n2["nis"])
        self.assertEqual(len(r["missing_columns"]), 3)
        self.assertTrue(r["missing_reason"])
        self.assertIsNone(r["by_phase"]["flat"]["N2"]["accepted_fraction"])
        self.assertEqual(r["rows_per_node"][1], 0)

    def test_all_reasons_pre_gate_blank_nis_and_phase_bounds(self):
        self.csv.write_text(self.names+"0,65,0,INITIALIZED_FROM_ACCEL,,,1\n"
            "0,132,0,ACCEL_NORM_REJECTED,,,1.5\n0,133,1,GRAVITY_UPDATED,0,0,1\n"
            "0,134,0,NIS_REJECTED,8,9,1\n0,138,1,GRAVITY_UPDATED,3,1,1\n"
            "0,140,1,GRAVITY_UPDATED,1,1,1\n1,140,0,ACCEL_NORM_REJECTED,,,1.5\n")
        r = qc.orientation_stats(self.csv, self.windows)
        flat = r["by_phase"]["flat"]["N0"]
        self.assertEqual(flat["eligible"], 3)
        self.assertEqual(flat["accepted_fraction"], 1/3)
        self.assertEqual(flat["rejected_fraction"], 2/3)
        self.assertEqual(flat["rejected_by_reason"], {"ACCEL_NORM_REJECTED": 1, "NIS_REJECTED": 1})
        self.assertEqual(flat["nis"]["count"], 2)
        self.assertEqual(flat["nis"]["median"], 4)
        self.assertAlmostEqual(flat["nis"]["p95"], 7.6)
        self.assertEqual(flat["acc_norm_g"]["count"], 3)
        self.assertEqual(r["phase_totals"]["move_1"]["accepted_fraction"], .5)
        self.assertEqual(r["phase_totals"]["VERIFY"]["initialized_excluded"], 1)
        self.assertEqual(r["by_phase"]["VERIFY"]["N0"]["acc_norm_g"]["count"], 0)

    def test_reject_bad_orientation(self):
        for row in ("0,65,1,ACCEL_NORM_REJECTED,,,1", "8,66,1,GRAVITY_UPDATED,0,1,1",
                    "0,nan,1,GRAVITY_UPDATED,,,1", "0,65,1,GRAVITY_UPDATED,nan,1,1",
                    "0,65,1,GRAVITY_UPDATED,1,1", "0,65,1,GRAVITY_UPDATED,1,1,1,0"):
            self.csv.write_text(self.names+row+"\n")
            with self.assertRaises(ValueError):
                qc.orientation_stats(self.csv, self.windows)

    def test_node_or_sample_missing_vs_raw(self):
        self.csv.write_text(self.basic+",read_seq,mcu_read_begin_us\n0,65,1,GRAVITY_UPDATED,2,65000001\n")
        item = (0, 2, 65000001, 65000000)
        for order in ([], [item, (1, 2, 65000002, 65000001)], [(1, *item[1:])]):
            with self.assertRaises(ValueError):
                qc.orientation_stats(self.csv, self.windows, iter(order))

    def test_window_validation_and_missing_window(self):
        self.assertEqual(qc.phases()[1], {})
        for kwargs in (dict(holds=[("flat_start", 132, 138)]), dict(holds=[("x", 127, 130)]),
                       dict(rigid=[132, 138, 137, 150, 183, 189]), dict(motion=[(140, 144), (142, 150)]),
                       dict(confirm=True, motion=[(131, 134)]), dict(motion=[(131, float("nan"))])):
            with self.assertRaises(ValueError):
                qc.phases(**kwargs)
        self.assertFalse(qc.quality([], 132, 138)["coverage_20hz_gap_150ms"])
        q = qc.quality([132+i/30 for i in range(120)], 132, 138)
        self.assertEqual(q["rate_hz"], 20)
        self.assertFalse(q["coverage_20hz_gap_150ms"])
        self.assertEqual(q["gaps_over_150ms"], 1)

    def record(self, t=130, seq=0):
        return dict(t_s=t, frame_seq=seq, t_eval_us=round(t*1e6)+15000,
                    time_alignment=dict(target_us=round(t*1e6)), status="OK",
                    **{key: (line()/1000).tolist() for key in qc.FIELDS.values()})

    def test_aligned_target_and_identical_masks(self):
        self.curve.write_text(json.dumps(self.record())+"\n"+
                              json.dumps(dict(self.record(131, 1), status="REJECT"))+"\n")
        _, data, q = qc.read_curves(self.curve, dict(frames=2, valid_frames=1), 0)
        self.assertTrue(q["counts_match_workflow"])
        self.assertEqual(q["head_ms"], 0)
        self.assertEqual(q["rejected"], {"REJECT": 1})
        self.assertEqual(data.shape, (1, 4, 8, 3))
        self.assertEqual(data[0, 0, -1, 0], 455)
        self.assertFalse(qc.read_curves(self.curve, {})[2]["counts_match_workflow"])
        with self.assertRaises(ValueError):
            qc.read_curves(self.curve, {}, 1)

    def test_missing_curve_node_invalid_timestamp_or_seq(self):
        for r in (dict(self.record(), points_m=line()[:-1].tolist()), self.record(190),
                  self.record(seq=1), self.record(float(129))):
            self.curve.write_text(json.dumps(r)+"\n")
            with self.assertRaises(ValueError):
                qc.read_curves(self.curve, {})

    def test_raw_missing_cannot_enable_return(self):
        meta = dict(mode="demo", requested_seconds=190, live=False, status="PASS", gates={},
                    analysis=dict(frames=1, valid_frames=1), layout={})
        qc.w.write_json(self.root/"workflow.json", meta)
        self.curve.write_text(json.dumps(self.record())+"\n")
        for confirm in (False, True):
            r = qc.audit(self.root, confirm)
            self.assertFalse(r["raw_audit"]["checked"])
            self.assertFalse(r["eligible_for_window_checks"])
            self.assertIsNone(r["return_by_frame"])
        meta.update(derived_sha256={"curve.jsonl": "wrong"})
        qc.w.write_json(self.root/"workflow.json", meta)
        with self.assertRaisesRegex(ValueError, "Hash"):
            qc.audit(self.root, True)

    def test_failed_run_retains_original_verdict_and_end(self):
        meta = dict(mode="demo", status="FAIL", run_end=dict(reason="init_failed", node=0),
                    gates=dict(raw_transport=False))
        qc.w.write_json(self.root/"workflow.json", meta)
        out = self.root/"qc.json"
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(qc.main([str(self.root), "--out", str(out)]), 1)
            r = qc.read_json(out)["sessions"][0]
            self.assertEqual(r["status"], "FAIL")
            self.assertEqual(r["run_end"], meta["run_end"])
            self.assertIsNone(r["return_by_frame"])
            before = out.read_bytes()
            with self.assertRaises(SystemExit):
                qc.main([str(self.root), "--out", str(out)])
            self.assertEqual(before, out.read_bytes())

    def test_live_gate_cannot_be_replaced_by_replay_or_fake_counts(self):
        gates = {k: True for k in ("raw_transport", "filter_completed", "bias_fit_8", "bias_verify_8",
            "heading_drift_60s", "output_20hz", "all_rows_processed", "aligned_brackets_valid")}
        a = dict(gates=gates.copy(), time_alignment={"method": "read_time_slerp"}, valid_frames=1600)
        meta = dict(live=False, analysis=a, gates=gates, status="PASS")
        self.assertTrue(qc.workflow_ok(meta))
        meta.update(live=True, gui=dict(distinct_rendered_frames=68, rendered_per_demo_second=68/60))
        gates.update(processing_complete=True, gui_distinct_rendered_20hz=True)
        self.assertFalse(qc.workflow_ok(meta))
        meta["gui"].update(distinct_rendered_frames=1200, rendered_per_demo_second=20)
        self.assertTrue(qc.workflow_ok(meta))
        a["gates"]["bias_verify_8"] = False
        self.assertFalse(qc.workflow_ok(meta))

    def test_manual_reference_template_is_blank_bound_to_hold_and_exclusive(self):
        target = self.root/"ref.json"
        stub = session("a"*64)
        stub.update(windows_s={"C": (146, 154)})
        args = [str(self.root), "--hold", "C", "146", "154", "--make-reference", str(target)]
        with patch.object(qc, "audit", return_value=stub), contextlib.redirect_stderr(io.StringIO()), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(qc.main(args), 0)
            model = qc.read_json(target)
            self.assertFalse(model["independent_reference_confirmed"])
            self.assertEqual(model["hold_s"], [146, 154])
            self.assertEqual(model["serial_sha256"], "a"*64)
            self.assertEqual(model["points_mm"], [[None, None]]*8)
            with self.assertRaises(SystemExit):
                qc.main(args)


class TestGeometry(unittest.TestCase):
    def test_return_rms_and_jitter(self):
        first, last = frames()[:, 0].copy(), frames()[:, 0].copy()
        first[:, 7, 1] = [-2, 2]
        last[:, 1:, 1:] = [3, 4]
        report = qc.compare(first, last)
        self.assertEqual(report["N7_rms_jitter_start_end_mm"], [2, 0])
        self.assertEqual(report["rms_displacement_N1_to_N7_mm"], 5)
        self.assertEqual(report["displacement_N0_to_N7_mm"], [0]+[5]*7)

    def test_straight_rotation_arc_and_degenerate_chord(self):
        data = frames()
        data[1] = data[1][:, :, [1, 2, 0]]
        r = qc.shape_metrics(data[:, 0])
        self.assertEqual(r["max_perpendicular_mm"], 0)
        self.assertEqual(r["chord_mm_mean"], 455)
        self.assertEqual(qc.shape_metrics(data[1:, 0])["chord_elevation_deg_median"], 90)
        data[0, 0, 3, 1] = 30
        self.assertEqual(qc.shape_metrics(data[:, 0])["max_perpendicular_mm"], 30)
        data[1, 1, -1] = 0
        paired = qc.paired_shape(data)
        self.assertEqual((paired["used"], paired["degenerate_frames_excluded"]), (1, 1))
        self.assertTrue(paired["warning"])
        self.assertIsNone(qc.paired_shape(data[1:])["by_frame"])

    def test_n0_perturbation_analytic_and_angle_guard(self):
        x = frames()[:, 2]
        for axis in ("Y", "Z"):
            result = qc.n0_sensitivity(x, 65, 1, axis)
            factor = 2*np.sin(np.deg2rad(.5))
            self.assertAlmostEqual(result["reference_only_N7"]["rms_mm"], 455*factor)
            self.assertAlmostEqual(result["tangent_only_world_N7"]["rms_mm"], 32.5*factor)
            self.assertAlmostEqual(result["combined_local_N7"]["rms_mm"], 422.5*factor)
            self.assertEqual(qc.n0_sensitivity(x, 65, 130, axis)["angle_guard_excluded"], 2)
        np.testing.assert_array_equal(x, frames()[:, 2])

    def test_differences_and_planar_errors_do_not_use_depth(self):
        x = frames()
        x[:, 1, 7] += [3, 12, 4]
        d = qc.paired_difference(x)
        self.assertEqual(d["world"]["N7_max_mm"], 13)
        self.assertEqual(d["N0"]["N7_max_mm"], 0)
        scores = qc.reference_scores(x, ref())["mean_pose_errors"]
        self.assertEqual(set(scores), {"CF_world", "MEKF_world"})
        self.assertEqual(scores["MEKF_world"]["rmse_mm"], 0)
        self.assertEqual(scores["CF_world"]["N7_mm"], 5)
        self.assertAlmostEqual(scores["CF_world"]["rmse_mm"], 5/np.sqrt(8))
        self.assertEqual(scores["CF_world"]["signed_coordinate_errors_mm"][7], [3, 4])

    def test_reference_frame_units_uncertainty_and_independence(self):
        truth = dict(ref(), axes="XYZ", source_type="external_coordinates", frame="N0",
                     points_mm=line().tolist(), uncertainty_mm=6)
        valid = qc.reference_scores(frames(), truth)
        self.assertFalse(valid["uncertainty_within_5mm"])
        self.assertEqual(set(valid["mean_pose_errors"]), {"CF_N0", "MEKF_N0"})
        for update in (dict(unit="m"), dict(source_type="planar_photo"), dict(independent_reference_confirmed=False),
                       dict(uncertainty_mm=-1), dict(axes="YX"), dict(points_mm=(line()+1).tolist())):
            with self.assertRaises(ValueError):
                qc.reference_scores(frames(), dict(truth, **update))

    def test_no_double_count_unconfirmed_or_mixed_setup(self):
        a, b = session("a"), session("b")
        self.assertIsNone(qc.summarize([a, b])["repeatability"])
        repeat = qc.summarize([a, copy.deepcopy(a)], True)
        self.assertEqual(repeat["distinct_audited_raw"], 1)
        self.assertTrue(repeat["sessions"][1]["duplicate_raw_in_list"])
        self.assertIsNone(repeat["repeatability"])
        b["return_by_frame"]["MEKF_world"]["N7_displacement_mm"] = 2.
        stats = qc.summarize([a, b], True)["repeatability"]["MEKF_world"]
        self.assertEqual(stats["trials"], 2)
        self.assertAlmostEqual(stats["N7_return_sample_sd_mm"], np.sqrt(2))
        for k, v in (("cs_gpio", []), ("cue_profile", "rigid"), ("sample_origin", "unverified"),
                     ("time_alignment", {"method": "read_time_slerp"}), ("calibration_workflow_sha256", "1")):
            self.assertIsNone(qc.summarize([a, dict(b, **{k:v})], True)["repeatability"])


if __name__ == "__main__":
    unittest.main()
