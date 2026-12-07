"""B4.7 offline curve bridge. SYNTHETIC demos or a verified one-node insufficiency check.

Never connects to COM or uploads firmware. Real geometry needs measured layout
and eight independently aligned orientation estimates; it is not supplied here.
"""
import argparse
import copy
from collections import Counter
import csv
import json
import math
from pathlib import Path

from curve_geometry import make_frame,error_metrics,qaxis,qmul,qconjugate
from curve_pipeline import CONVENTION,SCHEMA,LAYOUT_SCHEMA,process_sequence

ROOT=Path(__file__).resolve().parent


def layout(mode='SYNTHETIC',session='synthetic-demo',boot=1):
    synthetic=mode=='SYNTHETIC'
    return dict(schema=LAYOUT_SCHEMA,mode=mode,session_id=session,boot_id=boot,
                node_order=list(range(8)),world_frame_id='W-relative',
                distances_m=[.05]*7 if synthetic else None,
                distances_confirmed=synthetic,distances_source='synthetic' if synthetic else 'not_measured',
                mount_ready=[synthetic]*8,heading_ready=[synthetic]*8,
                q_sc_by_node=[[1.,0,0,0] for _ in range(8)] if synthetic else [None]*8,
                q_wb_by_node=[[1.,0,0,0] for _ in range(8)] if synthetic else [None]*8,
                orientation_epochs=['synthetic-epoch']*8 if synthetic else [None]*8,
                max_age_us=20000,max_read_skew_us=5000,max_adjacent_angle_deg=120.)


def synthetic_frame(case,seq=0,amount=1.,config=None):
    config=layout() if config is None else config
    truth=make_frame(case,amount,config['distances_m'])
    evaluated=1000000+seq*50000
    nodes=[]
    for node in truth['nodes']:
        i=node['node_id']
        # q_WC = q_WB * q_BS * q_SC. Generate raw filter-frame orientations
        # using inverse known alignment/mount, rather than assuming all equal.
        q_bs=qmul(qmul(qconjugate(config['q_wb_by_node'][i]),node['q_ws']),
                  qconjugate(config['q_sc_by_node'][i]))
        nodes.append(dict(node_id=i,status='OK',mode='SYNTHETIC',q_bs=q_bs,
                          t_read_us=evaluated-i*100,orientation_epoch=config['orientation_epochs'][i]))
    return dict(schema=SCHEMA,mode='SYNTHETIC',frame_seq=seq,boot_id=config['boot_id'],
                session_id=config['session_id'],clock_domain='mcu_read_us',t_eval_us=evaluated,
                quaternion_convention=CONVENTION,nodes=nodes,
                truth_nodes_m=truth['truth_nodes_m'],truth_curve_m=truth['truth_curve_m'])


def evaluated_scene(name,frames,config,note=''):
    if not isinstance(frames,list) or not frames or any(not isinstance(f,dict) for f in frames):
        raise ValueError('Need a nonempty list of orientation frames')
    results=process_sequence(frames,config);views=[]
    for frame,result in zip(frames,results):
        view=dict(result)
        # Measured files never get a fabricated reference curve or RMSE.
        if frame['mode']=='SYNTHETIC':
            view['truth_curve_m']=frame.get('truth_curve_m',[])
            if result['status']=='OK' and 'truth_nodes_m' in frame:
                view['synthetic_metrics']=error_metrics(result['points_m'],frame['truth_nodes_m'])
        views.append(view)
    return dict(name=name,mode=config['mode'],note=note,layout=config,frames=frames,results=views)


def demo_scenes():
    scenes=[]
    for case in ('straight','C','S','helix'):
        cfg=layout()
        cfg['q_wb_by_node']=[qaxis((1,2,3),.07*i) for i in range(8)]
        cfg['q_sc_by_node'][3]=qaxis((0,1,0),math.pi/2)
        frames=[synthetic_frame(case,k,(1-math.cos(2*math.pi*k/40))/2,cfg) for k in range(41)]
        scenes.append(evaluated_scene(case,frames,cfg,'SYNTHETIC: q_WB và gá N3 xoay90° đã biết;7×5cm chỉ giả lập.'))
    cases=[('Thiếu N4','missing'),('Thiếu N1–N7','one'),('N3 quá cũ','stale'),
           ('Read-skew quá lớn','skew'),('Heading chưa xác nhận','heading'),
           ('Trộn nguồn dữ liệu','mixed'),('Gá N3 bù sai có chủ đích','wrong_mount')]
    for name,fault in cases:
        true=layout();true['q_sc_by_node'][3]=qaxis((0,1,0),math.pi/2)
        frame=synthetic_frame('helix',config=true);cfg=copy.deepcopy(true)
        if fault in ('missing','one'):
            for node in frame['nodes']:
                if (fault=='missing' and node['node_id']==4) or (fault=='one' and node['node_id']!=0):
                    node.update(status='OFFLINE',q_bs=None)
        if fault=='stale':frame['nodes'][3]['t_read_us']=frame['t_eval_us']-25000
        if fault=='skew':frame['nodes'][3]['t_read_us']=frame['t_eval_us']-10000
        if fault=='heading':cfg['heading_ready'][4]=False
        if fault=='mixed':frame['nodes'][7]['mode']='MEASURED'
        if fault=='wrong_mount':cfg['q_sc_by_node'][3]=[1,0,0,0]
        scenes.append(evaluated_scene(name,[frame],cfg,'SYNTHETIC fault: không phải sự cố đã đo trên phần cứng.'))
    cfg=layout();frames=[synthetic_frame('C',i,config=cfg) for i in range(3)]
    frames[1]['nodes'][4].update(status='OFFLINE',q_bs=None)
    scenes.append(evaluated_scene('Hợp lệ → thiếu N4 → hợp lệ',frames,cfg,'Mỗi frame tính mới; khi thiếu node không giữ đường cũ.'))
    return scenes


