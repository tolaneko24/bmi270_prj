"""Host only: known signals, independent reference, fail-closed integration."""
import csv
import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import spi8_workflow as w
from curve_geometry import rotate

LAYOUT=dict(schema="tung.spi8.layout.v1", distances_mm=[65.]*7,
            tangent_sensor_axes=["+X"]*8,flat_alignment_confirmed=True,ruler_resolution_mm=1.)


class WorkflowTests(unittest.TestCase):
    def test_static_bias_fit_verify_separate_and_contamination(self):
        times=np.arange(6000)*.01
        a=np.column_stack((times,np.tile([0,0,8192,10,-20,5],(6000,1))))
        fit=w.static_stats(a)
        self.assertTrue(fit["stillness_gate"])
        ver=w.static_stats(a,np.asarray(fit["gyro_mean_dps"]))
        self.assertTrue(ver["residual_gate"])
        a[:,4]+=10
        self.assertFalse(w.static_stats(a,np.asarray(fit["gyro_mean_dps"]))["residual_gate"])
        a[:100,4]+=500
        self.assertFalse(w.static_stats(a)["stillness_gate"])

    def test_mount_mapping_and_dynamic_tangent(self):
        for direction in ("+X","-X","+Y","-Y"):
            n=w.LiveNode([0,0,0],direction)
            q,*_=n.update(0,[0,0,8192,0,0,0])
            np.testing.assert_allclose(rotate(q,(1,0,0)),(1,0,0),atol=1e-10)
        n=w.LiveNode([0,0,0],"+X")
        rate=30
        for k in range(101):
            t=k*.01
            theta=math.radians(rate*t)
            q,base,gyro,_=n.update(t,[round(-8192*math.sin(theta)),0,
                                      round(8192*math.cos(theta)),0,round(rate*65.536),0])
        self.assertAlmostEqual(w.angle_deg(q)[1],30,delta=.5)
        self.assertAlmostEqual(w.angle_deg(base)[1],30,delta=.5)
        with self.assertRaises(ValueError):n.update(1.10,[0,0,8192,0,0,0])

    def test_identity_rejects_all_modules_moving_together(self):
        a=w.Analyzer("identity",None,".")
        for i in range(8):
            for j in range(8):
                a.identity[i][j]=[[20 if i==j else .1,0,0]]*500
        self.assertTrue(a.report()["gates"]["isolated_motion_8"])
        a.identity[2][4]=[[20,0,0]]*500
        self.assertFalse(a.report()["gates"]["isolated_motion_8"])

    def test_cross_python_mean_tolerance_only(self):
        import copy
        a={"status":"complete","nodes":{"N0":{"mean_accel_norm_g":1.0001,"records":3000}}}
        b=copy.deepcopy(a)
        b["nodes"]["N0"]["mean_accel_norm_g"]+=4e-15
        self.assertTrue(w.reports_match(a,b))
        b["nodes"]["N0"]["records"]+=1
        self.assertFalse(w.reports_match(a,b))
        b=copy.deepcopy(a)
        b["nodes"]["N0"]["mean_accel_norm_g"]+=1e-6
        self.assertFalse(w.reports_match(a,b))
        b=copy.deepcopy(a)
        del b["nodes"]["N0"]["mean_accel_norm_g"]
        self.assertFalse(w.reports_match(a,b))
        a["nodes"]["N0"]["mean_accel_norm_g"]=None
        self.assertFalse(w.reports_match(a,b))

    def test_phase_boundaries(self):
        self.assertIsNone(w.phase_index("identity",8.1))
        self.assertEqual(w.phase_index("identity",9),0)
        self.assertEqual(w.phase_index("identity",5+7*12+4),7)
        self.assertEqual(w.phase_index("angle-x",137),0)
        self.assertEqual(w.phase_index("shape",130+3*12+8),3)

    def test_extended_pose_schedule_preserves_static_window(self):
        for mode, count in (("angle-x",7),("angle-y",7),("shape",4)):
            self.assertEqual(w.run_seconds(mode,20),130+count*27+5)
            a=w.Analyzer(mode,LAYOUT,".",transition_seconds=20)
            self.assertEqual(a.duration,w.run_seconds(mode,20))
            for i in range(count):
                start=130+i*27
                self.assertIn("CHUYỂN THẾ",w.cues(mode,start+19.99,20))
                self.assertIn("GIỮ YÊN MỐC",w.cues(mode,start+20,20))
                self.assertIsNone(w.phase_index(mode,start+21.99,20))
                self.assertEqual(w.phase_index(mode,start+22,20),i)
                self.assertEqual(w.phase_index(mode,start+26.49,20),i)
                self.assertIsNone(w.phase_index(mode,start+26.5,20))
            self.assertIsNone(w.phase_index(mode,a.duration-1,20))
        self.assertEqual(w.run_seconds("angle-x"),219)
        self.assertEqual(w.run_seconds("shape"),183)
        self.assertEqual(w.run_seconds("demo"),190)
        for mode, seconds in (("demo",20),("angle-x",4),("shape",51)):
            with self.assertRaises(ValueError):w.run_seconds(mode,seconds)

    def test_replay_rejects_wrong_pose_schedule_before_decoding(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)
            w.write_json(p/"report.json",dict(status="complete",requested_seconds=w.run_seconds("angle-x",20)))
            w.write_json(p/"workflow.json",dict(mode="angle-x",layout=LAYOUT,pose_transition_seconds=20))
            with self.assertRaisesRegex(ValueError,"mode/duration/layout mismatch"):
                w.audit_source(p,"angle-x",LAYOUT,5)

    def test_coherent_and_rejected_curve_no_old_points(self):
        with tempfile.TemporaryDirectory() as temp:
            a=w.Analyzer("demo",LAYOUT,temp)
            a.open()
            a.begin(1000000)
            a.fit_report=[dict(stillness_gate=True)]*8
            a.verify_report=[dict(stillness_gate=True,residual_gate=True)]*8
            a.filters=[w.LiveNode([0,0,0],"+X") for _ in range(8)]
            for k in range(5):
                for node in range(8):
                    t=129.990+k*.01+node*.0004
                    a.row((node,w.CS[node],k+1,1000000+round(t*1e6),0,0,0,8192,0,0,0))
            self.assertGreater(a.valid,0)
            a.close()
            frames=[json.loads(x) for x in (Path(temp)/"curve.jsonl").read_text().splitlines()]
            good=next(f for f in frames if f["status"]=="OK")
            np.testing.assert_allclose(good["points_m"][-1],[.455,0,0],atol=1e-9)
            np.testing.assert_allclose(good["pelvis_points_m"][-1],[.455,0,0],atol=1e-9)
            np.testing.assert_allclose(good["pelvis_points_m"][0],[0,0,0],atol=1e-9)

            b=w.Analyzer("demo",LAYOUT,Path(temp)/"bad")
            b.out.mkdir()
            b.open();b.begin(0)
            b.fit_report=a.fit_report;b.verify_report=a.verify_report
            b.filters=[w.LiveNode([0,0,0],"+X") for _ in range(8)]
            for k in range(10):
                for node in range(8):
                    t=129.990+k*.01+node*.00125
                    b.row((node,w.CS[node],k+1,round(t*1e6),0,0,0,8192,0,0,0))
            b.close()
            self.assertEqual(b.valid,0)
            frames=[json.loads(x) for x in (b.out/"curve.jsonl").read_text().splitlines()]
            self.assertTrue(frames)
            self.assertTrue(all(f["status"]!="OK" and not f["points_m"] for f in frames))

    def test_reference_is_unfitted_and_bad_truth_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)
            poses={}
            for i,v in enumerate(w.ANGLES):
                poses[str(i)]=dict(ekf_angles=[[v+.5,0,0]]*8,baseline_angles=[[v+1,0,0]]*8)
            w.write_json(p/"workflow.json",dict(status="PASS",mode="angle-x",analysis=dict(poses=poses)))
            r=dict(independent_reference_confirmed=True,reference_description="host fixture",
                   uncertainty_deg=.1,angles_deg=list(w.ANGLES))
            w.write_json(p/"ref.json",r)
            with patch("builtins.print"):
                self.assertEqual(w.reference_score(p/"workflow.json",p/"ref.json",p/"score.json"),0)
                r["angles_deg"]=[v+10 for v in w.ANGLES]
                w.write_json(p/"ref.json",r)
                self.assertEqual(w.reference_score(p/"workflow.json",p/"ref.json",p/"score2.json"),1)


if __name__=="__main__":
    unittest.main()
