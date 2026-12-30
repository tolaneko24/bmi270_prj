"""Host-only tests of orthographic projection, viewport stale rejection and cal."""
import math
import unittest
from unittest.mock import Mock, patch
from types import SimpleNamespace
from spi8_fast_viewer import project, drawable, FastViewer
import spi8_workflow as w


class FastViewerTests(unittest.TestCase):
    def state(self):
        p=[[i*.064,0.,0.] for i in range(8)]
        return dict(frame=dict(status="OK",frame_seq=1,t_s=130.,t_eval_us=1_000_000,
                               pelvis_points_m=p,pelvis_baseline_points_m=p),
                    latest_read_us=1_014_000,arrival=10.,cue="TEST")

    def test_orthographic_orbit(self):
        x0,y0=project([(0,0,0)],0,0,1,800,600)[0]
        self.assertEqual((x0,y0),(400.,300.))
        pts=project([(0,1,0),(0,0,1)],0,0,1,800,600)
        self.assertGreater(pts[0][0],x0)
        self.assertLess(pts[1][1],y0)
        self.assertLess(project([(1,0,0)],math.pi/2,0,1,800,600)[0][0],x0)
        self.assertEqual(project([(0,0,0)],2,1,1,800,600)[0],(x0,y0))

    def test_bad_dimensions_and_nonfinite(self):
        for length in (0,-1,float("nan")):
            with self.assertRaises(ValueError):project([(0,0,0)],0,0,length,800,600)
        with self.assertRaises(ValueError):project([(0,float("nan"),0)],0,0,1,800,600)

    def test_stale_invalid_and_processing_failure(self):
        s=self.state()
        self.assertTrue(drawable(s,10.2,False))
        self.assertFalse(drawable(s,10.501,False))
        self.assertFalse(drawable(s,9.99,False))
        self.assertFalse(drawable(s,10.2,True))
        s["latest_read_us"]=1_150_001
        self.assertFalse(drawable(s,10.2,False))
        s["latest_read_us"]=999_999
        self.assertFalse(drawable(s,10.2,False))
        s["latest_read_us"]=1_000_000
        s["frame"]["status"]="REJECTED"
        self.assertFalse(drawable(s,10.2,False))

    def test_wrong_points_are_rejected(self):
        s=self.state()
        s["frame"]["pelvis_baseline_points_m"]=[]
        self.assertFalse(drawable(s,10.1,False))
        s=self.state()
        s["frame"]["pelvis_points_m"][0]=[0,float("nan"),0]
        self.assertFalse(drawable(s,10.1,False))

    def test_tick_counts_new_valid_frame_and_clears_stale(self):
        viewer=FastViewer.__new__(FastViewer)
        viewer.root=Mock()
        viewer.tk=SimpleNamespace(TclError=RuntimeError)
        viewer.status=Mock()
        viewer.detail=Mock()
        viewer.redraw=Mock()
        viewer.closed=False
        viewer.pelvis=True
        viewer.frame=None
        viewer.signature=None
        viewer.dirty=True
        s=self.state()
        with patch("spi8_fast_viewer.time.monotonic",return_value=10.1):
            self.assertEqual(viewer.tick(s),(1,14.))
            self.assertIsNone(viewer.tick(s))
            viewer.dirty=True
            self.assertIsNone(viewer.tick(s)) # camera orbit redraw is not a new frame
            self.assertEqual(viewer.redraw.call_count,2)
        with patch("spi8_fast_viewer.time.monotonic",return_value=10.6):
            self.assertIsNone(viewer.tick(s))
            self.assertIsNone(viewer.frame)
            self.assertEqual(viewer.redraw.call_count,3)

    def test_snapshot_provenance(self):
        cal=w.bundled_calibration()
        self.assertEqual(cal["workflow_sha256"],"39210348f010cf9ae99259a8f851bd01653580fd46807760bbf15d4aea0acc89")
        self.assertEqual(cal["offset_snapshot_sha256"],"15e21f45ddc49c0ecddf9022485a116d620af23834c45f4d86acc5dd8ed5e97d")
        self.assertEqual(w.validated_offsets(cal["calibration"]).shape,(8,3))


if __name__=="__main__":
    unittest.main()
