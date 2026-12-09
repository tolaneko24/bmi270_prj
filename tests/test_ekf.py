"""Independent derivatives/oracles, observable limits and guarded integration.

Host-only tests. CRC fixtures come from mocked firmware, never physical evidence.
"""
from dataclasses import replace
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from attitude_core import advance, from_euler, multiply, up_in_body
from attitude_ekf import (AttitudeEKF, EKFConfig, estimate_ekf, gravity_jacobian,
                          process_covariance, right_jacobian, transition)
from attitude8_ekf import SyntheticEKFBank
from compare_filters import bank_smoke, capture, compare, synthetic_case, write_result
from curve_pipeline import process_frame
from simulate_attitude8 import GYRO_SCALE, SESSION, raw_frame, scene_layout, simulated_true_biases
from protocol8 import Frame, Node, Status


def log_q(q):
    q=np.asarray(q);q=q if q[0]>=0 else -q
    v=q[1:];n=np.linalg.norm(v)
    return 2*v if n<1e-14 else 2*math.atan2(n,q[0])*v/n


def inverse(q):return np.asarray(q)*[1,-1,-1,-1]


class EKFMathTests(unittest.TestCase):
    def test_gravity_jacobian_right_error_by_finite_difference(self):
        q=from_euler(.4,-.6,.7);h,E,H=gravity_jacobian(q);eps=1e-6
        numeric=np.column_stack([(E.T@(up_in_body(advance(q,np.eye(3)[i],eps))-
                                      up_in_body(advance(q,-np.eye(3)[i],eps))))/(2*eps) for i in range(3)])
        np.testing.assert_allclose(H[:,:3],numeric,atol=1e-10)
        np.testing.assert_allclose(H[:,:3]@h,0,atol=1e-15)
        self.assertEqual(np.linalg.matrix_rank(H),2)

    def test_error_transition_including_bias_by_finite_difference(self):
        q=from_euler(.4,-.6,.7);omega=np.array([.8,-1.,.3]);dt=.037;eps=1e-6
        nominal=advance(q,omega,dt)
        def evolve(error):
            actual=advance(advance(q,error[:3],1),omega-error[3:],dt)
            return np.r_[log_q(multiply(inverse(nominal),actual)),error[3:]]
        numeric=np.column_stack([(evolve(np.eye(6)[i]*eps)-evolve(-np.eye(6)[i]*eps))/(2*eps) for i in range(6)])
        np.testing.assert_allclose(transition(omega,dt),numeric,atol=2e-10)

    def test_reset_jacobian_matches_exact_quaternion_injection(self):
        # New error = Log(Exp(-injected) Exp(injected + pre-reset error)).
        injected=np.array([.3,-.2,.1]);eps=1e-6
        left=inverse(advance([1,0,0,0],injected,1))
        def reset(e):return log_q(multiply(left,advance([1,0,0,0],injected+e,1)))
        numeric=np.column_stack([(reset(np.eye(3)[i]*eps)-reset(-np.eye(3)[i]*eps))/(2*eps) for i in range(3)])
        np.testing.assert_allclose(right_jacobian(injected),numeric,atol=1e-10)

    def test_process_noise_matches_integrated_zero_rate_solution(self):
        dt=.037;sg=.02;sb=.003
        expected=np.zeros((6,6))
        expected[:3,:3]=np.eye(3)*(sg**2*dt+sb**2*dt**3/3)
        expected[:3,3:]=expected[3:,:3]=-np.eye(3)*sb**2*dt**2/2
        expected[3:,3:]=np.eye(3)*sb**2*dt
        np.testing.assert_allclose(process_covariance([0,0,0],dt,sg,sb),expected,atol=1e-20,rtol=1e-14)

    def test_process_noise_rotating_case_agrees_with_dense_independent_integral(self):
        omega=np.array([2.,-1.,3.]);dt=.04;sg=.02;sb=.003
        qc=np.diag([sg**2]*3+[sb**2]*3)
        # Midpoint numerical integration; only reference in this test is dense.
        times=(np.arange(2000)+.5)*dt/2000
        expected=sum((transition(omega,s)@qc@transition(omega,s).T for s in times))*dt/2000
        np.testing.assert_allclose(process_covariance(omega,dt,sg,sb),expected,atol=1e-14,rtol=1e-6)

    def test_known_signed_static_tilt_is_maintained(self):
        for r,p in [(30,-20),(-25,35),(0,-40)]:
            rr,pp=np.radians([r,p]);up=[-np.sin(pp),np.sin(rr)*np.cos(pp),np.cos(rr)*np.cos(pp)]
            out=estimate_ekf(np.arange(31)*.01,np.tile(up,(31,1)),np.zeros((31,3)))
            np.testing.assert_allclose(out['euler'],np.tile([r,p,0.],(31,1)),atol=1e-10)

    def test_yaw_rate_and_bias_parallel_to_gravity_are_unobservable(self):
        tracker=AttitudeEKF();initial=None
        for i in range(501):
            state=tracker.update(i*.01,[0,0,1],[0,0,90])
            if i==0:initial=tracker.P.copy()
        self.assertAlmostEqual(log_q(state['q'])[2],math.pi/2,places=9) # 450 deg, wrapped to 90
        self.assertAlmostEqual(state['residual_bias_dps'][2],0,places=12)
        self.assertGreater(tracker.P[2,2],initial[2,2])
        self.assertGreaterEqual(tracker.P[5,5],initial[5,5])

    def test_static_residual_tilt_bias_is_learned_causally_not_yaw_bias(self):
        t,a,g,_,_=synthetic_case('static_residual_bias');out=estimate_ekf(t,a,g)
        np.testing.assert_allclose(out['residual_bias_dps'][-1,:2],[.2,-.1],atol=.001)
        self.assertLess(np.linalg.norm(out['euler'][-1,:2]),.002)
        self.assertLess(abs(out['residual_bias_dps'][-1,2]),.001)
        self.assertGreater(out['euler'][-1,2],1.9)
        prefix=estimate_ekf(t[:201],a[:201],g[:201])
        np.testing.assert_array_equal(prefix['q'],out['q'][:201])
        np.testing.assert_array_equal(prefix['residual_bias_dps'],out['residual_bias_dps'][:201])

    def test_covariance_stays_symmetric_psd_through_3d_motion(self):
        t,a,g,truth,_=synthetic_case('smooth_rotation_irregular_dt');tracker=AttitudeEKF()
        for time,acc,gyro in zip(t,a,g):
            state=tracker.update(time,acc,gyro)
            np.testing.assert_allclose(tracker.P,tracker.P.T,atol=1e-15)
            self.assertGreaterEqual(np.linalg.eigvalsh(tracker.P)[0],-1e-12)
            self.assertAlmostEqual(np.linalg.norm(state['q']),1,places=13)
        self.assertTrue(np.isfinite(tracker.P).all())

    def test_norm_opposite_direction_and_nis_have_distinct_rejection_paths(self):
        for acc,reason in [([0,0,1.5],'ACCEL_NORM_REJECTED'),
                           ([0,0,-1.],'ACCEL_DIRECTION_REJECTED'),
                           ([math.sin(.17),0,math.cos(.17)],'ACCEL_NIS_REJECTED')]:
            tracker=AttitudeEKF()
            for i in range(101):tracker.update(i*.01,[0,0,1],[0,0,0])
            state=tracker.update(1.01,acc,[0,0,0])
            self.assertEqual(state['accel_update_reason'],reason)
            self.assertFalse(state['accel_update_accepted'])
            np.testing.assert_allclose(state['q'],[1,0,0,0],atol=1e-14)

    def test_slow_false_gravity_exposes_failure_not_blanket_ekf_improvement(self):
        t,a,g,truth,_=synthetic_case('slow_false_gravity');s,_,_=compare(t,a,g,truth)
        self.assertGreater(s['metrics']['ekf']['tilt_rmse_deg'],3)
        self.assertGreater(s['metrics']['ekf']['tilt_rmse_deg'],s['metrics']['complementary']['tilt_rmse_deg'])
        self.assertGreater(s['ekf_update_reasons']['GRAVITY_UPDATED'],1900)

    def test_gravity_corrections_cannot_inject_about_up_even_with_cross_covariance(self):
        tracker=AttitudeEKF();tracker.update(0,[0,0,1],[0,0,0])
        q0=tracker.q.copy();b0=tracker.bias_rad_s.copy();h=up_in_body(q0)
        # Deliberately couple heading/bias to tilt: unconstrained Kalman gain
        # would inject about gravity despite the rank-two measurement.
        A=np.eye(6);A[2,0]=.5;A[5,0]=.2;tracker.P=A@A.T*.001
        accepted,_,_,_=tracker._correct_gravity(np.array([.01,0,math.sqrt(1-.01**2)]),1.)
        self.assertTrue(accepted)
        correction=log_q(multiply(inverse(q0),tracker.q))
        self.assertAlmostEqual(correction@h,0,places=14)
        self.assertAlmostEqual((tracker.bias_rad_s-b0)@h,0,places=14)
        self.assertGreaterEqual(np.linalg.eigvalsh(tracker.P)[0],-1e-12)

    def test_noisy_analytic_rotation_does_not_leak_large_heading_corrections(self):
        for name in ('static_noise','smooth_rotation_irregular_dt'):
            t,a,g,truth,_=synthetic_case(name);summary,_,_=compare(t,a,g,truth)
            # Synthetic regression only, not a promised physical accuracy bound.
            self.assertLess(summary['metrics']['ekf']['rotation_rmse_deg'],.15)

    def test_bad_input_or_time_latches_and_discards_orientation(self):
        for time,acc,gyro in [(0,[0,0,1],[0,0,0]),(.06,[0,0,1],[0,0,0]),
                              (.01,[0,0,0],[0,0,0]),(.01,[0,0,1],[np.nan,0,0]),
                              (.01,[1,2],[0,0,0])]:
            tracker=AttitudeEKF();tracker.update(0,[0,0,1],[0,0,0])
            with self.assertRaises(ValueError):tracker.update(time,acc,gyro)
            self.assertIsNone(tracker.q);self.assertIsNone(tracker.P)
            with self.assertRaisesRegex(ValueError,'EKF_BLOCKED'):tracker.update(.02,[0,0,1],[0,0,0])

    def test_config_and_batch_guards(self):
        for kwargs in ({'nis_limit':0},{'accel_direction_sigma':float('nan')},
                       {'max_innovation_deg':90},{'accel_norm_tolerance_g':.5}):
            with self.assertRaises(ValueError):EKFConfig(**kwargs)
        for times in ([0,0],[0,.1],[0,float('inf')]):
            with self.assertRaises(ValueError):estimate_ekf(times,[[0,0,1]]*2,[[0,0,0]]*2)
        with self.assertRaises(ValueError):estimate_ekf([0],[[0,0,1]],[[0,0,0]])


