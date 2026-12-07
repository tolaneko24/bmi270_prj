"""B4.7 orientation8 -> calibrated common-frame tangents -> eight points.

No COM, SPI, AHRS or physical calibration is implemented here. Fail-closed
schema/geometry validation cannot authenticate the truth of calibration claims.
"""
import math
from curve_geometry import reconstruct,lengths,qmul,qnormalize

SCHEMA='tung.orientation8.v1'
LAYOUT_SCHEMA='tung.curve8.layout.v1'
CONVENTION='Hamilton_wxyz_active_S_to_B'
MODES=('SYNTHETIC','MEASURED')


def integer(v):return type(v) is int and v>=0


def quaternion(q):
    if not isinstance(q,(list,tuple)) or len(q)!=4 or any(type(v) not in (int,float) or not math.isfinite(v) for v in q):
        raise ValueError('finite numeric wxyz quaternion required')
    return qnormalize(q)


def failed(frame,code,detail,**extra):
    return dict(mode=frame.get('mode'),frame_seq=frame.get('frame_seq'),status=code,
                detail=detail,points_m=[],tangents=[],**extra)


def process_frame(frame,layout):
    """All returned rejected frames have empty points; never reuse an old curve."""
    if not isinstance(frame,dict):return failed({},'INVALID_FRAME','Frame must be an object')
    if not isinstance(layout,dict):return failed(frame,'INVALID_LAYOUT','Layout must be an object')
    try:
        if frame.get('schema')!=SCHEMA or frame.get('mode') not in MODES:
            return failed(frame,'INVALID_FRAME','Schema/source mode')
        if layout.get('schema')!=LAYOUT_SCHEMA or layout.get('mode')!=frame['mode']:
            return failed(frame,'MIXED_SOURCE','Layout/frame source mismatch')
        if (frame.get('quaternion_convention')!=CONVENTION or frame.get('clock_domain')!='mcu_read_us'
                or not integer(frame.get('frame_seq')) or frame['frame_seq']>=2**32
                or not integer(frame.get('boot_id')) or frame['boot_id']>=2**32
                or not isinstance(frame.get('session_id'),str) or not frame['session_id']
                or not integer(frame.get('t_eval_us'))):
            return failed(frame,'INVALID_FRAME','Convention/session/clock/identity')
        if frame['session_id']!=layout.get('session_id') or frame['boot_id']!=layout.get('boot_id'):
            return failed(frame,'BOOT_OR_SESSION_CHANGE','New session needs its own heading context')
        order=layout.get('node_order',[])
        if len(order)!=8 or any(type(i) is not int for i in order) or sorted(order)!=list(range(8)):
            return failed(frame,'INVALID_LAYOUT','node_order must be a permutation of 0..7')
        if not isinstance(layout.get('world_frame_id'),str) or not layout['world_frame_id']:
            return failed(frame,'INVALID_LAYOUT','Named common world frame required')
        records=frame.get('nodes')
        if not isinstance(records,list) or len(records)>8:
            return failed(frame,'INVALID_FRAME','Need at most eight uniquely identified records')
        by_id={}
        for node in records:
            if not isinstance(node,dict):return failed(frame,'INVALID_FRAME','Node must be an object')
            identity=node.get('node_id')
            if type(identity) is not int or identity not in range(8) or identity in by_id:
                return failed(frame,'INVALID_NODE_IDS','Unknown/duplicate node ID')
            if node.get('mode')!=frame['mode']:
                return failed(frame,'MIXED_SOURCE','Mixed node modes')
            if node.get('status') not in ('OK','OFFLINE','STALE','INVALID'):
                return failed(frame,'INVALID_FRAME','Unknown node status')
            by_id[identity]=node
        missing=[i for i in order if i not in by_id or by_id[i]['status']!='OK']
        if missing:
            return failed(frame,'INSUFFICIENT_NODES','All eight valid orientations are required',unavailable_nodes=missing)
        # No simulated default length or identity heading may silently substitute
        # for missing measured geometry/calibration.
        ready_fields=('mount_ready','heading_ready')
        if (layout.get('distances_confirmed') is not True
                or layout.get('distances_source')!=('synthetic' if frame['mode']=='SYNTHETIC' else 'measured')
                or any(len(layout.get(k,[]))!=8 or any(v is not True for v in layout[k]) for k in ready_fields)):
            return failed(frame,'LAYOUT_NOT_READY','Distances, mounting and common-heading context must be declared ready')
        if any(len(layout.get(k,[]))!=8 for k in ('q_sc_by_node','q_wb_by_node','orientation_epochs')):
            return failed(frame,'INVALID_LAYOUT','Need eight mount/alignment/epoch entries')
        age_limit=layout.get('max_age_us');skew_limit=layout.get('max_read_skew_us')
        if not integer(age_limit) or not integer(skew_limit):
            return failed(frame,'INVALID_LAYOUT','Explicit integer time guards required')
        distances=lengths(layout['distances_m'])
        evaluated=frame['t_eval_us'];read_times=[];geometry_nodes=[]
        for position,identity in enumerate(order):
            node=by_id[identity];read=node.get('t_read_us')
            if not integer(read) or read>evaluated:
                return failed(frame,'INVALID_TIMESTAMP','Node read time must be in this MCU clock and not in the future')
            read_times.append(read)
            if not isinstance(node.get('orientation_epoch'),str) or not node['orientation_epoch']:
                return failed(frame,'INVALID_FRAME','Missing orientation epoch')
            if node['orientation_epoch']!=layout['orientation_epochs'][identity]:
                return failed(frame,'CALIBRATION_EPOCH_MISMATCH','Filter reset invalidates old common-heading alignment')
            # q_BS comes from each filter; q_WB aligns its reference B_i to common W.
            # q_SC maps tangent frame C_i into its sensor S_i. Order is essential.
            q_ws=qmul(quaternion(layout['q_wb_by_node'][identity]),quaternion(node['q_bs']))
            geometry_nodes.append(dict(node_id=position,valid=True,q_ws=q_ws,
                                       q_sc=quaternion(layout['q_sc_by_node'][identity])))
        ages=[evaluated-t for t in read_times];span=max(read_times)-min(read_times)
        if max(ages)>age_limit:
            return failed(frame,'STALE_TIMESTAMPS','Node orientation too old at evaluation',read_span_us=span)
        if span>skew_limit:
            return failed(frame,'READ_SKEW_EXCEEDED','Observed MCU read-time span exceeds engineering guard',read_span_us=span)
        result=reconstruct(geometry_nodes,distances,layout.get('max_adjacent_angle_deg',120.))
        result['origin']='anchored_N'+str(order[0])+'_not_measured'
        return dict(mode=frame['mode'],frame_seq=frame['frame_seq'],status='OK',detail='All declared guards passed',
                    node_order=order,anchor_node_id=order[0],read_span_us=span,max_age_us=max(ages),**result,
                    geometry_scope='First configured node anchored; material arc spacing, not chord; calibration flags are claims')
    except (ValueError,TypeError,KeyError,OverflowError) as error:
        return failed(frame,'INVALID_GEOMETRY_OR_LAYOUT',str(error))


def process_sequence(frames,layout):
    results=[];previous=None;blocked=False
    for frame in frames:
        if not isinstance(frame,dict):
            results.append(failed({},'INVALID_FRAME','Frame must be an object'));blocked=True;continue
        if blocked:
            results.append(failed(frame,'STREAM_BLOCKED','Restart a declared context after sequence/time/boot change'));continue
        if previous is not None:
            try:
                changed=(frame.get('boot_id')!=previous['boot_id'] or frame.get('session_id')!=previous['session_id'])
                gap=frame.get('frame_seq')!=((previous['frame_seq']+1)&0xffffffff)
                backward=not integer(frame.get('t_eval_us')) or frame['t_eval_us']<=previous['t_eval_us']
            except (KeyError,TypeError):changed=True;gap=True;backward=True
            if changed or gap or backward:
                code='BOOT_OR_SESSION_CHANGE' if changed else 'FRAME_SEQUENCE_GAP' if gap else 'NONINCREASING_TIME'
                results.append(failed(frame,code,'No bridging or automatic context reset'));blocked=True;continue
        result=process_frame(frame,layout);results.append(result)
        if result['status'] in ('INVALID_FRAME','BOOT_OR_SESSION_CHANGE'):
            blocked=True
        previous=frame
    return results
