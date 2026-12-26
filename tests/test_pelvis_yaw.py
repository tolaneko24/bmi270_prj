import math
import unittest

import numpy as np
from curve_geometry import qaxis, qmul, rotate
from pelvis_yaw import NeutralYaw, pelvic_points, relative_heading


def yaw(deg):
    return qaxis((0, 0, 1), math.radians(deg))


class PelvisYawTests(unittest.TestCase):
    def test_common_rigid_rotation_cancels_with_N0_anchor(self):
        qs = [qmul(yaw(i*4), qaxis((0,1,0), i*.05)) for i in range(8)]
        common = qmul(yaw(68), qaxis((1,0,0), .5))
        before = pelvic_points(qs, [.065]*7)
        after = pelvic_points([qmul(common,q) for q in qs], [.065]*7)
        np.testing.assert_allclose(before, after, atol=1e-12)
        self.assertEqual(before[0], (0.,0.,0.))

    def test_common_yaw_cancels_independent_error_remains(self):
        qs = [yaw(30+i*3) for i in range(8)]
        np.testing.assert_allclose(np.degrees(relative_heading(qs)), np.arange(8)*3, atol=1e-10)
        vertical = qaxis((0,1,0), math.pi/2)
        self.assertEqual(relative_heading([vertical]*8), [None]*8)

    def test_explicit_neutral_corrects_relative_drift_and_preserves_tilt(self):
        n = NeutralYaw([1, 2])
        qs = [qmul(yaw(30+i*2),qaxis((0,1,0), .04)) for i in range(8)]
        for k in range(90):
            n.step(170+k*.03,qs,[(0,0,1)]*8,[(0,0,0)]*8)
        self.assertEqual(set(n.events), {1})
        corrected = n.corrected(qs)
        np.testing.assert_allclose(relative_heading(corrected), [0]*8, atol=1e-12)
        np.testing.assert_allclose(corrected[0], qs[0], atol=1e-12)
        for q, qc in zip(qs,corrected):
            # Body-frame gravity preserved by left yaw correction.
            from curve_geometry import qconjugate
            np.testing.assert_allclose(rotate(qconjugate(q),(0,0,1)),
                                       rotate(qconjugate(qc),(0,0,1)),atol=1e-12)
        # A subsequent real turning motion is not erased by a constant offset.
        curved = [qmul(yaw(i*4),q) for i,q in enumerate(qs)]
        for k in range(90):
            n.step(190+k*.03,curved,[(0,0,1)]*8,[(0,0,0)]*8)
        np.testing.assert_allclose(np.degrees(relative_heading(n.corrected(curved))),
                                   np.arange(8)*4, atol=1e-10)
        # Second known neutral return replaces rather than accumulates offsets.
        qs2 = [yaw(35+i*3) for i in range(8)]
        for k in range(90):
            n.step(210+k*.03,qs2,[(0,0,1)]*8,[(0,0,0)]*8)
        self.assertEqual(set(n.events), {1,2})
        np.testing.assert_allclose(relative_heading(n.corrected(qs2)), [0]*8, atol=1e-12)

    def test_unconfirmed_motion_nonflat_and_discontinuity_never_update(self):
        qs = [yaw(i*3) for i in range(8)]
        flat = [(0,0,1)]*8
        still = [(0,0,0)]*8
        n = NeutralYaw()
        for k in range(100):
            n.step(170+k*.03,qs,flat,still)
        self.assertEqual(n.events,{})
        n = NeutralYaw([1])
        for k in range(100):
            n.step(170+k*.03,qs,flat,[(0,0,3)]*8)
        self.assertEqual(n.events,{})
        tipped = [qmul(yaw(i*3),qaxis((0,1,0),.3)) for i in range(8)]
        for k in range(100):
            n.step(173+k*.03,tipped,flat,still)
        self.assertEqual(n.events,{})
        for k in range(20):
            n.step(176+k*.2,qs,flat,still)
        self.assertEqual(n.events,{})
        self.assertEqual(n.report()["slots"]["1"]["status"],"NOT_APPLIED")

    def test_reject_breaks_still_window(self):
        n = NeutralYaw([1])
        qs = [yaw(i*3) for i in range(8)]
        for k in range(70):
            if k%30==0:
                n.reject()
            n.step(170+k*.03,qs,[(0,0,1)]*8,[(0,0,0)]*8)
        self.assertEqual(n.events,{})