class EKFBankTests(unittest.TestCase):
    def bank(self,bias=None):
        return SyntheticEKFBank(session_id=SESSION,boot_id=1,
                 biases_dps=simulated_true_biases() if bias is None else bias,
                 epochs=scene_layout()['orientation_epochs'])

    def test_bank_matches_independent_batch_for_each_clock_and_state(self):
        bank=self.bank();frames=[];outputs=[]
        for k in range(31):
            raw=raw_frame(k)
            raw=replace(raw,nodes=tuple(replace(n,t_read_us=n.t_read_us+k*n.node_id*3) for n in raw.nodes))
            frames.append(raw);outputs.append(bank.update(raw,session_id=SESSION)[0])
        for i in range(8):
            axes=np.array([f.nodes[i].axes for f in frames]);times=np.array([f.nodes[i].t_read_us for f in frames])*1e-6
            expected=estimate_ekf(times-times[0],axes[:,:3]/8192,axes[:,3:]/GYRO_SCALE-simulated_true_biases()[i])
            np.testing.assert_allclose([o['nodes'][i]['q_bs'] for o in outputs],expected['q'],atol=1e-13)
            for j in range(i):self.assertFalse(np.shares_memory(bank.filters[i].core.P,bank.filters[j].core.P))

    def test_fixed_bias_removed_once_and_copied(self):
        bias=np.tile([1/GYRO_SCALE,2/GYRO_SCALE,3/GYRO_SCALE],(8,1));bank=self.bank(bias);bias[:]=999
        for k in range(11):
            raw=raw_frame(k)
            nodes=tuple(replace(n,axes=(0,0,8192,1,2,3)) for n in raw.nodes)
            out,_=bank.update(replace(raw,nodes=nodes),session_id=SESSION)
        for node in out['nodes']:np.testing.assert_allclose(node['q_bs'],[1,0,0,0],atol=1e-15)
        for tracker in bank.filters:np.testing.assert_allclose(tracker.core.bias_rad_s,0,atol=1e-15)

    def test_node_loss_latches_only_it_and_restart_invalidates_old_heading(self):
        bank=self.bank();ref=self.bank();cfg=scene_layout()
        for k in range(5):
            raw=raw_frame(k);altered=raw
            if k==2:
                nodes=list(raw.nodes);nodes[4]=replace(nodes[4],status=Status.OFFLINE,axes=(0,)*6,sensor_time=0)
                altered=replace(raw,nodes=tuple(nodes))
            out,_=bank.update(altered,session_id=SESSION);clean,_=ref.update(raw,session_id=SESSION)
            for i in range(8):
                if i!=4:self.assertEqual(out['nodes'][i],clean['nodes'][i])
            if k>=2:self.assertIsNone(out['nodes'][4]['q_bs'])
        self.assertEqual(process_frame(out,cfg)['points_m'],[])
        bank.restart_node(4,bias_dps=simulated_true_biases()[4],epoch='new-ekf-reference')
        out,_=bank.update(raw_frame(5),session_id=SESSION)
        self.assertEqual(process_frame(out,cfg)['status'],'CALIBRATION_EPOCH_MISMATCH')

    def test_global_discontinuities_block_bank_and_crc_pipeline_guard(self):
        for kind in ('source','boot','session','seq','time'):
            bank=self.bank();bank.update(raw_frame(0),session_id=SESSION);raw=raw_frame(1);session=SESSION
            if kind=='source':raw=replace(raw,synthetic=False)
            if kind=='boot':raw=replace(raw,boot_id=2)
            if kind=='session':session='new'
            if kind=='seq':raw=replace(raw,frame_seq=9)
            if kind=='time':raw=replace(raw,t_frame_us=1000000)
            with self.assertRaises(ValueError):bank.update(raw,session_id=session)
            self.assertTrue(all(n.q is None and n.core.P is None for n in bank.filters))
            with self.assertRaisesRegex(ValueError,'STREAM_BLOCKED'):bank.update(raw_frame(2),session_id=SESSION)
        report=bank_smoke()
        self.assertEqual(report['valid_curve_status_counts'],{'OK':121})
        self.assertEqual(report['dropout_status'],'INSUFFICIENT_NODES')
        self.assertEqual(report['dropout_points'],0)

    def test_reordered_node_records_are_mapped_by_id(self):
        a,b=self.bank(),self.bank()
        for k in range(5):
            raw=raw_frame(k)
            self.assertEqual(a.update(raw,session_id=SESSION)[0],
                             b.update(replace(raw,nodes=raw.nodes[::-1]),session_id=SESSION)[0])

    def test_local_sequence_time_and_rail_faults_latch_ekf_covariance(self):
        for kind in ('seq','gap','rail'):
            bank=self.bank();bank.update(raw_frame(0),session_id=SESSION)
            raw=raw_frame(1);nodes=list(raw.nodes);n=nodes[2]
            if kind=='seq':n=replace(n,read_seq=9)
            if kind=='gap':n=replace(n,t_read_us=n.t_read_us+60000)
            if kind=='rail':n=replace(n,axes=(32767,0,8192,0,0,0))
            nodes[2]=n
            bank.update(replace(raw,nodes=tuple(nodes)),session_id=SESSION)
            out,_=bank.update(raw_frame(2),session_id=SESSION)
            self.assertIsNone(out['nodes'][2]['q_bs']);self.assertIsNone(bank.filters[2].core.P)
            self.assertTrue(all(n['status']=='OK' for n in out['nodes'] if n['node_id']!=2))


