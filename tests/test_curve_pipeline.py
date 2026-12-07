"""Geometry bridge checks, all synthetic; no eight-node hardware claimed."""
import copy
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from curve8 import layout,synthetic_frame,demo_scenes
from curve_pipeline import process_frame,process_sequence
from curve_geometry import reconstruct,make_frame,qaxis


class PipelineTests(unittest.TestCase):
    def assert_points(self,a,b):
        self.assertEqual(len(a),len(b))
        self.assertLess(max(math.dist(x,y) for x,y in zip(a,b)),1e-11)

    def test_four_cases_match_previously_checked_geometry(self):
        for case in ('straight','C','S','helix'):
            cfg=layout();f=synthetic_frame(case,config=cfg);got=process_frame(f,cfg)
            old=make_frame(case);expected=reconstruct(old['nodes'],old['distances_m'])
            self.assertEqual(got['status'],'OK');self.assert_points(got['points_m'],expected['points_m'])

    def test_noncommuting_alignment_and_mount_are_applied_in_right_order(self):
        cfg=layout();cfg['q_wb_by_node']=[qaxis((1,2,3),.1*i) for i in range(8)]
        cfg['q_sc_by_node'][3]=qaxis((2,1,1),.9)
        f=synthetic_frame('helix',config=cfg);correct=process_frame(f,cfg)
        old=make_frame('helix');expected=reconstruct(old['nodes'],old['distances_m'])
        self.assert_points(correct['points_m'],expected['points_m'])
        wrong=copy.deepcopy(cfg);wrong['q_sc_by_node'][3]=[1,0,0,0]
        bad=process_frame(f,wrong);self.assertEqual(bad['status'],'OK')
        self.assertGreater(math.dist(bad['points_m'][-1],correct['points_m'][-1]),.001)

    def test_input_record_order_is_not_identity(self):
        cfg=layout();f=synthetic_frame('S');before=process_frame(f,cfg)
        f['nodes'].reverse();after=process_frame(f,cfg)
        self.assert_points(before['points_m'],after['points_m'])

    def test_missing_inactive_and_duplicate_nodes_do_not_produce_curve(self):
        cfg=layout()
        for kind in ('missing','offline','duplicate','bool_id'):
            f=synthetic_frame('C')
            if kind=='missing':f['nodes'].pop()
            if kind=='offline':f['nodes'][4]['status']='OFFLINE'
            if kind=='duplicate':f['nodes'][4]['node_id']=3
            if kind=='bool_id':f['nodes'][4]['node_id']=True
            result=process_frame(f,cfg);self.assertNotEqual(result['status'],'OK');self.assertEqual(result['points_m'],[])

    def test_no_measured_length_or_heading_defaults(self):
        f=synthetic_frame('C');f['mode']='MEASURED'
        for n in f['nodes']:n['mode']='MEASURED'
        cfg=layout('MEASURED',f['session_id'],f['boot_id'])
        self.assertIsNone(cfg['distances_m'])
        r=process_frame(f,cfg);self.assertEqual(r['status'],'LAYOUT_NOT_READY');self.assertFalse(r['points_m'])
        for field in ('distances_confirmed','heading_ready','mount_ready'):
            cfg=layout()
            if field=='distances_confirmed':cfg[field]=False
            else:cfg[field][3]=False
            f=synthetic_frame('C')
            self.assertEqual(process_frame(f,cfg)['status'],'LAYOUT_NOT_READY')

    def test_future_stale_and_skew_guards_are_separate(self):
        cfg=layout()
        for delta,expected in [(1,'INVALID_TIMESTAMP'),(-25000,'STALE_TIMESTAMPS'),(-10000,'READ_SKEW_EXCEEDED')]:
            f=synthetic_frame('C');f['nodes'][3]['t_read_us']=f['t_eval_us']+delta
            r=process_frame(f,cfg);self.assertEqual(r['status'],expected);self.assertFalse(r['points_m'])

    def test_source_and_epoch_guards(self):
        cfg=layout();f=synthetic_frame('C');f['nodes'][7]['mode']='MEASURED'
        self.assertEqual(process_frame(f,cfg)['status'],'MIXED_SOURCE')
        f=synthetic_frame('C');f['nodes'][3]['orientation_epoch']='new-filter-reference'
        self.assertEqual(process_frame(f,cfg)['status'],'CALIBRATION_EPOCH_MISMATCH')

    def test_invalid_norm_and_opposed_tangent_rejected(self):
        cfg=layout()
        for value in ([0,0,0,0],[1,float('nan'),0,0],qaxis((0,0,1),math.pi)):
            f=synthetic_frame('straight');f['nodes'][4]['q_bs']=value
            r=process_frame(f,cfg);self.assertNotEqual(r['status'],'OK');self.assertFalse(r['points_m'])

    def test_no_stale_curve_and_valid_frame_can_follow_missing_node(self):
        cfg=layout();frames=[synthetic_frame('C',i) for i in range(3)];frames[1]['nodes'][4]['status']='OFFLINE'
        r=process_sequence(frames,cfg)
        self.assertEqual([x['status'] for x in r],['OK','INSUFFICIENT_NODES','OK'])
        self.assertEqual(r[1]['points_m'],[]);self.assert_points(r[0]['points_m'],r[2]['points_m'])

    def test_no_bridging_frame_gap_boot_or_clock_change(self):
        cfg=layout()
        for kind in ('gap','boot','time'):
            frames=[synthetic_frame('C',i) for i in range(3)]
            if kind=='gap':frames[1]['frame_seq']=3
            if kind=='boot':frames[1]['boot_id']=2
            if kind=='time':frames[1]['t_eval_us']=frames[0]['t_eval_us']
            r=process_sequence(frames,cfg)
            self.assertEqual(r[0]['status'],'OK');self.assertNotEqual(r[1]['status'],'OK')
            self.assertEqual(r[2]['status'],'STREAM_BLOCKED');self.assertFalse(r[2]['points_m'])

    def test_one_node_guard_and_no_fabricated_output(self):
        cfg=layout('MEASURED','test',1);f=synthetic_frame('straight')
        f.update(mode='MEASURED',session_id='test')
        for n in f['nodes']:
            n['mode']='MEASURED'
            if n['node_id']!=0:n.update(status='OFFLINE',q_bs=None)
        r=process_frame(f,cfg)
        self.assertEqual(r['status'],'INSUFFICIENT_NODES');self.assertEqual(r['unavailable_nodes'],list(range(1,8)))
        self.assertFalse(r['points_m'])

    def test_demo_labels_and_intentional_fault_outcomes(self):
        scenes=demo_scenes();self.assertEqual(len(scenes),12)
        self.assertTrue(all(s['mode']=='SYNTHETIC' for s in scenes))
        for s in scenes:
            for r in s['results']:
                if r['status']!='OK':self.assertEqual(r['points_m'],[])
        wrong=next(s for s in scenes if 'bù sai' in s['name'])['results'][0]
        self.assertGreater(wrong['synthetic_metrics']['node_max_error_mm'],1)


if __name__=='__main__':unittest.main()
