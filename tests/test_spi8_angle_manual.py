"""Host-only tests for arbitrary signed pose markers and static QC."""
import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import numpy as np
import spi8_angle_manual as m
import spi8_workflow as w

class ManualAngleTests(unittest.TestCase):
    def test_git_offset_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(m,"DEFAULT_CAL",Path(tmp)/"absent.json"):
                cal=m.load_calibration()
            self.assertEqual(cal["workflow_sha256"],"39210348f010cf9ae99259a8f851bd01653580fd46807760bbf15d4aea0acc89")
            self.assertEqual(cal["offset_snapshot_sha256"],w.sha(m.DEFAULT_SNAPSHOT))
            self.assertEqual(set(cal["calibration"]["nodes"]),{f"N{i}" for i in range(8)})
            if m.DEFAULT_CAL.is_file():
                original=m.load_calibration(m.DEFAULT_CAL)
                self.assertEqual(cal["raw_sha256"],original["raw_sha256"])
                for node in cal["calibration"]["nodes"]:
                    self.assertEqual(cal["calibration"]["nodes"][node]["offset_g"],original["calibration"]["nodes"][node]["offset_g"])

    def test_operator_sign_hint(self):
        self.assertIn("TRÁI = góc +X",m.axis_sign_hint("x"))
        self.assertIn("PHẢI = góc -X",m.axis_sign_hint("x"))
        self.assertIn("N0 = góc +Y",m.axis_sign_hint("y"))
        self.assertIn("N7 = góc -Y",m.axis_sign_hint("y"))
        with self.assertRaises(ValueError):
            m.axis_sign_hint("z")

    def test_signed_input(self):
        self.assertEqual(m.number("-12,4"),-12.4)
        self.assertEqual(m.number("+17.2"),17.2)
        for value in ("nan","inf","-81","x"):
            with self.assertRaises(ValueError): m.number(value)

    def test_arbitrary_markers_and_exclusion(self):
        p=[m.window(133.2,.2),m.window(158.1,-11.4),m.window(192.9,7.5)]
        self.assertEqual(m.validate_windows(p,240),p)
        for bad in ([m.window(129,0)], [m.window(135,8)], [p[0],m.window(140,8)],
                    [p[0],m.window(232,8)], [dict(p[0],end_s=140.1)]):
            with self.assertRaises(ValueError): m.validate_windows(bad,240)
        self.assertEqual(p[1]["start_s"],160.1)
        self.assertEqual(p[1]["end_s"],166.1)

    def test_manual_analyzer_keeps_custom_duration(self):
        a=w.Analyzer("angle-x",None,".",manual_windows=[m.window(132,0)],duration_override=420)
        self.assertEqual(a.duration,420)
        self.assertEqual(w.Analyzer("angle-x",None,".").duration,w.run_seconds("angle-x"))
        with self.assertRaises(ValueError):
            w.Analyzer("angle-x",None,".",duration_override=420)

    def test_manual_rejected_by_fixed_score_and_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"source.json"
            ref=Path(tmp)/"ref.json"
            src.write_text(json.dumps({"manual_angle_schema":m.SCHEMA,"mode":"angle-x","status":"PASS"}))
            ref.write_text("{}")
            with self.assertRaisesRegex(ValueError,"Manual angle pilot"):
                w.reference_score(src,ref,Path(tmp)/"score.json")
            with self.assertRaisesRegex(ValueError,"Manual angle pilot"):
                w.verdict_bundle([src],Path(tmp)/"summary.json")

    def test_stillness_rejects_motion_and_gap(self):
        times=np.arange(600)*.01
        data=np.column_stack((times,np.tile([0,0,8192,0,0,0],(600,1))))
        self.assertTrue(m.stillness(data,np.zeros(3),np.zeros(3))["pass_gate"])
        data[200:210,4]=100
        self.assertFalse(m.stillness(data,np.zeros(3),np.zeros(3))["pass_gate"])
        data[200:210,4]=0
        self.assertFalse(m.stillness(data[10:500],np.zeros(3),np.zeros(3))["pass_gate"])

    def test_score_only_marked_and_static(self):
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)
            windows=[m.window(132,0),m.window(147,-12.5)]
            for name in ("serial.bin","report.json","manual_angles.json","workflow.json"):
                (source/name).write_text("synthetic host fixture")
            with (source/"samples.csv").open("w",newline="") as f:
                writer=csv.writer(f); writer.writerow(w.CSV_FIELDS)
                for i,p in enumerate(windows):
                    for j in range(600):
                        t=p["start_s"]+j*.01
                        for n in range(8):
                            writer.writerow([n,w.CS[n],j+1,round(t*1e6),0,0,0,8192,0 if i==0 else 200,0,0])
            a=SimpleNamespace(fit_report=[{"gyro_mean_dps":[0,0,0]}]*8,accel_offsets=np.zeros((8,3)))
            poses={str(i):dict(count=230,ekf_angles=[[p["reference_deg"]+.5,0,0]]*8,
                               baseline_angles=[[p["reference_deg"]+1,0,0]]*8) for i,p in enumerate(windows)}
            s=m.score_manual(source,{"start_mcu_us":0},a,windows,{"axis":"x","uncertainty_deg":None},
                             {"status":"PASS","analysis":{"poses":poses}})
            self.assertEqual(s["valid_poses"],1)
            self.assertAlmostEqual(s["metrics"]["ekf"]["rmse_deg"],.5)
            self.assertFalse(s["poses"][1]["eligible"])
            self.assertEqual(s["status"],"PILOT_COMPARISON")

if __name__=="__main__":
    unittest.main()
