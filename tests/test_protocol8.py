import sys
from pathlib import Path as _Path
ROOT = _Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools/protocol_demo"))
from dataclasses import replace
import math
from pathlib import Path
import random
import shutil
import struct
import subprocess
import tempfile
import unittest
import zlib
from protocol8 import (Frame, Node, Status, HEADER, RECORD, BODY_SIZE, MAX_ENCODED, MAX_WIRE,
                       fixture, validate, encode, decode_block, pack_body, cobs_encode,
                       cobs_decode, StreamDecoder, SequenceQC)
from demo_protocol import build_streams, run_demo


class ProtocolTests(unittest.TestCase):
    def test_wire_layout_sizes(self):
        self.assertEqual((HEADER.size, RECORD.size, BODY_SIZE, MAX_WIRE), (24, 32, 284, 287))

    def test_crc_check_vector(self):
        self.assertEqual(zlib.crc32(b'123456789'), 0xcbf43926)

    def test_cobs_boundaries_and_random_roundtrips(self):
        rng = random.Random(88)
        for size in (0, 1, 2, 253, 254, 255, 284, 508, 509, 1024):
            for raw in (bytes(size), b'\xff'*size, bytes(rng.randrange(256) for _ in range(size))):
                encoded = cobs_encode(raw)
                self.assertNotIn(0, encoded)
                self.assertLessEqual(len(encoded), size+size//254+1)
                self.assertEqual(cobs_decode(encoded), raw)

    def test_bad_cobs(self):
        for value in (b'', b'\x00', b'\x03\x01', b'\x02\x00'):
            with self.assertRaises(ValueError):
                cobs_decode(value)

    def test_cobs_known_examples(self):
        for raw, expected in ((b'', b'\x01'), (b'\x00', b'\x01\x01'),
                              (b'\x11\x22\x00\x33', b'\x03\x11\x22\x02\x33'),
                              (b'\x11\x22', b'\x03\x11\x22')):
            self.assertEqual(cobs_encode(raw), expected)
            self.assertEqual(cobs_decode(expected), raw)

    def test_256_edge_frames_roundtrip(self):
        for i in range(256):
            f = fixture(i)
            wire = encode(f)
            self.assertLessEqual(len(wire), MAX_WIRE)
            self.assertEqual(decode_block(wire[:-1]), f)

    def test_every_single_bit_body_mutation_rejected(self):
        raw = pack_body(fixture(1))
        for i in range(len(raw)):
            for bit in range(8):
                modified = bytearray(raw)
                modified[i] ^= 1 << bit
                with self.assertRaisesRegex(ValueError, '^crc:'):
                    decode_block(cobs_encode(modified))

    def test_schema_failures_even_with_matching_crc(self):
        raw = pack_body(fixture(1))
        for offset, value in ((2, 2), (3, 9), (20, 7), (21, 128), (22, 33),
                              (24+3, 1), (24+32, 0), (24+1, 99)):
            changed = bytearray(raw[:-4])
            changed[offset] = value
            changed.extend(struct.pack('<I', zlib.crc32(changed)))
            with self.assertRaises(ValueError):
                decode_block(cobs_encode(changed))

    def test_bad_node_payload_rejected(self):
        f = fixture(1)
        for node in (replace(f.nodes[0], status=Status.IO_ERROR, api_result=-1),
                     replace(f.nodes[0], api_result=-1),
                     replace(f.nodes[0], sensor_time=1<<24),
                     replace(f.nodes[0], t_read_us=f.t_frame_us-1),
                     replace(f.nodes[0], axes=(32768,)*6),
                     replace(f.nodes[0], node_id=False)):
            with self.assertRaises(ValueError):
                encode(replace(f, nodes=(node,)+f.nodes[1:]))

    def test_arbitrary_chunks(self):
        expected = [fixture(i) for i in range(50)]
        wire = b''.join(encode(f) for f in expected)
        for seed in range(8):
            rng, parser, result, offset = random.Random(seed), StreamDecoder(), [], 0
            while offset < len(wire):
                size = rng.randrange(1, 700)
                result.extend(parser.feed(wire[offset:offset+size]))
                offset += size
            parser.finish()
            self.assertEqual(result, expected)
            self.assertEqual(parser.stats['truncated_eof'], 0)

    def test_missing_delimiter_resync(self):
        a, b, c = (encode(fixture(i)) for i in (1, 2, 3))
        parser = StreamDecoder()
        self.assertEqual(parser.feed(a[:-1]+b+c), [fixture(3)])
        self.assertEqual(parser.stats['oversized'], 1)

    def test_inserted_or_deleted_byte_recovers_at_following_frame(self):
        broken, good = encode(fixture(1)), encode(fixture(2))
        for corrupt in (broken[:30]+broken[31:], broken[:30]+b'\x77'+broken[30:]):
            parser = StreamDecoder()
            self.assertEqual(parser.feed(corrupt+good), [fixture(2)])

    def test_truncated_eof_never_emitted(self):
        parser = StreamDecoder()
        self.assertEqual(parser.feed(encode(fixture(1))[:-1]), [])
        parser.finish()
        self.assertEqual(parser.stats['truncated_eof'], 1)
        self.assertEqual(parser.feed(encode(fixture(2))), [fixture(2)])

    def test_oversize_noise_bounded_and_recovery(self):
        parser = StreamDecoder()
        for _ in range(500):
            parser.feed(b'\xff'*100)
            self.assertLessEqual(len(parser.buffer), MAX_ENCODED)
        self.assertEqual(parser.feed(b'\x00'+encode(fixture(1))), [fixture(1)])
        self.assertEqual(parser.stats['oversized'], 1)

    def test_qc_wrap_duplicate_reverse_reset(self):
        qc = SequenceQC()
        for i in (14, 15, 16, 18):  # uint32 wraps; skip fixture 17's intentional IO error
            self.assertTrue(qc.observe(fixture(i)))
        self.assertFalse(qc.observe(fixture(18)))
        self.assertFalse(qc.observe(fixture(15)))
        self.assertTrue(qc.observe(replace(fixture(1), boot_id=55)))
        self.assertEqual(qc.stats['frame_duplicates'], 1)
        self.assertEqual(qc.stats['frame_reversed'], 1)
        self.assertEqual(qc.stats['boot_changes'], 1)

    def test_qc_time_and_node_staleness(self):
        qc = SequenceQC()
        a, b = fixture(1), fixture(2)
        self.assertTrue(qc.observe(a))
        self.assertFalse(qc.observe(replace(b, t_frame_us=a.t_frame_us)))
        stale = replace(b.nodes[0], read_seq=a.nodes[0].read_seq)
        self.assertFalse(qc.observe(replace(b, nodes=(stale,)+b.nodes[1:])))
        self.assertEqual(qc.stats['frame_nonincreasing_time'], 1)
        self.assertEqual(qc.stats['node_bad_order'], 1)

    def test_fault_demo_and_csv_blank_invalid(self):
        import csv
        with tempfile.TemporaryDirectory() as name:
            result = run_demo(Path(name))
            self.assertEqual(result['status'], 'PASS')
            with (Path(name)/'faults_SYNTHETIC.csv').open(newline='') as stream:
                bad = [r for r in csv.DictReader(stream) if r['status'] != 'OK']
            self.assertEqual(len(bad), 1)
            self.assertEqual(bad[0]['node_id'], '3')
            self.assertEqual(bad[0]['ax_raw'], '')
            self.assertEqual(bad[0]['sensor_time_raw'], '')

    @unittest.skipUnless(shutil.which('g++'), 'optional desktop C++ compiler not installed')
    def test_cpp_encoder_exact_bytes_for_256_frames(self):
        root = ROOT
        with tempfile.TemporaryDirectory() as name:
            binary = Path(name)/'fixtures'
            subprocess.run(['g++', '-std=c++11', '-O2', '-Wall', '-Wextra', '-Werror',
                            '-I', str(root/'include'), str(root/'tests/fixtures/cpp_fixture.cpp'), '-o', str(binary)], check=True, capture_output=True)
            actual = subprocess.run([str(binary)], check=True, capture_output=True).stdout
        expected = b''.join(encode(fixture(i)) for i in range(256))
        self.assertEqual(actual, expected)
        decoder = StreamDecoder()
        self.assertEqual(decoder.feed(actual), [fixture(i) for i in range(256)])


if __name__ == '__main__':
    unittest.main(verbosity=2)
