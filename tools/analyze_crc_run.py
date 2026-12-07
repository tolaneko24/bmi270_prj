"""Independent RAW8/event/CSV evidence review; no project decoder import.
Usage: python analyze_crc_run.py --input-dir DIR --output-dir DIR [--prefix NAME] [--plot]
"""
import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics
import struct
import zlib


def describe(values):
    return dict(count=len(values), mean=statistics.fmean(values),
                std_sample=statistics.stdev(values) if len(values)>1 else 0,
                median=statistics.median(values), min=min(values), max=max(values))


def unstuff(block):
    if not block or 0 in block:
        raise ValueError('COBS')
    out=bytearray();offset=0
    while offset<len(block):
        code=block[offset]
        limit=offset+code
        if limit>len(block):raise ValueError('COBS')
        out.extend(block[offset+1:limit]);offset=limit
        if code<255 and offset<len(block):out.append(0)
    return bytes(out)


def decode(block):
    body=unstuff(block)
    if len(body)<28:raise ValueError('size')
    if zlib.crc32(body[:-4])!=int.from_bytes(body[-4:],'little'):raise ValueError('CRC')
    magic,version,kind,seq,boot,timestamp,count,flags,size=struct.unpack_from('<2sBBIIQBBH',body)
    if magic!=b'T8' or version!=1 or flags not in (0,1):raise ValueError('schema')
    if kind==2:
        if count!=0 or size<1 or size>2048 or len(body)!=28+size:raise ValueError('schema')
        payload=json.loads(body[24:-4].decode())
        if not isinstance(payload,dict) or not isinstance(payload.get('event'),str):raise ValueError('schema')
        return dict(kind='event',seq=seq,boot_id=boot,time_us=timestamp,synthetic=bool(flags),data=payload)
    if kind!=1 or count!=8 or size!=32 or len(body)!=284:raise ValueError('schema')
    nodes=[]
    for i in range(8):
        ident,status,api,reserved,rseq,t_read,sensor,*axes=struct.unpack_from('<BBbBIQI6h',body,24+i*32)
        if reserved or status not in range(5) or sensor>0xffffff or t_read<timestamp:raise ValueError('node schema')
        if status==0 and api!=0:raise ValueError('node schema')
        if status!=0 and (sensor!=0 or any(axes)):raise ValueError('node schema')
        nodes.append(dict(node_id=ident,status=status,api_result=api,read_seq=rseq,
                          t_read_us=t_read,sensor_time=sensor,axes=axes))
    if sorted(n['node_id'] for n in nodes)!=list(range(8)):raise ValueError('NodeID')
    return dict(kind='raw',frame_seq=seq,boot_id=boot,t_frame_us=timestamp,
                synthetic=bool(flags),nodes=sorted(nodes,key=lambda n:n['node_id']))


