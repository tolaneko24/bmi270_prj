"""Known continuous motion and explicit missing/stale timestamp rejection."""
import json
import math
from pathlib import Path
import tempfile
import unittest

import numpy as np

from curve_geometry import qaxis, rotate
from spi8_time_align import ReadTimeAligner, DELAY_US, slerp
import spi8_workflow as w


class AlignTests(unittest.TestCase):
    def test_sign_and_continuous_rotation(self):
        q=qaxis((0,0,1), math.radians(90))
        np.testing.assert_allclose(rotate(slerp((1,0,0,0),-np.asarray(q),.5),(1,0,0)),
                                   (2**-.5,2**-.5,0),atol=1e-12)
        a=ReadTimeAligner()
        rate=math.radians(200)
        for us in range(0, 50000, 10000):
            for node in range(8):
                stamp=us+node*1250
                p=qaxis((0,0,1),rate*stamp/1e6)
                a.add(node,stamp,p,p)
        r=a.at(48750)
        self.assertIsNotNone(r)
        target=48750-DELAY_US
        self.assertEqual(r["target_us"],target)
        for (lo,hi),q,b in zip(r["bounds_us"],r["qs"],r["baselines"]):
            self.assertLessEqual(lo,target)
            self.assertGreaterEqual(hi,target)
            self.assertLessEqual(hi,48750)
            expected=rotate(qaxis((0,0,1),rate*target/1e6),(1,0,0))
            np.testing.assert_allclose(rotate(q,(1,0,0)),expected,atol=1e-9)
            np.testing.assert_allclose(q,b,atol=1e-12)

    def test_missing_stale_gap_and_time_reversal(self):
        a=ReadTimeAligner()
        q=(1,0,0,0)
        for n in range(7):
            for t in (0,10000,20000,30000):
                a.add(n,t,q,q)
        self.assertIsNone(a.at(30000))
        for t in (0,30000):
            a.add(7,t,q,q)
        self.assertIsNone(a.at(30000))  # N7 bracket exceeds 25 ms.
        a.add(7,40000,q,q)
        self.assertIsNone(a.at(100000)) # no future bracket, no stale hold
        with self.assertRaises(ValueError):
            a.add(7,39000,q,q)

    def test_analyzer_aligned_frames_preserve_raw_spread(self):
        layout=dict(schema="tung.spi8.layout.v1",distances_mm=[65.]*7,
                    tangent_sensor_axes=["+X"]*8,flat_alignment_confirmed=True,ruler_resolution_mm=1.)
        with tempfile.TemporaryDirectory() as temp:
            a=w.Analyzer("demo",layout,temp,align_time=True)
            a.open();a.begin(0)
            a.fit_report=[dict(stillness_gate=True)]*8
            a.verify_report=[dict(stillness_gate=True,residual_gate=True)]*8
            a.filters=[w.LiveNode([0,0,0],"+X") for _ in range(8)]
            for k in range(35):
                for n in range(8):
                    t=129.95+k*.01+n*.00125
                    a.row((n,w.CS[n],k+1,round(t*1e6),0,0,0,8192,0,0,0))
            a.close()
            fs=[json.loads(line) for line in (Path(temp)/"curve.jsonl").read_text().splitlines()]
            self.assertGreater(len(fs),5)
            self.assertTrue(all(f["status"]=="OK" for f in fs))
            self.assertTrue(all(f["read_span_us"]>5000 for f in fs))
            for f in fs:
                np.testing.assert_allclose(f["points_m"][-1],[.455,0,0],atol=1e-9)
                self.assertEqual(f["time_alignment"]["target_us"],f["t_eval_us"]-DELAY_US)
            r=a.report()
            self.assertTrue(r["gates"]["aligned_brackets_valid"])
            self.assertFalse(r["time_alignment"]["raw_group_5ms_met"])
            self.assertNotIn("strict_skew",r["gates"])


if __name__ == "__main__":
    unittest.main()