def write_bundle(scenes,out,mode,extra=None):
    out=Path(out)
    if out.exists():raise FileExistsError('Choose a new output folder; no overwrite')
    payload=dict(schema='tung.curve8.bridge.preview.v1',mode=mode,scenes=scenes,
                 notes=['No serial/SPI or on-device AHRS used by this program',
                        'Read-time guards are engineering examples, not ADC synchronization proof',
                        'Calibration readiness flags are declarations, not physical verification',
                        'First configured node origin is anchored, not measured position'])
    if extra:payload['audit']=extra
    template=(ROOT/'templates/curve8_pipeline.html').read_text(encoding='utf-8')
    encoded=json.dumps(payload,separators=(',',':'),ensure_ascii=False,allow_nan=False).replace('</','<\\/')
    html=template.replace('__CURVE8_DATA__',encoded)
    if '__CURVE8_DATA__' in html:raise ValueError('Template substitution failed')
    counts=Counter(result['status'] for scene in scenes for result in scene['results'])
    summary=dict(mode=mode,scene_count=len(scenes),frames=sum(counts.values()),status_counts=dict(counts),
                 hardware_eight_node_validated=False,simulation_dimensions_measured=False if mode=='SYNTHETIC' else None)
    out.mkdir(parents=True,exist_ok=False)
    (out/'curve8_pipeline.html').write_text(html,encoding='utf-8')
    (out/'orientation8_bundle.json').write_text(json.dumps(payload,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
    (out/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2,ensure_ascii=False));print('SAVED:',out/'curve8_pipeline.html')
    return summary


def check_one(source,prefix,out):
    from tools.review_live_attitude import review
    audit=review(Path(source),prefix)  # validates all six files before converting a representative frame
    meta=json.loads((Path(source)/(prefix+'.metadata.json')).read_text(encoding='utf-8'))
    with (Path(source)/(prefix+'.attitude.csv')).open(encoding='utf-8',newline='') as f:
        last=list(csv.DictReader(f))[-1]
    cfg=layout('MEASURED',meta['session_id'],meta['boot_id'])
    cfg['orientation_epochs'][0]=meta['session_id']+':N0'
    nodes=[dict(node_id=i,status='OFFLINE',mode='MEASURED',q_bs=None) for i in range(8)]
    nodes[0]=dict(node_id=0,status='OK',mode='MEASURED',q_bs=[float(last[k]) for k in ('qw','qx','qy','qz')],
                  t_read_us=int(last['t_read_us']),orientation_epoch=cfg['orientation_epochs'][0])
    frame=dict(schema=SCHEMA,mode='MEASURED',frame_seq=int(last['frame_seq']),boot_id=meta['boot_id'],
               session_id=meta['session_id'],clock_domain='mcu_read_us',t_eval_us=int(last['t_read_us']),
               quaternion_convention=CONVENTION,nodes=nodes)
    scene=evaluated_scene('Một N0 đã đo — chưa đủ8node',[frame],cfg,
                          'Chỉ chọn frame cuối sau khi kiểm toàn bộ sáu file; không gán kích thước/mount/heading giả.')
    result=scene['results'][0]
    if result['status']!='INSUFFICIENT_NODES' or result['points_m']:
        raise ValueError('One-node guard failed')
    return write_bundle([scene],out,'MEASURED',dict(input_review_status=audit['status'],validated_input_frames=audit['frames'],
                                                 selected_frame='last_validated_only',expected_missing_nodes=list(range(1,8))))


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    demo=sub.add_parser('demo');demo.add_argument('--out',type=Path,required=True)
    one=sub.add_parser('check-one');one.add_argument('--input-dir',type=Path,required=True)
    one.add_argument('--prefix',default='live_crc_01');one.add_argument('--out',type=Path,required=True)
    generic=sub.add_parser('process');generic.add_argument('--input',type=Path,required=True)
    generic.add_argument('--layout',type=Path,required=True);generic.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.out.exists():p.error('output folder exists; use a new name')
    if args.command=='demo':write_bundle(demo_scenes(),args.out,'SYNTHETIC')
    elif args.command=='check-one':check_one(args.input_dir,args.prefix,args.out)
    else:
        data=json.loads(args.input.read_text(encoding='utf-8'));cfg=json.loads(args.layout.read_text(encoding='utf-8'))
        if (not isinstance(data,dict) or data.get('schema')!='tung.orientation8.sequence.v1'
                or data.get('mode') not in ('SYNTHETIC','MEASURED') or data.get('mode')!=cfg.get('mode')):
            raise ValueError('Sequence/layout schema or source mismatch')
        frames=data['frames']
        if any(f.get('mode')!=data['mode'] for f in frames):raise ValueError('Mixed frame source modes')
        scene=evaluated_scene('Imported orientation sequence',frames,cfg)
        write_bundle([scene],args.out,data['mode'])


if __name__=='__main__':main()