def analyze(source,out,plot=False,prefix='crc_i2c_02'):
    out.mkdir(parents=True,exist_ok=True)
    paths={suffix:source/(prefix+'.'+suffix) for suffix in ('serial.bin','csv','events.jsonl','metadata.json')}
    hashes={name:dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for name,p in paths.items()}
    metadata=json.loads(paths['metadata.json'].read_text(encoding='utf-8'))
    data=paths['serial.bin'].read_bytes()
    packets=[];rejected=[];start=0
    for offset,value in enumerate(data):
        if value!=0:continue
        if offset>start:
            try:p=decode(data[start:offset])
            except (ValueError,UnicodeError,struct.error) as error:
                rejected.append(dict(offset=start,end_offset=offset,reason=str(error)))
            else:p.update(offset=start,end_offset=offset);packets.append(p)
        start=offset+1
    trailing=len(data)-start
    raw=[p for p in packets if p['kind']=='raw']
    events=[p for p in packets if p['kind']=='event']
    assert raw and events and not trailing
    assert all(not p['synthetic'] and p['boot_id']==metadata['boot_id'] for p in packets)
    # Opening the port can miss pre-handshake READY. Check the observed sequence
    # from its first event, rather than requiring the first logged event to be 0.
    assert [p['seq'] for p in events]==list(range(events[0]['seq'],events[0]['seq']+len(events)))
    opened=[p for p in events if p['data']['event']=='session']
    assert len(opened)==1 and opened[0]['data']['session_id']==metadata['session_id']
    open_offset=opened[0]['offset']
    pre_open=[p for p in events if p['offset']<open_offset]
    # STOP/HELLO are sent before OPEN, so their idle/info replies may retain the
    # prior session label on a device that has not rebooted. No samples or
    # calibration events from that prior session may enter the new run.
    assert all(p['data']['event'] in ('ready','idle','info') for p in pre_open)
    assert all(p['data']['session_id']==metadata['session_id'] for p in events if p['offset']>=open_offset)
    by_name={p['data']['event']:p for p in events if p['data']['event'] not in ('progress',)}
    run_start,run_end=by_name['run_start'],by_name['run_end']
    in_run_rejected=[p for p in rejected if run_start['offset']<p['offset']<run_end['end_offset']]
    assert not in_run_rejected
    assert all(run_start['offset']<p['offset']<run_end['offset'] for p in raw)
    for field,name in [('configuration','session'),('bias_measurement','bias_updated'),
                       ('independent_verification','bias_verified'),('run_start','run_start'),('run_end','run_end')]:
        assert metadata[field]==by_name[name]['data'],field
    config=metadata['configuration']
    expected=dict(firmware='bmi270_crc_i2c_one_v2',bus='I2C',sensor_ready=True,config_ok=True,
                  sensorapi_commit='41129fcfe39c583ee5462d79195741945d51c1fe',
                  chip_id=36,internal_status=1,i2c_hz=100000,sda=8,scl=9,address=104,
                  odr_hz=100,accel_range_g=4,gyro_range_dps=500,accel_counts_per_g=8192,
                  gyro_counts_per_dps=65.536,transport_baud=460800,raw_before_app_bias=True,
                  active_nodes=[0],offline_nodes=list(range(1,8)))
    assert all(config[k]==v for k,v in expected.items())
    event_rows=[json.loads(line) for line in paths['events.jsonl'].read_text().splitlines() if line]
    assert len(event_rows)==len(events)
    for observed,p in zip(event_rows,events):
        exp={key:p[key] for key in ('seq','boot_id','time_us','synthetic','data')}
        assert observed['packet']==exp
    assert all(a['host_receive_monotonic_s']<=b['host_receive_monotonic_s'] for a,b in zip(event_rows,event_rows[1:]))
    with paths['csv'].open(newline='',encoding='utf-8') as csv_stream:
        rows=list(csv.DictReader(csv_stream))
    assert len(rows)==len(raw)*8
    bias=metadata['bias_dps']
    assert bias==metadata['bias_measurement']['bias_dps']==metadata['independent_verification']['bias_dps']
    assert metadata['bias_measurement']['pass'] is True and metadata['independent_verification']['pass'] is True
    assert len(bias)==3 and all(math.isfinite(v) for v in bias)
    for name in ('bias_measurement','independent_verification'):
        summary=metadata[name]
        assert summary['duration_s']==60 and summary['count']>=4800 and summary['stillness_gate'] is True
        assert len(summary['gyro_std_dps'])==3 and all(0<=v<.1 for v in summary['gyro_std_dps'])
        assert .97<summary['acc_norm_mean_g']<1.03 and 0<=summary['acc_norm_std_g']<.01
    residual=metadata['independent_verification']['residual_dps']
    assert len(residual)==3 and all(abs(v)<.05 for v in residual)
    assert metadata['run_start']['bias_dps']==bias and metadata['run_start']['requested_seconds']==metadata['requested_seconds']
    statuses=Counter();max_unit_diff=0.0;pc_times=[]
    raw_axes=[];read_t=[];frame_t=[];sensor_t=[]
    for i,p in enumerate(raw):
        assert p['frame_seq']==i
        n0=p['nodes'][0]
        assert n0['status']==0 and n0['read_seq']==i+1
        raw_axes.append(n0['axes']);read_t.append(n0['t_read_us']);frame_t.append(p['t_frame_us']);sensor_t.append(n0['sensor_time'])
        pc_group=[]
        for j,node in enumerate(p['nodes']):
            r=rows[i*8+j]
            assert int(r['boot_id'])==p['boot_id'] and int(r['frame_seq'])==p['frame_seq']
            assert int(r['t_frame_us'])==p['t_frame_us']
            for field in ('node_id','api_result','read_seq','t_read_us'):assert int(r[field])==node[field]
            status=('OK','NOT_READY','IO_ERROR','OFFLINE','STALE')[node['status']]
            assert r['status']==status
            statuses[f'N{j}:{status}']+=1
            keys=['ax_raw','ay_raw','az_raw','gx_raw','gy_raw','gz_raw']
            unit_keys=['ax_g','ay_g','az_g','gx_dps_corrected','gy_dps_corrected','gz_dps_corrected']
            if j==0:
                assert [int(r[k]) for k in keys]==node['axes']
                assert int(r['sensor_time_raw'])==node['sensor_time']
                units=[v/8192 for v in node['axes'][:3]]+[node['axes'][3+k]/65.536-bias[k] for k in range(3)]
                for key,value in zip(unit_keys,units):
                    diff=abs(float(r[key])-value);max_unit_diff=max(max_unit_diff,diff);assert diff<1e-12
            else:
                assert node['status']==3 and node['read_seq']==0
                assert all(r[k]=='' for k in keys+unit_keys+['sensor_time_raw'])
            pc_group.append(float(r['host_receive_monotonic_s']))
        assert len(set(pc_group))==1
        pc_times.append(pc_group[0])
    assert all(a<=b for a,b in zip(pc_times,pc_times[1:]))
    assert all(a<b for a,b in zip(read_t,read_t[1:]))
    assert all(a<b for a,b in zip(frame_t,frame_t[1:]))
    sensor_wraps=sum(b<a for a,b in zip(sensor_t,sensor_t[1:]))
    accel=[[a[j]/8192 for a in raw_axes] for j in range(3)]
    gyro=[[a[j+3]/65.536-bias[j] for a in raw_axes] for j in range(3)]
    norms=[math.sqrt(sum(accel[j][i]**2 for j in range(3))) for i in range(len(raw))]
    dt=[b-a for a,b in zip(read_t,read_t[1:])]
    ticks=[(b-a)&0xffffff for a,b in zip(sensor_t,sensor_t[1:])]
    assert all(v>0 for v in ticks)
    span=(read_t[-1]-read_t[0])/1e6
    hz=(len(raw)-1)/span
    saturation=sum(v in (-32768,32767) for values in raw_axes for v in values)
    q=metadata['qc'];end=run_end['data']
    assert end['reason']=='duration' and end['frames_sent']==end['valid_n0_sent']==len(raw)
    assert end['read_errors']==end['tx_failures']==0
    assert q['frames']==q['valid_n0']==len(raw) and q['n0_invalid']==0
    assert q['status_counts']==dict(statuses)
    assert abs(q['mcu_read_hz']-hz)<1e-12 and abs(q['observed_n0_span_s']-span)<1e-12
    assert saturation==q['saturated_raw_values']==0
    assert abs(q['accel_norm_mean_g']-statistics.fmean(norms))<1e-12
    assert metadata['status']=='complete' and q['pass_transport_pilot'] is True
    assert all(v is True for v in q['gates'].values())
    run_packets=[p for p in packets if run_start['offset']<p['offset']<=run_end['offset']]
    recomputed_run_decoder=dict(accepted=len(run_packets),data_frames=len(raw),events=1,
                                rejected=0,crc_errors=0,oversized=0,truncated_eof=0)
    assert recomputed_run_decoder==q['decoder_during_run']
    total=metadata['decoder_total_including_handshake']
    assert total['accepted']==len(packets) and total['data_frames']==len(raw) and total['events']==len(events)
    assert total['rejected']==len(rejected) and total['crc_errors']==sum(p['reason']=='CRC' for p in rejected)
    before_ready=sum(p['end_offset']<packets[0]['offset'] for p in rejected)
    assert before_ready==len(rejected)
    gates=dict(end_reason_duration=end['reason']=='duration',frame_count_matches=end['frames_sent']==len(raw),
               valid_count_matches=end['valid_n0_sent']==len(raw),firmware_read_errors_zero=end['read_errors']==0,
               firmware_tx_errors_zero=end['tx_failures']==0,parser_errors_zero=not in_run_rejected,
               n0_all_records_valid=all(p['nodes'][0]['status']==0 for p in raw),no_raw_rail_values=saturation==0,
               sufficient_record_span=span>=.9*metadata['requested_seconds'],
               provisional_read_rate_80_to_120_hz=80<=hz<=120,
               sufficient_valid_count=len(raw)>=.8*100*metadata['requested_seconds'])
    assert gates==q['gates']
    result=dict(status='PASS_INDEPENDENT_ONE_NODE_TRANSPORT_REVIEW',files=hashes,
                firmware=config['firmware'],session_id=metadata['session_id'],boot_id=metadata['boot_id'],
                raw_frames=len(raw),csv_rows=len(rows),offline_rows=len(rows)-len(raw),event_packets=len(events),
                crc_accepted_packets=len(packets),rejected_blocks_total=len(rejected),
                rejected_before_first_ready=before_ready,rejected_during_recording=len(in_run_rejected),
                rejected_reasons=dict(Counter(p['reason'] for p in rejected)),
                trailing_bytes=trailing,source_synthetic_packets=sum(p['synthetic'] for p in packets),
                run_duration_s=(end['end_us']-end['start_us'])/1e6,observed_n0_span_s=span,mcu_read_hz=hz,
                read_interval_us=describe(dt),sensor_counter_delta_ticks=describe(ticks),
                sensor_counter_wraps=sensor_wraps,pre_open_event_count=len(pre_open),
                session_validation='Prior label allowed only in ready/idle/info before OPEN; all post-OPEN events match current session',
                sensor_counter_delta_us=describe([v*39.0625 for v in ticks]),
                intervals_over_15ms=sum(v>15000 for v in dt),
                accel_axes_g=[describe(v) for v in accel],accel_norm_g=describe(norms),
                gyro_corrected_dps=[describe(v) for v in gyro],raw_saturated_values=saturation,
                max_csv_unit_difference=max_unit_diff,read_begin_minus_frame_begin_us=describe([a-b for a,b in zip(read_t,frame_t)]),
                event_mcu_times_increasing=all(a['time_us']<b['time_us'] for a,b in zip(events,events[1:])),
                verify_residual_dps=metadata['independent_verification']['residual_dps'],
                configuration=config,bias_measurement=metadata['bias_measurement'],independent_verification=metadata['independent_verification'],
                recomputed_run_gates=gates,
                evidence_checks=['Independent COBS/struct/zlib decode; all accepted raw/event CRCs checked',
                 'Every measurement/status/counter/time field in CSV matches binary',
                 f'All {len(events)} event payloads and headers match JSONL; metadata matches corresponding events',
                 'All unit conversions independently recomputed using range and session bias',
                 'Firmware run_end counts, status table, read spans/rate/norm and all pilot gates recomputed'],
                limits=['This review checks one successful 60-second recording; earlier reset/unplug or user-directed reconnect require separate evidence',
                 'MCU read times and raw sensor counter are not certified ADC timestamps; sequences do not establish internal sample completeness',
                 'PC receipt times are not encoded in binary; only their file-internal monotonic/group consistency was checked',
                 'Bias/verify raw samples are not included; only CRC-protected summaries and independent verification metadata can be checked',
                 'No angle truth, AHRS/EKF, 8-node SPI timing/synchronization or curve accuracy validated'])
    (out/(prefix+'_independent_review.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2))
    if plot:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        times=[(v-read_t[0])/1e6 for v in read_t]
        fig,axes=plt.subplots(4,1,figsize=(11,10),sharex=True,constrained_layout=True)
        for j,name in enumerate(('ax','ay','az')):axes[0].plot(times,accel[j],label=name,lw=.65)
        axes[0].set_ylabel('Accel (g)');axes[0].legend(ncol=3,loc='upper right')
        axes[1].plot(times,norms,color='#087e8b',lw=.6);axes[1].axhline(1,color='#777',ls='--');axes[1].set_ylabel('Norm (g)')
        for j,name in enumerate(('gx','gy','gz')):axes[2].plot(times,gyro[j],label=name,lw=.6,alpha=.8)
        axes[2].axhline(0,color='#777',ls='--');axes[2].set_ylabel('Bias-corrected\ngyro (deg/s)');axes[2].legend(ncol=3,loc='upper right')
        axes[3].plot(times[1:],[v/1000 for v in dt],color='#975e1f',lw=.6);axes[3].set_ylabel('Read interval (ms)');axes[3].set_xlabel('MCU read time relative to first N0 record (s)')
        for ax in axes:ax.grid(alpha=.2)
        fig.suptitle(f'{prefix} | Physical-run data supplied by user | V2 / one I2C node\n{len(raw)} frames, {hz:.3f} reads/s; recording CRC errors = 0',fontsize=13)
        fig.savefig(out/(prefix+'_review.png'),dpi=150);plt.close(fig)
    console={k:result[k] for k in ('status','raw_frames','csv_rows','offline_rows','event_packets','rejected_before_first_ready',
                                  'rejected_during_recording','run_duration_s','observed_n0_span_s','mcu_read_hz',
                                  'read_interval_us','accel_norm_g','gyro_corrected_dps','max_csv_unit_difference')}
    print(json.dumps(console,ensure_ascii=False,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input-dir',type=Path,required=True);p.add_argument('--output-dir',type=Path,required=True)
    p.add_argument('--plot',action='store_true');p.add_argument('--prefix',default='crc_i2c_02');args=p.parse_args()
    analyze(args.input_dir,args.output_dir,args.plot,args.prefix)

