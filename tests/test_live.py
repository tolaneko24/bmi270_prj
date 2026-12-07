"""Host-only validation. Arduino/Bosch/serial are mocked; no board is connected."""
from dataclasses import replace
import csv
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from capture_crc import capture, validate_info, validate_bias
from packet_stream import Event, PacketDecoder, decode_packet, encode_event, MAX_BLOCK
from protocol8 import Frame, encode, cobs_decode, cobs_encode

ROOT = Path(__file__).resolve().parents[1]
SESSION = '0123456789abcdef0123456789abcdef'


class FakeSerial:
    def __init__(self, data, chunk=4096):
        self.data, self.offset, self.time, self.chunk = data, 0, 0.0, chunk
        self.commands = []

    def read(self, size):
        n = min(size, self.chunk)
        result = self.data[self.offset:self.offset+n]
        self.offset += len(result)
        self.time += len(result)/46080 if result else .1
        return result

    def write(self, data):
        self.commands.append(data)
        return len(data)

    def clock(self):
        return self.time


def unpack_trace(wire):
    return [decode_packet(block) for block in wire.split(b'\0') if block]


def repack(packets):
    return b''.join(encode_event(p) if isinstance(p, Event) else encode(p) for p in packets)


@unittest.skipUnless(shutil.which('g++'), 'optional host C++ compiler unavailable')
class LiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.binary = Path(cls.temp.name)/'firmware_host'
        subprocess.run(['g++', '-std=c++11', '-Wall', '-Wextra', '-Werror',
                        '-I', str(ROOT/'tests/stubs'), '-I', str(ROOT/'include'),
                        '-I', str(ROOT/'lib/BoschBMI270SensorAPI/src'),
                        str(ROOT/'tests/firmware_host.cpp'), '-o', str(cls.binary)],
                       check=True, capture_output=True)
        cls.normal = cls.trace('normal')

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    @classmethod
    def trace(cls, mode):
        return subprocess.run([str(cls.binary), mode], check=True, capture_output=True).stdout

    def run_capture(self, data, chunk=4096, seconds=2):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        out = Path(temp.name)/'capture.csv'
        serial = FakeSerial(data, chunk)
        report = capture(serial, out, seconds, 'HOST MOCK ONLY', SESSION, serial.clock)
        return report, out, serial

    def test_actual_firmware_main_with_mock_api_normal_session(self):
        report, out, serial = self.run_capture(self.normal)
        self.assertEqual(report['status'], 'complete', report)
        self.assertEqual(report['qc']['valid_n0'], 200)
        self.assertEqual(report['qc']['mcu_read_hz'], 100)
        self.assertTrue(report['qc']['gates']['parser_errors_zero'])
        self.assertEqual(serial.commands[:3], [b'STOP\n', b'HELLO\n', ('OPEN '+SESSION+'\n').encode()])
        with out.open(newline='') as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 1600)
        self.assertEqual(sum(r['status'] == 'OFFLINE' for r in rows), 1400)
        self.assertTrue(all(r['ax_raw'] == '' and r['ax_g'] == '' for r in rows if r['node_id'] != '0'))
        n0 = [r for r in rows if r['node_id'] == '0']
        self.assertAlmostEqual(float(n0[0]['az_g']), 1.0)
        self.assertLess(abs(float(n0[0]['gx_dps_corrected'])), 1e-8)
        self.assertEqual(json.loads(out.with_suffix('.metadata.json').read_text())['status'], 'complete')
        self.assertEqual(out.with_suffix('.serial.bin').read_bytes(), self.normal)

    def test_fragmented_serial_chunks(self):
        report, _, _ = self.run_capture(self.normal, 31)
        self.assertEqual(report['status'], 'complete', report)

    def test_i2c_duration_does_not_trigger_false_no_data(self):
        report, _, _ = self.run_capture(self.trace('read_latency'))
        self.assertEqual(report['status'], 'complete', report)
        self.assertEqual(report['run_end']['reason'], 'duration')
        self.assertGreaterEqual(report['qc']['valid_n0'], 160)

    def test_full_60_seconds_with_i2c_duration(self):
        report, _, _ = self.run_capture(self.trace('read_latency_60'), seconds=60)
        self.assertEqual(report['status'], 'complete', report)
        self.assertEqual(report['run_end']['reason'], 'duration')
        self.assertGreaterEqual(report['qc']['valid_n0'], 4800)
        self.assertGreater(report['qc']['observed_n0_span_s'], 59)

    def test_genuine_no_data_still_times_out_after_one_second(self):
        wire = self.trace('no_data_latency')
        packets = unpack_trace(wire)
        good = [n for p in packets if isinstance(p, Frame) for n in p.nodes if n.node_id==0 and n.status==0]
        end = next(p.data for p in packets if isinstance(p, Event) and p.data['event']=='run_end')
        self.assertEqual(end['reason'], 'no_data')
        self.assertGreater(end['end_us']-good[-1].t_read_us, 1000000)
        self.assertLess(end['end_us']-good[-1].t_read_us, 1100000)
        report, _, _ = self.run_capture(wire)
        self.assertEqual(report['status'], 'qc_failed')
        self.assertGreater(report['qc']['n0_invalid'], 0)

    def test_read_error_firmware_reports_invalid_then_end(self):
        report, out, _ = self.run_capture(self.trace('read_error'))
        self.assertEqual(report['status'], 'qc_failed')
        self.assertEqual(report['run_end']['reason'], 'read_error')
        self.assertEqual(report['qc']['n0_invalid'], 1)
        self.assertTrue(out.with_suffix('.metadata.json').exists())

    def test_reset_never_merges_into_previous_session(self):
        report, _, _ = self.run_capture(self.trace('reset'))
        self.assertEqual(report['status'], 'failed')
        self.assertIn('reset', report['error'])

    def test_stopped_run_not_marked_complete(self):
        report, _, _ = self.run_capture(self.trace('stopped'))
        self.assertEqual(report['status'], 'qc_failed')
        self.assertEqual(report['run_end']['reason'], 'stopped')

    def test_stale_timeout_if_stream_silently_disappears(self):
        packets = unpack_trace(self.normal)
        first_raw = next(i for i, p in enumerate(packets) if isinstance(p, Frame))
        report, _, _ = self.run_capture(repack(packets[:first_raw+30]))
        self.assertEqual(report['status'], 'failed')
        self.assertIn('stale', report['error'])

    def test_first_frame_crc_corruption_is_not_accepted(self):
        blocks = self.normal.split(b'\0')
        for i, block in enumerate(blocks):
            if block and isinstance(decode_packet(block), Frame):
                body = bytearray(cobs_decode(block));body[50] ^= 1
                blocks[i] = cobs_encode(body)
                break
        report, _, _ = self.run_capture(b'\0'.join(blocks))
        self.assertEqual(report['status'], 'failed')
        self.assertIn('sequence', report['error'])

    def test_parser_error_in_same_chunk_after_start_is_counted(self):
        blocks = self.normal.split(b'\0')
        for i, block in enumerate(blocks):
            if block and isinstance(decode_packet(block), Frame):
                blocks.insert(i, b'\x05junk')
                break
        report, _, _ = self.run_capture(b'\0'.join(blocks), 1000000)
        self.assertEqual(report['status'], 'qc_failed')
        self.assertFalse(report['qc']['gates']['parser_errors_zero'])

    def test_garbage_before_handshake_kept_but_not_run_error(self):
        report, out, _ = self.run_capture(b'boot text\0'+self.normal)
        self.assertEqual(report['status'], 'complete')
        self.assertGreater(report['decoder_total_including_handshake']['rejected'], 0)
        self.assertTrue(out.with_suffix('.serial.bin').read_bytes().startswith(b'boot text'))

    def test_wrong_session_event_rejected(self):
        packets = unpack_trace(self.normal)
        for i, p in enumerate(packets):
            if isinstance(p, Event) and p.data['event'] == 'bias_verified':
                packets[i] = replace(p, data={**p.data, 'session_id': 'f'*32})
        report, _, _ = self.run_capture(repack(packets))
        self.assertEqual(report['status'], 'failed')
        self.assertIn('session mismatch', report['error'])

    def test_synthetic_source_rejected_by_live_logger(self):
        packets = [replace(p, synthetic=True) for p in unpack_trace(self.normal)]
        report, _, _ = self.run_capture(repack(packets))
        self.assertEqual(report['status'], 'failed')
        self.assertIn('synthetic', report['error'])

    def test_bad_configuration_and_failed_bias(self):
        for event_name, values in [('session', {'accel_range_g': 8}),
                                   ('bias_verified', {'pass': False}),
                                   ('bias_verified', {'residual_dps': [.2, 0, 0]})]:
            packets = unpack_trace(self.normal)
            for i, p in enumerate(packets):
                if isinstance(p, Event) and p.data['event'] == event_name:
                    packets[i] = replace(p, data={**p.data, **values})
            report, _, _ = self.run_capture(repack(packets))
            self.assertEqual(report['status'], 'failed')

    def test_end_count_mismatch_and_missing_end(self):
        packets = unpack_trace(self.normal)
        p = packets[-1]
        self.assertEqual(p.data['event'], 'run_end')
        report, _, _ = self.run_capture(repack(packets[:-1]+[replace(p, data={**p.data, 'frames_sent': 999})]))
        self.assertEqual(report['status'], 'qc_failed')
        report, _, _ = self.run_capture(repack(packets[:-1]))
        self.assertEqual(report['status'], 'failed')

    def test_event_crc_and_bounded_parser(self):
        p = Event(1, 55, 123, False, {'event': 'test', 'session_id': SESSION})
        wire = encode_event(p)
        parser = PacketDecoder()
        self.assertEqual(parser.feed(wire), [p])
        body = bytearray(cobs_decode(wire[:-1]));body[30] ^= 1
        self.assertEqual(parser.feed(cobs_encode(body)+b'\0'), [])
        self.assertEqual(parser.stats['crc_errors'], 1)
        parser.feed(b'x'*(MAX_BLOCK*3))
        self.assertLessEqual(len(parser.buffer), MAX_BLOCK)
        self.assertEqual(parser.feed(b'\0'+wire), [p])

    def test_no_overwrite_existing_output(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)/'same.csv';out.write_text('KEEP')
            serial = FakeSerial(self.normal)
            with self.assertRaises(FileExistsError):
                capture(serial, out, 2, session=SESSION, clock=serial.clock)
            self.assertEqual(out.read_text(), 'KEEP')
            self.assertEqual(serial.commands, [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
