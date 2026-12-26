import csv
import tempfile
import unittest
from pathlib import Path

import numpy as np

from spi8_accel_cal import SixFace, FACES, START_S, SLOT_S, sample_slot, calibration_from_workflow, validated_offsets
from spi8_read_timing import read_timing
import spi8_workflow as w


class CalibrationTests(unittest.TestCase):
    def build(self, corrupt=None):
        cal=SixFace()
        b=np.array([.02,-.03,.015])
        for j in range(12):
            f=FACES[j%6]; axis="XYZ".index(f[1])
            truth=np.zeros(3);truth[axis]=1 if f[0]=="+" else -1
            for n in range(8):
                raw=np.rint((truth+b+n*.001)*8192).astype(int)
                if corrupt=="wrong" and n==2 and j==0:
                    raw=-raw
                times=START_S+j*SLOT_S+17+np.arange(1200)*.01
                a=np.column_stack((times,np.tile([*raw,0,0,0],(1200,1))))
                if corrupt=="moving" and j==6 and n==4:
                    a[500:520,4]=1000
                if corrupt=="missing" and j==11 and n==7:
                    a=a[:300]
                if corrupt=="changed" and j==7 and n==5:
                    a[:,2]+=1200
                cal.rows[j][n]=a.tolist()
        return cal.report(),b

    def test_fit_and_independent_verify(self):
        r,b=self.build()
        self.assertTrue(r["all_nodes_pass"])
        offsets=validated_offsets(r)
        np.testing.assert_allclose(offsets,b+np.arange(8)[:,None]*.001,atol=.00013)
        for n in r["nodes"].values():
            self.assertLess(n["after_rmse_g"],n["before_rmse_g"])
            self.assertLess(n["after_rmse_g"],.00013)

    def test_bad_physical_holds_and_verify_fail(self):
        for problem in ("wrong","moving","missing","changed"):
            with self.subTest(problem=problem):
                r,_=self.build(problem)
                self.assertFalse(r["all_nodes_pass"])
                with self.assertRaises(ValueError):
                    validated_offsets(r)

    def test_source_provenance_and_common_offset(self):
        r,b=self.build()
        workflow=dict(mode="accel-cal",status="PASS",gates={"raw_transport":True,"accel_six_face_8":True},
                      raw_sha256={f:"a"*64 for f in ("serial.bin","samples.csv","report.json")},
                      analysis={"accel_calibration":r})
        info=calibration_from_workflow(workflow,"b"*64)
        offset=validated_offsets(info["calibration"])[0]
        # Both orientation estimates see the same corrected +Z gravity.
        node=w.LiveNode([0,0,0],"+Y",offset)
        axes=[*np.rint((np.array([0,0,1])+b)*8192).astype(int),0,0,0]
        q,base,_,_=node.update(0,axes)
        np.testing.assert_allclose(node.last_acc,[0,0,1],atol=.00013)
        np.testing.assert_allclose(q,base,atol=1e-12)
        workflow["sample_origin"]="SYNTHETIC_ONLY"
        with self.assertRaises(ValueError):calibration_from_workflow(workflow,"b"*64)
        del workflow["sample_origin"]
        workflow["status"]="FAIL"
        with self.assertRaises(ValueError):calibration_from_workflow(workflow,"b"*64)

    def test_cue_boundary_and_phase(self):
        self.assertIsNone(sample_slot(START_S+16.9))
        self.assertEqual(sample_slot(START_S+17),0)
        self.assertIsNone(sample_slot(START_S+29))
        self.assertEqual(sample_slot(START_S+SLOT_S*6+18),6)


class TimingTests(unittest.TestCase):
    def test_read_groups_not_adc_or_transport_loss(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"samples.csv"
            with p.open("w",newline="") as f:
                writer=csv.writer(f);writer.writerow(["node","mcu_read_begin_us"])
                writer.writerow([7,900]) # partial before first anchor
                for k in range(3):
                    for n in range(8):
                        if k==1 and n==3:continue
                        writer.writerow([n,1000+k*10000+n*300])
                        if k==1 and n==4:writer.writerow([n,1000+k*10000+n*300+20])
            r=read_timing(p,{"gates":{"transport_integrity":True}})
            self.assertEqual(r["complete_group_read_span_us"]["max_us"],2100)
            self.assertEqual(r["complete_group_read_span_us"]["count"],1)
            self.assertEqual(r["invalid_windows"],1)
            self.assertEqual(r["windows_missing_node"],1)
            self.assertEqual(r["windows_repeated_node"],1)
            self.assertEqual(r["observed_missing_or_duplicate_packets"],0)
            self.assertIsNone(read_timing(p,{})["observed_missing_or_duplicate_packets"])
