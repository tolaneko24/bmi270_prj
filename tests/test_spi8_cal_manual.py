"""Host-only manual calibration integration and provenance validation."""
import csv
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from capture_spi_eight import CS, CSV_FIELDS
from spi8_accel_cal import FACES, manual_slot_label, manual_slot_prefix, calibration_from_workflow
from spi8_cal_manual import read_face, collect


def synthetic_rows(slot, motion=False):
    face=FACES[slot%6]
    a=[0,0,0]
    a["XYZ".index(face[1])]=8192 if face[0]=="+" else -8192
    return [[[17+k*.01,*a,0,0,(500 if motion and k%2 else 0)]
             for k in range(1200)] for _ in CS]


class ManualTests(unittest.TestCase):
    def test_predeclared_window_ignores_motion_outside_but_keeps_inside(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)
            with (p/"samples.csv").open("w",newline="") as f:
                w=csv.writer(f);w.writerow(CSV_FIELDS)
                for k in range(3000):
                    for n,cs in enumerate(CS):
                        w.writerow((n,cs,k+1,100000+k*10000+n*10,k,8192,0,0,0,0,
                                    400 if k<1700 else 0))
            r=dict(start_mcu_us=100000,run_end=dict(counts=[3000]*8))
            rows,stats=read_face(p,r,0)
            self.assertTrue(all(v["pass_gate"] for v in stats))
            self.assertEqual(len(rows[0]),1200)
            self.assertGreaterEqual(rows[0][0][0],17)
            self.assertLess(rows[0][-1][0],29)
            self.assertFalse(any(v["pass_gate"] for v in read_face(p,r,1)[1]))

    def test_attempt_retry_and_12_distinct_sources(self):
        import hashlib,json
        from spi8_accel_cal import face_stats
        calls=[]
        def attempt(port,path,slot):
            path.mkdir()
            calls.append(slot)
            rows=synthetic_rows(slot,motion=len(calls)==1)
            stats=[face_stats(r,FACES[slot%6]) for r in rows]
            hashes={f:hashlib.sha256(f"{path.name}/{f}".encode()).hexdigest()
                    for f in ("serial.bin","samples.csv","report.json")}
            return rows,stats,{"raw_transport":True},hashes,None
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)/"cal"
            with patch("spi8_cal_manual.face_attempt",side_effect=attempt),patch("builtins.input",return_value=""),patch("builtins.print"):
                self.assertEqual(collect("COM5",out),0)
            r=json.loads((out/"workflow.json").read_text())
            self.assertEqual(calls,[0,0,*range(1,12)])
            self.assertEqual(r["status"],"PASS")
            self.assertEqual(len(r["attempts"]),13)
            self.assertEqual(len(r["raw_sha256"]),36)
            self.assertEqual(r["selected_attempts"]["FIT +X"],manual_slot_prefix(0)+"002")
            self.assertEqual(calibration_from_workflow(r,"a"*64)["acquisition"],r["acquisition"])
            key=r["selected_attempts"][manual_slot_label(1)]+"/serial.bin"
            r["raw_sha256"][key]=r["raw_sha256"][r["selected_attempts"][manual_slot_label(0)]+"/serial.bin"]
            with self.assertRaises(ValueError):
                calibration_from_workflow(r,"a"*64)


if __name__=="__main__":
    unittest.main()
