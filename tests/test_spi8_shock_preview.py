"""Host checks for view-only shock handling; no hardware or GUI speed claim."""
import csv
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import spi8_workflow as w
from spi8_fast_viewer import FastViewer, damp_frame, drawable

LAYOUT = dict(distances_mm=[64.]*7, tangent_sensor_axes=["+Y"]*8)


def batch(i, clipped=()):
    return [(n, w.CS[n], i+1, 140_000_000+i*10000+n*200, 0, 0, 0, 8192, 0,
             32767 if n in clipped else 0, 0) for n in range(8)]


class ShockTests(unittest.TestCase):
    def setup_run(self, enabled=True):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        frames = []
        a = w.Analyzer("demo", LAYOUT, tmp.name, frames.append,
                       align_time=True, shock_preview=enabled)
        a.begin(0)
        a.open()
        self.addCleanup(a.close)
        a.fit_report = [dict(stillness_gate=True)]*8
        a.verify_report = [dict(stillness_gate=True, residual_gate=True)]*8
        a.filters = [w.LiveNode([0,0,0], "+Y") for _ in range(8)]
        for i in range(6):
            a.rows(batch(i))
        return a, frames

    def test_rails_repeated_holdoff_and_resume_only_in_preview(self):
        a, frames = self.setup_run()
        self.assertEqual(frames[-1]["status"], "OK")
        a.rows(batch(6, [0,5]))
        before = a.processed, a.valid, a.frames
        frozen = a.filters[0].last
        for i in range(7,40):
            a.rows(batch(i, [1] if i==10 else []))
        self.assertEqual(frames[-1]["status"], "SHOCK_HOLD")
        for i in range(40,55):
            a.rows(batch(i))
        self.assertEqual(frames[-1]["status"], "PREVIEW_ONLY")
        self.assertEqual(len(frames[-1]["pelvis_points_m"]), 8)
        self.assertEqual(a.filters[0].last, frozen)
        self.assertEqual((a.processed,a.valid,a.frames), before)
        a.rows(batch(55,[7]))
        self.assertEqual(frames[-1]["status"], "SHOCK_HOLD")
        report = a.report()
        self.assertFalse(report["gates"]["filter_completed"])
        self.assertEqual(report["error"], "raw saturation")
        first,second = report["shock_preview"]["events"]
        self.assertEqual(first["rows"],3)
        self.assertEqual(second["axes_by_node"],{"N7":["gy"]})
        self.assertIsNone(second["resumed_s"])
        a.close()
        with (a.out/"orientation.csv").open() as f:
            self.assertEqual(len(list(csv.DictReader(f))),before[0])
        self.assertEqual(len((a.out/"curve.jsonl").read_text().splitlines()),before[2])

    def test_default_stops_and_early_clip_is_strict(self):
        for enabled in (False, True):
            a, frames = self.setup_run(enabled)
            if enabled:
                a.start += 11_000_000
            a.rows(batch(6,[0]))
            self.assertIsNone(a.preview)
            self.assertEqual(a.error,"raw saturation")
            self.assertEqual(frames[-1]["status"],"FAILED")

    def test_preview_does_not_bridge_a_time_gap(self):
        a, frames = self.setup_run()
        a.rows(batch(6,[3]))
        a.rows(batch(14))
        self.assertIn("time gap",a.error)
        self.assertEqual(frames[-1]["status"],"FAILED")

    def test_no_other_modes(self):
        for mode, aligned in (("angle-x",True),("yaw-demo",True),("demo",False)):
            with self.assertRaises(ValueError):
                w.Analyzer(mode,LAYOUT,"unused",align_time=aligned,shock_preview=True)

    def test_smoothing_has_no_feedback_or_stale_hold(self):
        def frame(value,us):
            points = [[value,0.,0.]]*8
            return dict(status="OK",t_eval_us=us,pelvis_points_m=points,pelvis_baseline_points_m=points)
        old,new = frame(0.,0),frame(1.,80000)
        view = damp_frame(old,new,80)
        self.assertAlmostEqual(view["pelvis_points_m"][0][0],.63212056)
        self.assertEqual(new["pelvis_points_m"][0][0],1.)
        self.assertIs(new,damp_frame(old,new,0))
        new["status"]="PREVIEW_ONLY"
        self.assertIs(new,damp_frame(old,new,80))
        new["status"]="OK"
        new["t_eval_us"]=151000
        self.assertIs(new,damp_frame(old,new,80))

    def test_canvas_separates_preview_and_clears_stale_frames(self):
        a,frames = self.setup_run()
        a.rows(batch(6,[0]))
        for i in range(7,48):
            a.rows(batch(i))
        f=frames[-1]
        state=dict(frame=f,latest_read_us=f["t_eval_us"],arrival=10.)
        self.assertFalse(drawable(state,10.1,False))
        self.assertTrue(drawable(state,10.1,False,allow_preview=True))
        self.assertFalse(drawable(state,10.1,True,allow_preview=True))
        viewer=FastViewer.__new__(FastViewer)
        viewer.root,viewer.status,viewer.detail,viewer.redraw=Mock(),Mock(),Mock(),Mock()
        viewer.tk=SimpleNamespace(TclError=RuntimeError)
        viewer.frame=viewer.signature=None
        viewer.closed=False
        viewer.pelvis=viewer.dirty=True
        viewer.enable_damping()
        with patch("spi8_fast_viewer.time.monotonic",return_value=10.1):
            self.assertIsNone(viewer.tick(state))
            self.assertIsNone(viewer.tick(state))
            self.assertEqual(viewer.preview_rendered,1)
            self.assertEqual(viewer.frame["status"],"PREVIEW_ONLY")
        with patch("spi8_fast_viewer.time.monotonic",return_value=10.6):
            self.assertIsNone(viewer.tick(state))
            self.assertIsNone(viewer.frame)