@unittest.skipUnless(shutil.which('g++'),'optional host C++ compiler unavailable')
class EKFCRCAdapterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Reuse the original fixture builder, not its assertions or adapter math.
        from test_attitude_crc import CRCAdapterTests
        CRCAdapterTests.setUpClass();cls.fixture=CRCAdapterTests

    @classmethod
    def tearDownClass(cls):cls.fixture.tearDownClass()

    def copied(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);root=Path(tmp.name)
        for suffix in ('csv','serial.bin','events.jsonl','metadata.json'):
            shutil.copyfile(self.fixture.csv.with_suffix('.'+suffix),root/('fixture.'+suffix))
        return root,root/'fixture.csv'

    def test_complete_fixture_is_deterministic_with_no_double_bias(self):
        root,path=self.copied();a=capture(path,root/'a',plot=False);b=capture(path,root/'b',plot=False)
        self.assertEqual(a,b);self.assertEqual(a['records'],200);self.assertTrue(a['transport_pass'])
        self.assertFalse(a['angle_truth_available'])
        self.assertNotIn('rotation_rmse_deg',a['metrics']['ekf'])
        self.assertEqual((root/'a/filter_comparison.csv').read_bytes(),(root/'b/filter_comparison.csv').read_bytes())
        np.testing.assert_allclose(a['final_causal_residual_bias_dps'],0,atol=1e-8)

    def test_tamper_missing_and_partial_capture_leave_no_success_output(self):
        root,path=self.copied()
        binary=path.with_suffix('.serial.bin');data=binary.read_bytes();binary.write_bytes(data[:-1])
        with self.assertRaises(ValueError):capture(path,root/'bad',plot=False)
        self.assertFalse((root/'bad').exists());binary.write_bytes(data)
        meta_path=path.with_suffix('.metadata.json');meta=json.loads(meta_path.read_text());meta['status']='failed'
        meta_path.write_text(json.dumps(meta))
        with self.assertRaises(ValueError):capture(path,root/'partial',plot=False)
        self.assertFalse((root/'partial').exists())
        path.with_suffix('.events.jsonl').unlink()
        with self.assertRaises(FileNotFoundError):capture(path,root/'missing',plot=False)

    def test_optimized_python_is_rejected_by_capture_adapter(self):
        root,path=self.copied()
        result=subprocess.run([sys.executable,'-O',str(ROOT/'compare_filters.py'),'capture',str(path),
                               '--out',str(root/'bad'),'--no-plot'],capture_output=True,text=True)
        self.assertNotEqual(result.returncode,0);self.assertIn('without -O',result.stderr)
        self.assertFalse((root/'bad').exists())

    def test_failed_generation_is_atomic_and_existing_output_is_protected(self):
        root,_=self.copied()
        def fail(stage):
            (stage/'partial.txt').write_text('partial');raise ValueError('test failure')
        with self.assertRaises(ValueError):write_result(root/'out',fail)
        self.assertFalse((root/'out').exists())
        (root/'keep').mkdir();(root/'keep/sentinel').write_text('keep')
        with self.assertRaises(FileExistsError):write_result(root/'keep',fail)
        self.assertEqual((root/'keep/sentinel').read_text(),'keep')


if __name__=='__main__':unittest.main()
