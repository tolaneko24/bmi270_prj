"""B4.4 live CRC capture: one I2C BMI270, seven OFFLINE slots. Separate firmware required."""
import argparse
import copy
from collections import Counter, deque
from dataclasses import asdict
from datetime import datetime, timezone
import csv
import json
import math
from pathlib import Path
import time
import uuid
from packet_stream import Event, PacketDecoder
from protocol8 import Frame, Status

FW = 'bmi270_crc_i2c_one_v2'
API_REV = '41129fcfe39c583ee5462d79195741945d51c1fe'


class CaptureCancelled(Exception):
    """Explicit cooperative stop from a viewer, distinct from transport failure."""


def finite3(values):
    if type(values) is not list or len(values) != 3 or any(type(v) not in (int, float) or not math.isfinite(v) for v in values):
        raise ValueError('invalid three-axis metadata')
    return values


def validate_info(info):
    expected = dict(firmware=FW, sensorapi_commit=API_REV, sensor_ready=True, config_ok=True,
                    chip_id=0x24, transport_baud=460800, bus='I2C', i2c_hz=100000,
                    sda=8, scl=9, address=104, odr_hz=100, accel_range_g=4,
                    gyro_range_dps=500, accel_counts_per_g=8192, gyro_counts_per_dps=65.536,
                    active_nodes=[0], offline_nodes=[1, 2, 3, 4, 5, 6, 7], raw_before_app_bias=True,
                    timestamp_kind='mcu_read_begin_us_not_adc')
    for key, value in expected.items():
        if info.get(key) != value or type(info.get(key)) is not type(value):
            raise ValueError(f'configuration mismatch: {key}')
    if type(info.get('internal_status')) is not int or info['internal_status'] & 15 != 1:
        raise ValueError('configuration image status')


def validate_bias(bias_event, verify_event):
    bias = finite3(bias_event.get('bias_dps'))
    if bias_event.get('pass') is not True or verify_event.get('pass') is not True:
        raise ValueError('bias/verification failed; keep the board still and use a new output name')
    for event in (bias_event, verify_event):
        if event.get('stillness_gate') is not True or event.get('duration_s') != 60 or event.get('count', 0) < 4800:
            raise ValueError('independent calibration duration/count/stillness gate')
        if any(v < 0 or v >= .1 for v in finite3(event.get('gyro_std_dps'))):
            raise ValueError('gyro stillness metadata')
        norm, std = event.get('acc_norm_mean_g'), event.get('acc_norm_std_g')
        if type(norm) not in (float, int) or type(std) not in (float, int) or not (.97 < norm < 1.03 and 0 <= std < .01):
            raise ValueError('accel stillness metadata')
    if finite3(verify_event.get('bias_dps')) != bias or any(abs(v) >= .05 for v in finite3(verify_event.get('residual_dps'))):
        raise ValueError('verification bias changed or residual too large')
    return bias


class Reader:
    def __init__(self, serial, raw, events, clock=time.monotonic, stop_event=None, on_progress=None):
        self.serial, self.raw, self.events, self.clock = serial, raw, events, clock
        self.parser = PacketDecoder()
        self.queue = deque()
        self.last_packet = clock()
        self.current_snapshot = dict(self.parser.stats)
        self.progress = {}
        self.stop_event, self.on_progress = stop_event, on_progress

    def send(self, text):
        data = (text+'\n').encode('ascii')
        if self.serial.write(data) != len(data):
            raise ValueError('short command write')

    def next(self, limit, silence=3.0):
        while True:
            if self.stop_event is not None and self.stop_event.is_set():
                raise CaptureCancelled()
            if self.queue:
                packet, received, snapshot = self.queue.popleft()
                self.current_snapshot = snapshot
                return packet, received
            now = self.clock()
            if now > limit:
                raise TimeoutError('phase deadline exceeded')
            if now-self.last_packet > silence:
                raise TimeoutError('stream stale: no valid CRC packet; capture stopped')
            chunk = self.serial.read(4096)
            if chunk:
                self.raw.write(chunk)
                packets = self.parser.feed(chunk)
                received = self.clock()
                if packets:
                    self.last_packet = received
                for packet, snapshot in zip(packets, self.parser.snapshots):
                    if isinstance(packet, Event):
                        self.events.write(json.dumps({'host_receive_monotonic_s': received,
                                                      'packet': asdict(packet)}, allow_nan=False)+'\n')
                    self.queue.append((packet, received, snapshot))

    def wait_event(self, name, seconds, session=None, boot=None):
        end = self.clock()+seconds
        while True:
            packet, _ = self.next(end, silence=20.0 if session is None else 3.0)
            if session is not None:
                if packet.boot_id != boot or packet.synthetic:
                    raise ValueError('device reset/source changed; do not merge boots')
                if isinstance(packet, Event) and packet.data.get('session_id') != session:
                    raise ValueError('session mismatch')
            if isinstance(packet, Event):
                if packet.data['event'] == 'progress':
                    if self.on_progress is not None:
                        self.on_progress(copy.deepcopy(packet.data))
                    kind, count = packet.data.get('kind'), packet.data.get('count', 0)
                    bucket = count//1000
                    if bucket > self.progress.get(kind, 0):
                        self.progress[kind] = bucket
                        print(f'{kind}: {count} samples; tiep tuc giu yen.')
                if packet.data['event'] == 'error' and session is not None:
                    raise ValueError('firmware: '+str(packet.data.get('code')))
                if packet.data['event'] == name:
                    return packet


