"""Independent review of the reset/changed-boot recording fixture.

This checks the saved prefix, a new-boot ready event and boot isolation. It does
not validate USB-unplug handling or reconnect. No live logger decoder imports.
"""
import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path

from analyze_crc_run import decode, describe
from analyze_cancel_run import require


def analyze(source, prefix='recovery_reset_01'):
    paths = {s: source / (prefix + '.' + s)
             for s in ('csv', 'serial.bin', 'events.jsonl', 'metadata.json')}
    hashes = {s: dict(bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
              for s, p in paths.items()}
    meta = json.loads(paths['metadata.json'].read_text(encoding='utf-8'))
    require(meta['status'] == 'failed' and meta['phase'] == 'recording'
            and meta['error'] == 'device reset/source change during recording', 'reset failure status')
    require('run_end' not in meta and 'qc' not in meta, 'false completed recording')
    wire = paths['serial.bin'].read_bytes()
    packets, rejected, offset = [], [], 0
    blocks = wire.split(b'\0')
    for block in blocks[:-1]:
        if block:
            try:
                packet = decode(block)
            except (ValueError, UnicodeError) as error:
                rejected.append(dict(offset=offset, end=offset+len(block), reason=str(error)))
            else:
                packet.update(offset=offset, end=offset+len(block))
                packets.append(packet)
        offset += len(block)+1
    require(not blocks[-1], 'unexpected EOF fragment in this fixture')
    require(all(not p['synthetic'] for p in packets), 'synthetic packet')
    old = [p for p in packets if p['boot_id'] == meta['boot_id']]
    changed = [p for p in packets if p['boot_id'] != meta['boot_id']]
    require(len(changed) == 1, 'expected one changed-boot boundary packet')
    ready = changed[0]
    require(ready['kind'] == 'event' and ready['seq'] == 0
            and ready['data']['event'] == 'ready' and ready['data']['session_id'] == '', 'new-boot READY')
    require(old and all(p['end'] < ready['offset'] for p in old), 'old/new boot order')
    raw = [p for p in old if p['kind'] == 'raw']
    old_events = [p for p in old if p['kind'] == 'event']
    events = [p for p in packets if p['kind'] == 'event']
    require(raw and old_events, 'missing original recording')
    require([e['seq'] for e in old_events] == list(range(old_events[0]['seq'], old_events[0]['seq']+len(old_events))),
            'old event sequence discontinuity')
    names = Counter(e['data']['event'] for e in old_events)
    require(names['run_start'] == 1 and names['run_end'] == 0 and names['error'] == 0, 'old session events')
    by_name = {e['data']['event']: e for e in old_events}
    opened = by_name['session']
    # STOP/HELLO before OPEN may refer to the preceding session. Those events are
    # preserved as handshake evidence, never attributed to this session's data.
    require(all(e['data']['session_id'] == meta['session_id'] for e in old_events
                if e['offset'] >= opened['offset']), 'post-OPEN session changed')
    for field, name in [('configuration', 'session'), ('bias_measurement', 'bias_updated'),
                        ('independent_verification', 'bias_verified'), ('run_start', 'run_start')]:
        require(meta[field] == by_name[name]['data'], 'metadata mismatch: '+field)
    expected = dict(firmware='bmi270_crc_i2c_one_v2', sensor_ready=True, config_ok=True,
                    bus='I2C', sda=8, scl=9, address=104, i2c_hz=100000, odr_hz=100,
                    chip_id=36, internal_status=1, accel_range_g=4, gyro_range_dps=500,
                    accel_counts_per_g=8192, gyro_counts_per_dps=65.536, transport_baud=460800,
                    sensorapi_commit='41129fcfe39c583ee5462d79195741945d51c1fe',
                    active_nodes=[0], offline_nodes=list(range(1,8)), raw_before_app_bias=True,
                    timestamp_kind='mcu_read_begin_us_not_adc')
    for config in (meta['configuration'], ready['data']):
        require(all(type(config.get(k)) is type(v) and config[k] == v for k,v in expected.items()),
                'configuration/READY mismatch')
    bias = meta['bias_dps']
    require(len(bias) == 3 and all(math.isfinite(v) for v in bias), 'invalid bias')
    for name in ('bias_measurement', 'independent_verification'):
        s = meta[name]
        require(s['pass'] is True and s['stillness_gate'] is True and s['bias_dps'] == bias
                and s['duration_s'] == 60 and s['count'] >= 4800, 'calibration summary')
        require(len(s['gyro_std_dps']) == 3 and all(0 <= v < .1 for v in s['gyro_std_dps'])
                and .97 < s['acc_norm_mean_g'] < 1.03 and 0 <= s['acc_norm_std_g'] < .01,
                'stillness summary')
    residual = meta['independent_verification']['residual_dps']
    require(len(residual) == 3 and all(abs(v) < .05 for v in residual), 'verification residual')
    require(meta['run_start']['requested_seconds'] == meta['requested_seconds']
            and meta['run_start']['bias_dps'] == bias, 'run_start settings')
    with paths['events.jsonl'].open(encoding='utf-8') as f:
        event_rows = [json.loads(line) for line in f if line.strip()]
    require(len(events) == len(event_rows), 'JSONL event count')
    for row, p in zip(event_rows, events):
        require(row['packet'] == {k:p[k] for k in ('seq','boot_id','time_us','synthetic','data')}, 'JSONL event mismatch')
    require(all(a['host_receive_monotonic_s'] <= b['host_receive_monotonic_s']
                for a,b in zip(event_rows,event_rows[1:])), 'JSONL host time reversed')
    with paths['csv'].open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    require(len(rows) == len(raw)*8, 'CSV row count')
    status_counts, read_times, frame_times, sensor_times, pc_times = Counter(), [], [], [], []
    max_diff, saturated = 0.0, 0
    for i, frame in enumerate(raw):
        require(frame['frame_seq'] == i and frame['offset'] > by_name['run_start']['offset'], 'raw sequence/boundary')
        frame_times.append(frame['t_frame_us'])
        group = []
        for j, node in enumerate(frame['nodes']):
            row = rows[i*8+j]
            for k in ('boot_id','frame_seq','t_frame_us'):
                require(int(row[k]) == frame[k], 'CSV frame field: '+k)
            for k in ('node_id','api_result','read_seq','t_read_us'):
                require(int(row[k]) == node[k], 'CSV node field: '+k)
            status = ('OK','NOT_READY','IO_ERROR','OFFLINE','STALE')[node['status']]
            require(row['status'] == status, 'CSV status')
            status_counts[f'N{j}:{status}'] += 1
            raw_keys = ('ax_raw','ay_raw','az_raw','gx_raw','gy_raw','gz_raw')
            unit_keys = ('ax_g','ay_g','az_g','gx_dps_corrected','gy_dps_corrected','gz_dps_corrected')
            if j == 0:
                require(node['status'] == 0 and node['read_seq'] == i+1, 'N0 read sequence/status')
                require([int(row[k]) for k in raw_keys] == node['axes']
                        and int(row['sensor_time_raw']) == node['sensor_time'], 'CSV raw/counter')
                units = [v/8192 for v in node['axes'][:3]]+[node['axes'][k+3]/65.536-bias[k] for k in range(3)]
                for key, value in zip(unit_keys, units):
                    diff = abs(float(row[key])-value)
                    require(math.isfinite(diff) and diff < 1e-12, 'CSV conversion')
                    max_diff = max(max_diff,diff)
                read_times.append(node['t_read_us']);sensor_times.append(node['sensor_time'])
                saturated += sum(v in (-32768,32767) for v in node['axes'])
            else:
                require(node['status'] == 3 and node['read_seq'] == 0, 'OFFLINE node')
                require(all(row[k] == '' for k in raw_keys+unit_keys+('sensor_time_raw',)), 'OFFLINE CSV')
            group.append(float(row['host_receive_monotonic_s']))
        require(len(set(group)) == 1, 'CSV frame host time mismatch')
        pc_times.append(group[0])
    require(all(a < b for a,b in zip(read_times,read_times[1:])), 'read time reversed')
    require(all(a < b for a,b in zip(frame_times,frame_times[1:])), 'frame time reversed')
    require(all(a <= b for a,b in zip(pc_times,pc_times[1:])), 'CSV host time reversed')
    require(ready['time_us'] < frame_times[-1], 'new-boot clock not restarted in this fixture')
    require(meta['partial_capture'] == dict(frames=len(raw), valid_n0=len(raw), n0_invalid=0,
                                          status_counts=dict(status_counts)), 'partial_capture mismatch')
    require(all(r['offset'] > raw[-1]['end'] and r['end'] < ready['offset'] and r['reason'] == 'COBS'
                for r in rejected), 'reject outside reboot boundary or unexpected reject reason')
    require(meta['decoder_total_including_handshake'] == dict(accepted=len(packets),data_frames=len(raw),
            events=len(events),rejected=len(rejected),crc_errors=0,oversized=0,truncated_eof=0), 'decoder totals mismatch')
    span = (read_times[-1]-read_times[0])/1e6
    return dict(status='PASS_RESET_DETECTION_PREFIX_ISOLATION_REVIEW', files=hashes,
                firmware=expected['firmware'], old_boot_id=meta['boot_id'], new_boot_id=ready['boot_id'],
                session_id=meta['session_id'], raw_frames=len(raw), csv_rows=len(rows),
                offline_rows=len(rows)-len(raw), events=len(events), old_boot_events=len(old_events),
                complete_crc_valid_packets=len(packets), complete_crc_errors=0,
                rejected_blocks=len(rejected), rejected_all_at_reboot_boundary=True,
                rejected_reasons=dict(Counter(r['reason'] for r in rejected)),
                trailing_unterminated_bytes=0, observed_n0_span_s=span, mcu_read_hz=(len(raw)-1)/span,
                read_interval_us=describe([b-a for a,b in zip(read_times,read_times[1:])]),
                raw_saturated_values=saturated, max_csv_unit_difference=max_diff,
                new_boot_raw_records_in_csv=0, old_frame_seq_first=0, old_frame_seq_last=len(raw)-1,
                verify_residual_dps=residual, metadata_status=meta['status'], metadata_error=meta['error'],
                checks=['Independent COBS/struct/zlib decode of completed packets',
                        'All CSV raw/status/counter/time/units match original-boot binary frames',
                        'All JSONL events including new-boot READY match binary; metadata summaries match events',
                        'Rejections located after final old raw and before new READY, not inside retained data prefix',
                        'New boot, event sequence restart and MCU clock restart observed; no new-boot CSV rows',
                        'Pre-OPEN STOP/HELLO can retain prior session label; post-OPEN events must match current session'],
                limits=['One manual-reset fixture; not USB unplug, automatic reconnect or long-term reliability',
                        'COBS rejects are localized to reboot boundary; exact source of each byte is not identified',
                        'No proof every emitted frame was saved, exact button-press-to-detection latency or ADC completeness',
                        'New READY is initialization evidence, not a fresh successful calibrated recording',
                        'Bias/verify raw samples absent; CRC summaries only; STOP acknowledgment after Ctrl+C remains unverified'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-dir',type=Path,required=True)
    parser.add_argument('--prefix',default='recovery_reset_01')
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    result = analyze(args.input_dir,args.prefix)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('x',encoding='utf-8') as f:
        json.dump(result,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps({k:result[k] for k in ('status','raw_frames','csv_rows','observed_n0_span_s',
                                         'events','rejected_blocks','new_boot_raw_records_in_csv')},indent=2))


if __name__ == '__main__':
    main()
