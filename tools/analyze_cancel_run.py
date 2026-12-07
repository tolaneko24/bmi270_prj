"""Review a Ctrl+C or recorded Windows USB-disconnect fixture independently.

Run from the repo root:
  py tools/analyze_cancel_run.py --input-dir data --prefix recovery_cancel_01 \
      --output docs/evidence/recovery_cancel_01_review.json
Only completed packets are checked by CRC. A final unterminated block is kept
as incomplete evidence; cancellation cannot prove receipt of firmware STOP.
Use --kind unplug for the recorded GetOverlappedResult/PermissionError fixture.
That exception text alone does not prove physical unplugging or an ACL problem.
"""
import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path

from analyze_crc_run import decode, describe


def require(condition, message):
    if not condition:
        raise ValueError(message)


def analyze(source, prefix, kind='cancel'):
    require(kind in ('cancel', 'unplug'), 'unsupported interruption kind')
    paths = {s: source / (prefix + '.' + s)
             for s in ('csv', 'serial.bin', 'events.jsonl', 'metadata.json')}
    hashes = {s: {'bytes': p.stat().st_size,
                  'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
              for s, p in paths.items()}
    meta = json.loads(paths['metadata.json'].read_text(encoding='utf-8'))
    wire = paths['serial.bin'].read_bytes()
    packets, rejected = [], []
    blocks = wire.split(b'\x00')
    offset = 0
    for block in blocks[:-1]:
        if block:
            try:
                packet = decode(block)
            except (ValueError, UnicodeError) as error:
                rejected.append({'offset': offset, 'reason': str(error)})
            else:
                packet['offset'] = offset
                packets.append(packet)
        offset += len(block) + 1
    tail_bytes = len(blocks[-1])
    raw = [p for p in packets if p['kind'] == 'raw']
    events = [p for p in packets if p['kind'] == 'event']
    require(raw and events, 'missing data/events')
    require(not rejected, 'completed block rejected')
    if kind == 'cancel':
        require(meta['status'] == 'cancelled' and meta['error'] == 'operator_interrupt',
                'not an operator cancellation')
    else:
        require(meta['status'] == 'failed' and isinstance(meta.get('error'), str)
                and meta['error'].startswith('GetOverlappedResult failed (PermissionError('),
                'not the recorded Windows serial-disconnect fixture')
    require(meta['phase'] == 'recording', 'not interrupted during recording')
    require('run_end' not in meta and 'qc' not in meta, 'unexpected completion claim')
    require(all(not p['synthetic'] and p['boot_id'] == meta['boot_id'] for p in packets),
            'source or boot changed')
    require([e['seq'] for e in events] == list(range(events[0]['seq'], events[0]['seq'] + len(events))),
            'event sequence gap')
    require(all(e['data']['session_id'] in ('', meta['session_id']) for e in events),
            'event session mismatch')
    names = Counter(e['data']['event'] for e in events)
    require(names['run_start'] == 1 and names['run_end'] == 0 and names['error'] == 0,
            'unexpected run events')
    by_name = {e['data']['event']: e for e in events}
    for field, name in [('configuration', 'session'), ('bias_measurement', 'bias_updated'),
                        ('independent_verification', 'bias_verified'), ('run_start', 'run_start')]:
        require(meta[field] == by_name[name]['data'], 'metadata event mismatch: ' + field)
    config = meta['configuration']
    expected = dict(firmware='bmi270_crc_i2c_one_v2', sensor_ready=True, config_ok=True,
                    bus='I2C', sda=8, scl=9, address=104, i2c_hz=100000, odr_hz=100,
                    chip_id=36, internal_status=1, accel_range_g=4, gyro_range_dps=500,
                    accel_counts_per_g=8192, gyro_counts_per_dps=65.536,
                    sensorapi_commit='41129fcfe39c583ee5462d79195741945d51c1fe',
                    active_nodes=[0], offline_nodes=list(range(1, 8)), transport_baud=460800,
                    raw_before_app_bias=True, timestamp_kind='mcu_read_begin_us_not_adc')
    require(all(type(config.get(k)) is type(v) and config[k] == v for k, v in expected.items()),
            'unexpected configuration')
    bias = meta['bias_dps']
    require(len(bias) == 3 and all(math.isfinite(v) for v in bias), 'bias values')
    for name in ('bias_measurement', 'independent_verification'):
        summary = meta[name]
        require(summary['pass'] is True and summary['stillness_gate'] is True
                and summary['bias_dps'] == bias and summary['duration_s'] == 60
                and summary['count'] >= 4800, 'calibration summary')
        require(len(summary['gyro_std_dps']) == 3
                and all(0 <= v < .1 for v in summary['gyro_std_dps']), 'gyro stillness summary')
        require(.97 < summary['acc_norm_mean_g'] < 1.03
                and 0 <= summary['acc_norm_std_g'] < .01, 'accel stillness summary')
    residual = meta['independent_verification']['residual_dps']
    require(len(residual) == 3 and all(abs(v) < .05 for v in residual), 'verification residual')
    require(meta['run_start']['requested_seconds'] == meta['requested_seconds']
            and meta['run_start']['bias_dps'] == bias, 'run_start settings')
    with paths['events.jsonl'].open(encoding='utf-8') as stream:
        event_rows = [json.loads(line) for line in stream if line.strip()]
    require(len(events) == len(event_rows), 'event count')
    for observed, event in zip(event_rows, events):
        require(observed['packet'] == {k: event[k] for k in ('seq', 'boot_id', 'time_us', 'synthetic', 'data')},
                'event payload/header mismatch')
    require(all(a['host_receive_monotonic_s'] <= b['host_receive_monotonic_s']
                for a, b in zip(event_rows, event_rows[1:])), 'event host time reversed')
    with paths['csv'].open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == len(raw) * 8, 'CSV row count')
    statuses, read_times, frame_times, sensor_times, pc_times = Counter(), [], [], [], []
    max_diff, saturated = 0.0, 0
    for i, frame in enumerate(raw):
        require(frame['frame_seq'] == i and frame['offset'] > by_name['run_start']['offset'],
                'frame sequence/boundary')
        frame_times.append(frame['t_frame_us'])
        group_pc = []
        for j, node in enumerate(frame['nodes']):
            row = rows[i * 8 + j]
            for k in ('boot_id', 'frame_seq', 't_frame_us'):
                require(int(row[k]) == frame[k], 'CSV frame field: ' + k)
            for k in ('node_id', 'api_result', 'read_seq', 't_read_us'):
                require(int(row[k]) == node[k], 'CSV node field: ' + k)
            status = ('OK', 'NOT_READY', 'IO_ERROR', 'OFFLINE', 'STALE')[node['status']]
            require(row['status'] == status, 'CSV status')
            statuses[f'N{j}:{status}'] += 1
            raw_keys = ('ax_raw', 'ay_raw', 'az_raw', 'gx_raw', 'gy_raw', 'gz_raw')
            unit_keys = ('ax_g', 'ay_g', 'az_g', 'gx_dps_corrected', 'gy_dps_corrected', 'gz_dps_corrected')
            if j == 0:
                require(node['status'] == 0 and node['read_seq'] == i + 1, 'N0 status/read sequence')
                require([int(row[k]) for k in raw_keys] == node['axes'], 'CSV raw axes')
                require(int(row['sensor_time_raw']) == node['sensor_time'], 'CSV sensor counter')
                units = [v / 8192 for v in node['axes'][:3]] + [node['axes'][3+k] / 65.536 - bias[k] for k in range(3)]
                for key, value in zip(unit_keys, units):
                    diff = abs(float(row[key]) - value)
                    require(math.isfinite(diff) and diff < 1e-12, 'CSV unit conversion')
                    max_diff = max(max_diff, diff)
                read_times.append(node['t_read_us'])
                sensor_times.append(node['sensor_time'])
                saturated += sum(v in (-32768, 32767) for v in node['axes'])
            else:
                require(node['status'] == 3 and node['read_seq'] == 0, 'OFFLINE node')
                require(all(row[k] == '' for k in raw_keys + unit_keys + ('sensor_time_raw',)), 'OFFLINE CSV values')
            group_pc.append(float(row['host_receive_monotonic_s']))
        require(len(set(group_pc)) == 1, 'CSV frame host times differ')
        pc_times.append(group_pc[0])
    require(all(a < b for a, b in zip(read_times, read_times[1:])), 'read times reversed')
    require(all(a < b for a, b in zip(frame_times, frame_times[1:])), 'frame times reversed')
    require(all(a <= b for a, b in zip(pc_times, pc_times[1:])), 'CSV host times reversed')
    require(meta['partial_capture'] == dict(frames=len(raw), valid_n0=len(raw), n0_invalid=0,
                                          status_counts=dict(statuses)), 'partial summary mismatch')
    expected_decoder = dict(accepted=len(packets), data_frames=len(raw), events=len(events),
                            rejected=0, crc_errors=0, oversized=0, truncated_eof=int(tail_bytes > 0))
    require(meta['decoder_total_including_handshake'] == expected_decoder, 'decoder totals mismatch')
    dt = [b-a for a, b in zip(read_times, read_times[1:])]
    span = (read_times[-1]-read_times[0])/1e6
    status = 'PASS_OPERATOR_CANCEL_CAPTURE_REVIEW' if kind == 'cancel' else 'PASS_SERIAL_DISCONNECT_PREFIX_REVIEW'
    return dict(status=status, interruption_kind=kind, prefix=prefix, files=hashes,
                source_commit='b081b186ecf203fc6f3d8fda277822be86ee975c',
                source_commit_scope='repo baseline inspected; the capture does not embed a build commit hash',
                firmware=config['firmware'], session_id=meta['session_id'], boot_id=meta['boot_id'],
                raw_frames=len(raw), csv_rows=len(rows), offline_rows=len(rows)-len(raw),
                complete_crc_valid_packets=len(packets), events=len(events), event_counts=dict(names),
                frame_sequence_first=raw[0]['frame_seq'], frame_sequence_last=raw[-1]['frame_seq'],
                observed_n0_span_s=span, mcu_read_hz=(len(raw)-1)/span if span else None,
                read_interval_us=describe(dt), sensor_counter_delta_ticks=describe([(b-a) & 0xffffff for a,b in zip(sensor_times,sensor_times[1:])]),
                rejected_complete_blocks=rejected, crc_errors_complete_blocks=0,
                trailing_unterminated_bytes=tail_bytes, raw_saturated_values=saturated,
                max_csv_unit_difference=max_diff, verification_residual_dps=residual,
                metadata_status=meta['status'], metadata_error=meta['error'], metadata_phase=meta['phase'],
                run_end_received=False, firmware_stop_acknowledged=False,
                checks=['Independent COBS/struct/zlib decode of every completed packet',
                        'All CSV raw, status, counters, timestamps and converted units match binary',
                        'All event payloads and headers match JSONL; metadata summaries match CRC-protected events',
                        'Single boot/session, continuous frame/read/event sequences and preserved partial_capture',
                        'Interrupted recording is not labelled complete; EOF fragment counted separately'],
                limits=[('Ctrl+C handling and preservation of the received prefix only; not reset/unplug/reconnect validation'
                         if kind == 'cancel' else
                         'Recorded serial exception during user-directed USB-unplug test; not a unique physical-unplug detector or reconnect validation'),
                        'No run_end/STOP acknowledgment was captured; firmware becoming idle is not established',
                        'An unterminated final block cannot be CRC-validated and is not included as a measurement',
                        'No claim of all emitted frames saved, exact interruption wall time, fsync durability, ADC completeness or 8-node sync',
                        'Bias/verify raw samples are absent; only their CRC-protected summaries are checked'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-dir', type=Path, required=True)
    parser.add_argument('--prefix', default='recovery_cancel_01')
    parser.add_argument('--kind', choices=('cancel', 'unplug'), default='cancel')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = analyze(args.input_dir, args.prefix, args.kind)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write('\n')
    print(json.dumps({k: result[k] for k in ('status', 'raw_frames', 'csv_rows', 'observed_n0_span_s',
                                           'trailing_unterminated_bytes', 'crc_errors_complete_blocks')}, indent=2))


if __name__ == '__main__':
    main()