class RunSink:
    def __init__(self, writer, boot, bias):
        self.writer, self.boot, self.bias = writer, boot, bias
        self.frames, self.ok = 0, 0
        self.last_frame_time = None
        self.last_read_time = None
        self.first_read_time = None
        self.last_read_seq = 0
        self.statuses = Counter()
        self.n0_invalid, self.saturated = 0, 0
        self.norm_mean = 0.0
        writer.writerow(['boot_id', 'frame_seq', 't_frame_us', 'node_id', 'status', 'api_result',
                         'read_seq', 't_read_us', 'sensor_time_raw', 'host_receive_monotonic_s',
                         'ax_raw', 'ay_raw', 'az_raw', 'gx_raw', 'gy_raw', 'gz_raw',
                         'ax_g', 'ay_g', 'az_g', 'gx_dps_corrected', 'gy_dps_corrected', 'gz_dps_corrected'])

    def ingest(self, frame, received):
        if frame.synthetic or frame.boot_id != self.boot:
            raise ValueError('raw source/boot mismatch')
        if frame.frame_seq != (self.frames & 0xffffffff):
            raise ValueError('missing, duplicate or reversed raw frame sequence')
        if self.last_frame_time is not None and frame.t_frame_us <= self.last_frame_time:
            raise ValueError('nonincreasing MCU frame time')
        nodes = sorted(frame.nodes, key=lambda n: n.node_id)
        if any(n.status != Status.OFFLINE for n in nodes[1:]):
            raise ValueError('unexpected active node: this build requires N1..N7 OFFLINE')
        for n in nodes:
            self.statuses[f'N{n.node_id}:{Status(n.status).name}'] += 1
            axes, units, sensor = ('',)*6, ('',)*6, ''
            if n.node_id == 0 and n.status == Status.OK:
                if n.read_seq != ((self.last_read_seq+1) & 0xffffffff):
                    raise ValueError('missing, repeated or reversed N0 read sequence')
                if self.last_read_time is not None and n.t_read_us <= self.last_read_time:
                    raise ValueError('nonincreasing N0 read time')
                self.last_read_time = n.t_read_us
                if self.first_read_time is None:
                    self.first_read_time = n.t_read_us
                self.last_read_seq = n.read_seq
                self.ok += 1
                self.saturated += sum(v in (-32768, 32767) for v in n.axes)
                axes, sensor = n.axes, n.sensor_time
                units = tuple(v/8192 for v in axes[:3])+tuple(axes[i+3]/65.536-self.bias[i] for i in range(3))
                norm = math.sqrt(sum(v*v for v in units[:3]))
                self.norm_mean += (norm-self.norm_mean)/self.ok
            elif n.node_id == 0:
                self.n0_invalid += 1
            self.writer.writerow([frame.boot_id, frame.frame_seq, frame.t_frame_us, n.node_id,
                                  Status(n.status).name, n.api_result, n.read_seq, n.t_read_us,
                                  sensor, f'{received:.9f}', *axes, *units])
        self.last_frame_time = frame.t_frame_us
        self.frames += 1

    def finish(self, end, seconds, delta):
        span = (self.last_read_time-self.first_read_time)/1e6 if self.ok > 1 else 0
        hz = (self.ok-1)/span if span else 0
        gates = dict(end_reason_duration=end.get('reason') == 'duration',
                     frame_count_matches=end.get('frames_sent') == self.frames,
                     valid_count_matches=end.get('valid_n0_sent') == self.ok,
                     firmware_read_errors_zero=end.get('read_errors') == 0,
                     firmware_tx_errors_zero=end.get('tx_failures') == 0,
                     parser_errors_zero=all(delta.get(k, 0) == 0 for k in ('crc_errors', 'rejected', 'oversized', 'truncated_eof')),
                     n0_all_records_valid=self.n0_invalid == 0,
                     no_raw_rail_values=self.saturated == 0,
                     sufficient_record_span=span >= .9*seconds,
                     provisional_read_rate_80_to_120_hz=80 <= hz <= 120,
                     sufficient_valid_count=self.ok >= .8*100*seconds)
        return dict(gates=gates, pass_transport_pilot=all(gates.values()), frames=self.frames,
                    valid_n0=self.ok, n0_invalid=self.n0_invalid, status_counts=dict(self.statuses),
                    observed_n0_span_s=span, mcu_read_hz=hz, saturated_raw_values=self.saturated,
                    accel_norm_mean_g=self.norm_mean if self.ok else None,
                    decoder_during_run=delta,
                    interpretation='Pilot transport gates, not angle accuracy/ADC completeness/8-node synchronization. N1..N7 OFFLINE is expected. 80..120 Hz is a provisional engineering check, not a manufacturer specification.')


