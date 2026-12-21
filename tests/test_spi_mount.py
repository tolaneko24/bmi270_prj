"""Synthetic mounting direction/stability acceptance tests; no real geometry claims."""
import math
import unittest
import check_spi_mount as m

def fixture(before=0., loaded=0., after=0., noisy=False):
    node=3
    rows=[]
    for k in range(3000):
        t=k*.01
        angle=before if t<12 else loaded if t<20 else after
        rad=math.radians(angle)
        # Gravity direction changes around a single axis; additive gyro bias
        # is not mistaken for static motion.
        x=round(8192*math.sin(rad)) + (1000 if noisy and k%2 else 0)
        z=round(8192*math.cos(rad))
        rows.append((node,m.CS[node],k+1,1000000+10000*k,k*256,x,0,z,12,-18,3))
    raw=dict(status="complete",mount_node=node,start_mcu_us=1000000,
        nodes={"N3":dict(observed_read_hz=100,p95_read_gap_ms=10,max_read_gap_ms=10,
                         zero_sensor_counter_deltas=0,saturated_rows=0,records=len(rows))})
    return rows,raw

class MountTests(unittest.TestCase):
    def score(self,**kwargs):
        rows,raw=fixture(**kwargs)
        return m.evaluate(rows,raw,3,True,True,True)

    def test_flat_and_slight_tilt_pass(self):
        r=self.score(before=1.5,loaded=1.7,after=1.5)
        self.assertEqual(r["status"],"PASS",r)
        self.assertAlmostEqual(r["loaded_direction_change_deg"],.2,delta=.02)
        self.assertAlmostEqual(r["windows"]["before"]["apparent_tilt_deg"],1.5,delta=.02)

    def test_tilt_requires_confirmation_not_automatic_rebuild(self):
        self.assertEqual(self.score(before=3,loaded=3,after=3)["status"],"CHECK_TILT")
        self.assertEqual(self.score(before=8,loaded=8,after=8)["status"],"CHECK_TILT_HIGH")
        self.assertEqual(self.score(before=180,loaded=180,after=180)["status"],"CHECK_TILT_HIGH")

    def test_cable_loaded_and_residual_shift(self):
        self.assertEqual(self.score(loaded=1)["status"],"ADJUST_MOUNT")
        self.assertEqual(self.score(after=1)["status"],"ADJUST_MOUNT")

    def test_bad_reference_operator_and_motion(self):
        rows,raw=fixture()
        self.assertEqual(m.evaluate(rows,raw,3,False,True,True)["status"],"CHECK_REFERENCE")
        self.assertEqual(m.evaluate(rows,raw,3,True,False,True)["status"],"RETEST")
        self.assertEqual(m.evaluate(rows,raw,3,True,True,None)["status"],"CHECK_VISUAL")
        self.assertEqual(m.evaluate(rows,raw,3,True,True,False)["status"],"ADJUST_MOUNT")
        self.assertEqual(self.score(noisy=True)["status"],"RETEST")

    def test_transport_failure_and_window_missing_do_not_pass(self):
        rows,raw=fixture()
        raw["status"]="failed"
        self.assertEqual(m.evaluate(rows,raw,3,True,True,True)["status"],"FAIL_TRANSPORT")
        rows,raw=fixture()
        rows=[r for r in rows if not 17<= (r[3]-1000000)/1e6<18]
        raw["nodes"]["N3"]["records"]=len(rows)
        self.assertEqual(m.evaluate(rows,raw,3,True,True,True)["status"],"RETEST")

class ElectricalTests(unittest.TestCase):
    def samples(self,dead_axis=None):
        rows,raw=fixture()
        for k,row in enumerate(rows):
            t=k*.01
            if 12<=t<25:
                i=min(2,int((t-12)//4))
                acc=[4096,4096,5792]
                if k%2:acc=[0,0,8192]
                gyro=[12,-18,3]
                if i!=dead_axis:gyro[i]+=1300
                rows[k]=(*row[:5],*acc,*gyro)
        return rows,raw

    def test_all_axes_and_transport_pass(self):
        rows,raw=self.samples()
        r=m.evaluate_electrical(rows,raw,3)
        self.assertEqual(r["status"],"PASS",r)
        self.assertEqual(r["motion_response"]["gyro_axes_responded"],[True]*3)

    def test_insufficient_motion_or_dead_axis_requires_retest(self):
        rows,raw=self.samples(dead_axis=2)
        self.assertEqual(m.evaluate_electrical(rows,raw,3)["status"],"RETEST_MOTION")
        rows,raw=fixture()
        self.assertEqual(m.evaluate_electrical(rows,raw,3)["status"],"RETEST_MOTION")

    def test_bad_static_or_transport_never_passes(self):
        rows,raw=fixture(noisy=True)
        self.assertEqual(m.evaluate_electrical(rows,raw,3)["status"],"RETEST_STATIC")
        raw["status"]="failed"
        self.assertEqual(m.evaluate_electrical(rows,raw,3)["status"],"FAIL_TRANSPORT")

if __name__=="__main__":unittest.main()
