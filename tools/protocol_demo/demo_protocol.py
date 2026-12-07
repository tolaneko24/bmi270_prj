"""Run the synthetic protocol demonstration. No ESP32/COM connection needed."""
import sys
from pathlib import Path as _Path
sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))
from dataclasses import replace
from pathlib import Path
import json
import random
from protocol8 import Frame, Node, Status, StreamDecoder, SequenceQC, encode, cobs_encode, pack_body
from offline_decode import decode_file

ROOT = Path(__file__).resolve().parent


def frames():
    counters = [0]*8
    for i in range(200):
        timestamp = 1000000+i*10000  # artificial MCU clock, NOT elapsed wall time
        nodes = []
        for identity in range(8):
            failed = i == 100 and identity == 3
            if not failed:
                counters[identity] += 1
            read_time = timestamp+identity*200
            axes = (20+identity, -15-identity, 8192, -8, -24, -11)
            nodes.append(Node(identity, Status.IO_ERROR if failed else Status.OK,
                              -1 if failed else 0, counters[identity], read_time,
                              0 if failed else (read_time*256//10000) & 0xffffff,
                              (0,)*6 if failed else axes))
        yield Frame(i, 0xa1b2c3d4, timestamp, True, tuple(nodes))


def build_streams():
    # Clean stream uses independently contiguous per-node successful-read counters.
    clean_frames = []
    for f in frames():
        clean_frames.append(replace(f, nodes=tuple(replace(n, status=Status.OK, api_result=0,
                 read_seq=f.frame_seq+1,
                 sensor_time=(n.t_read_us*256//10000) & 0xffffff,
                 axes=(20+n.node_id, -15-n.node_id, 8192, -8, -24, -11)) for n in f.nodes)))
    clean = b''.join(encode(f) for f in clean_frames)
    corrupted = bytearray(b'noise\x00')
    for f in frames():
        i = f.frame_seq
        if i == 70:
            continue  # whole emitted frame missing from transport
        if i == 40:
            body = bytearray(pack_body(f))
            body[50] ^= 1  # payload mutation, retain old CRC
            wire = cobs_encode(body)+b'\x00'
        else:
            wire = encode(f)
        if i == 120:
            wire = wire[:-1]  # merge 120/121 by removing delimiter
        if i == 199:
            wire = wire[:len(wire)//2]  # incomplete final packet: never accepted
        corrupted.extend(wire)
    return clean, bytes(corrupted)


def run_demo(directory):
    directory.mkdir(exist_ok=True)
    clean, corrupted = build_streams()
    (directory/'clean_SYNTHETIC.bin').write_bytes(clean)
    (directory/'faults_SYNTHETIC.bin').write_bytes(corrupted)
    clean_report = decode_file(directory/'clean_SYNTHETIC.bin', directory/'clean_SYNTHETIC.csv')
    bad_report = decode_file(directory/'faults_SYNTHETIC.bin', directory/'faults_SYNTHETIC.csv')
    assert clean_report['decoder']['accepted'] == 200
    assert clean_report['qc']['complete_frames'] == 200
    assert clean_report['qc']['frame_missing_observed'] == 0
    assert bad_report['decoder']['accepted'] == 195
    assert bad_report['decoder']['crc_errors'] == 1
    assert bad_report['decoder']['oversized'] == 1
    assert bad_report['decoder']['truncated_eof'] == 1
    assert bad_report['qc']['frame_missing_observed'] == 4
    assert bad_report['qc']['invalid_node_records'] == 1
    assert bad_report['qc']['complete_frames'] == 194
    metadata = {
        'mode': 'SYNTHETIC', 'protocol': 'tung.raw8.prototype.v1',
        'boot_id': 0xa1b2c3d4,
        'session_label': 'synthetic-protocol-test-only',
        'hardware_connected': False, 'firmware_changed': False,
        'node_ids': list(range(8)), 'units_on_wire': 'signed raw counts',
        'illustrative_ranges_only': {'accel_g': 4, 'gyro_dps': 500, 'odr_hz': 100},
        'gyro_bias_on_wire': 'not subtracted', 'bias_calibrated': False,
        'timing': 'fabricated read/attempt timestamps; not ADC timestamps or performance evidence',
        'mounting_heading': 'not calibrated or estimated in this demo',
        'notes': ['All files are synthetic, not recorded sensor measurements.',
                  'Live integration must bind mode/boot/session/configuration before physical-unit conversion.',
                  'No auto-conversion to physical units is performed here.'],
    }
    (directory/'SYNTHETIC.metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    result = {'mode': 'SYNTHETIC', 'status': 'PASS', 'clean': clean_report, 'faults': bad_report,
              'interpretation': 'Observed sequence gaps count emitted packets only. Missing final sequence is not inferred without a following packet or independent end marker. CRC is not proof of sensor accuracy or ADC sample completeness.'}
    (directory/'demo_report.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    return result


if __name__ == '__main__':
    report = run_demo(ROOT/'demo_output')
    print('=== TUNG / B4.3 / SYNTHETIC ONLY ===')
    print('Khong ket noi COM, khong nap hay thay firmware ESP32.')
    print('CLEAN: 200/200 frames, 1600 valid node records -> PASS')
    print('FAULTS: 195 accepted frames; 1 CRC error; 1 oversized block; 1 incomplete EOF.')
    print('1 invalid N3 record; 4 missing emitted frame sequences observed between received frames.')
    print('194 complete frames eligible for a later 8-node processing stage.')
    print('Recovery and expected fault counters -> PASS')
    print('Files: demo_output/ | Overall SYNTHETIC protocol check: PASS')