def capture(serial, out, seconds=60, notes='', session=None, clock=time.monotonic,
            *, on_state=None, on_frame=None, stop_event=None):
    """Callbacks observe validated state/frames; defaults preserve standalone capture.

    on_frame runs after RunSink validation and CSV writes. Callback failure fails
    the capture and retains evidence. UI drawing must not run in these callbacks.
    """
    if type(seconds) is not int or not 1 <= seconds <= 600:
        raise ValueError('seconds must be integer 1..600')
    session = session or uuid.uuid4().hex
    if len(session) != 32 or any(c not in '0123456789abcdef' for c in session):
        raise ValueError('session needs 32 lowercase hex characters')
    out = Path(out)
    paths = [out, out.with_suffix('.serial.bin'), out.with_suffix('.events.jsonl'), out.with_suffix('.metadata.json')]
    if len(set(paths)) != 4 or any(p.exists() for p in paths):
        raise FileExistsError('output exists; use a new name for all four files')
    out.parent.mkdir(parents=True, exist_ok=True)
    files = []
    metadata = dict(schema='tung.crc_one_i2c.v1', source='hardware_flag_claim_pending_validation',
                    session_id=session, requested_seconds=seconds, notes=notes, status='failed',
                    created_utc=datetime.now(timezone.utc).isoformat(), phase='opening',
                    expected_active_nodes=[0], expected_offline_nodes=list(range(1, 8)),
                    H_cm=None, L_cm=None, angle_reference_used=False)
    reader = None
    sink = None
    def notify(phase, **values):
        if on_state is not None:
            on_state(copy.deepcopy(dict(phase=phase, **values)))
    try:
        # Exclusive creation; do not overwrite data from an earlier attempt.
        for index, path in enumerate(paths):
            files.append(path.open('xb') if index == 1 else path.open('x', encoding='utf-8', newline=''))
        csv_file, raw, events, meta_file = files
        reader = Reader(serial, raw, events, clock, stop_event,
                        lambda data: notify('progress', kind=data.get('kind'), count=data.get('count',0)))
        notify('opening')
        reader.send('STOP')
        reader.send('HELLO')
        info = reader.wait_event('info', 20)
        validate_info(info.data)
        print('Connected firmware:', info.data['firmware'])
        if info.synthetic:
            raise ValueError('synthetic firmware source rejected by live capture')
        boot = info.boot_id
        metadata['boot_id'] = boot
        reader.send('OPEN '+session)
        opened = reader.wait_event('session', 5, session, boot)
        validate_info(opened.data)
        metadata['configuration'] = opened.data
        metadata['phase'] = 'bias'
        notify('bias')
        print('Giu board yen: BIAS 60 s, sau do VERIFY 60 s. Moi giai doan cho 3 s.')
        reader.send('BIAS')
        bias = reader.wait_event('bias_updated', 75, session, boot)
        if bias.data.get('pass') is not True:
            raise ValueError('bias stillness gate failed')
        metadata['bias_measurement'] = bias.data
        print('Bias [deg/s]:', bias.data.get('bias_dps'))
        metadata['phase'] = 'verify'
        notify('verify')
        reader.send('VERIFY')
        verified = reader.wait_event('bias_verified', 75, session, boot)
        metadata['independent_verification'] = verified.data
        bias_values = validate_bias(bias.data, verified.data)
        metadata['bias_dps'] = bias_values
        metadata['phase'] = 'recording'
        reader.send('START '+str(seconds))
        start = reader.wait_event('run_start', 5, session, boot)
        if start.data.get('requested_seconds') != seconds or finite3(start.data.get('bias_dps')) != bias_values:
            raise ValueError('run_start metadata mismatch')
        metadata['run_start'] = start.data
        notify('recording', configuration=metadata['configuration'], bias_dps=bias_values,
               boot_id=boot, session_id=session, requested_seconds=seconds)
        print(f'RECORDING {seconds} s: N0 that, N1..N7 OFFLINE. Cho thong bao SAVED.')
        baseline = dict(reader.current_snapshot)
        sink = RunSink(csv.writer(csv_file), boot, bias_values)
        deadline = clock()+seconds+8
        while True:
            packet, received = reader.next(deadline)
            if packet.boot_id != boot or packet.synthetic:
                raise ValueError('device reset/source change during recording')
            if isinstance(packet, Frame):
                sink.ingest(packet, received)
                if on_frame is not None:
                    on_frame(packet, received)
            else:
                if packet.data.get('session_id') != session:
                    raise ValueError('event session changed during recording')
                if packet.data['event'] == 'error':
                    raise ValueError('firmware: '+str(packet.data.get('code')))
                if packet.data['event'] == 'run_end':
                    metadata['run_end'] = packet.data
                    break
        end_snapshot = reader.current_snapshot
        delta = {k: end_snapshot[k]-baseline[k] for k in baseline}
        metadata['qc'] = sink.finish(metadata['run_end'], seconds, delta)
        metadata['status'] = 'complete' if metadata['qc']['pass_transport_pilot'] else 'qc_failed'
        metadata['phase'] = 'ended'
    except CaptureCancelled:
        metadata.update(status='cancelled', error='operator_stop')
    except KeyboardInterrupt:
        metadata.update(status='cancelled', error='operator_interrupt')
    except Exception as error:
        metadata.update(status='failed', error=str(error))
    finally:
        if reader:
            if metadata['status'] != 'complete':
                try:
                    reader.send('STOP')
                except Exception:
                    pass
            reader.parser.finish()
            metadata['decoder_total_including_handshake'] = reader.parser.stats
        if sink and 'qc' not in metadata:
            metadata['partial_capture'] = dict(frames=sink.frames, valid_n0=sink.ok,
                                                n0_invalid=sink.n0_invalid, status_counts=dict(sink.statuses))
        # files may be partial if exclusive open raced; never overwrite an existing file.
        if len(files) == 4:
            files[3].write(json.dumps(metadata, indent=2, ensure_ascii=False, allow_nan=False))
        for f in files:
            f.close()
    if len(files) != 4:
        raise FileExistsError('could not reserve all output files; no complete capture set was created')
    return metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', required=True)
    parser.add_argument('--seconds', type=int, default=60)
    parser.add_argument('--out', required=True)
    parser.add_argument('--notes', default='')
    args = parser.parse_args()
    if not 1 <= args.seconds <= 600:
        parser.error('--seconds must be 1..600')
    # Validate collision before opening/resetting any device.
    out = Path(args.out)
    if any(p.exists() for p in (out, out.with_suffix('.serial.bin'), out.with_suffix('.events.jsonl'), out.with_suffix('.metadata.json'))):
        parser.error('output exists; choose a new filename')
    try:
        import serial
        connection = serial.Serial(args.port, 460800, timeout=.1, write_timeout=2)
        try:
            # Allows initialization after a possible auto-reset; this is not a validated warmup.
            time.sleep(2)
            result = capture(connection, out, args.seconds, args.notes)
        finally:
            connection.close()
    except Exception as error:
        parser.exit(1, f'ERROR: {error}\n')
    print(json.dumps({'status': result['status'], 'qc': result.get('qc'), 'error': result.get('error'),
                      'run_end_reason': result.get('run_end', {}).get('reason'),
                      'metadata': str(out.with_suffix('.metadata.json'))}, ensure_ascii=False, indent=2))
    print('SAVED: dong cong serial va cac file. Co the rut nguon sau dong nay.')
    if result['status'] != 'complete':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
