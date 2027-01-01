"""Host-only checks of the quick MOUNT8/STOP diagnostic."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock
import zlib

import check_spi8_init as q
from capture_spi_eight import CS, CS_N0_GPIO3, HEADER, START, BATCH, RECORD, END, CRC
from protocol8 import cobs_encode
from test_spi_eight import ByteSerial

NONCE = 0x1234abcd
T0 = 1_000_000


def packet(kind, seq, payload):
    data = HEADER.pack(b"S8", 1, kind, NONCE, seq) + payload
    return cobs_encode(data + CRC.pack(zlib.crc32(data))) + b"\0"


def wire(node=0, n=503, reason=6, *, pins=CS_N0_GPIO3, failed_node=None, no_start=False, duration=None):
    counts = [0]*8
    end_node = 255 if failed_node is None else failed_node
    if no_start:
        return b"\0" + packet(3, 0, END.pack(0, reason, end_node, *counts))
    counts[node] = n
    data = [b"\0", packet(1, 0, START.pack(T0, 30_000_000, *pins))]
    for i in range(n):
        t = T0 + i*10000
        row = RECORD.pack(node, i+1, 0, (i*256).to_bytes(3, "little"), 0, 0, 8192, 0, 0, 0)
        data.append(packet(2, i+1, BATCH.pack(t, 1)+row))
    return b"".join(data) + packet(3, n+1, END.pack(n*10000 if duration is None else duration,
                                                     reason, end_node, *counts))


class QuickCheckTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.i = 0

    def run_check(self, data, *, port_class=ByteSerial):
        port = port_class(data)
        self.i += 1
        out = self.root/str(self.i)
        answer = q.check_node(port, out, 0, CS_N0_GPIO3, nonce=NONCE, clock=port.clock, notify=lambda _: None)
        raw = json.loads((out/"report.json").read_text())
        self.assertEqual(answer, json.loads((out/"init_check.json").read_text()))
        self.assertEqual((out/"serial.bin").read_bytes(), data[:port.position])
        return answer, raw, port

    def test_stop_after_five_and_raw_verdict_unchanged(self):
        answer, raw, port = self.run_check(wire())
        self.assertEqual((answer["init_status"], answer["read_5s_status"]), ("PASS", "PASS"))
        self.assertTrue(answer["cs_map_verified"])
        self.assertEqual(answer["records"], 503)
        self.assertEqual(port.command, b"\nMOUNT8,0,1234abcd\n\nSTOP\n")
        self.assertTrue(answer["safe_to_continue"])
        self.assertEqual(raw["status"], "failed")
        self.assertEqual(raw["requested_seconds"], 30)
        self.assertEqual(raw["run_end"]["reason"], "stopped")

    def test_explicit_init_failed_before_start_and_no_stop_required(self):
        answer, _, port = self.run_check(wire(no_start=True, reason=1, failed_node=0))
        self.assertEqual(answer["init_status"], "FAIL")
        self.assertEqual(answer["read_5s_status"], "NOT_RUN")
        self.assertTrue(answer["safe_to_continue"])
        self.assertFalse(answer["cs_map_verified"])
        self.assertEqual(port.command, b"\nMOUNT8,0,1234abcd\n")

    def test_init_unknown_for_no_response_wrong_map_or_wrong_node(self):
        for data in (b"", wire(pins=CS), wire(no_start=True, reason=1, failed_node=1)):
            with self.subTest(data_length=len(data)):
                answer, _, _ = self.run_check(data)
                self.assertEqual(answer["init_status"], "UNKNOWN")
                self.assertEqual(answer["read_5s_status"], "NOT_RUN")
                self.assertFalse(answer["safe_to_continue"])

    def test_unexpected_stop_or_read_failure_not_pass(self):
        for data in (wire(n=35), wire(reason=2, failed_node=0, n=50), wire(reason=0, duration=30_000_000),
                     wire(duration=7_000_000)):
            with self.subTest(data_length=len(data)):
                answer, _, _ = self.run_check(data)
                self.assertEqual(answer["init_status"], "PASS")
                self.assertEqual(answer["read_5s_status"], "FAIL")

    def test_short_stop_write_and_missing_end(self):
        class ShortStop(ByteSerial):
            def write(self, data):
                return super().write(data) - 1 if data == q.STOP else super().write(data)
        answer, _, _ = self.run_check(wire(), port_class=ShortStop)
        self.assertEqual(answer["init_status"], "PASS")
        self.assertEqual(answer["read_5s_status"], "FAIL")
        self.assertFalse(answer["safe_to_continue"])
        self.assertIn("short UART STOP write", answer["error"])
        answer, _, _ = self.run_check(wire()[:-5])
        self.assertEqual(answer["read_5s_status"], "FAIL")
        self.assertFalse(answer["safe_to_continue"])

    def test_scan_continues_explicit_init_failure_but_aborts_uncertain_session(self):
        def result(node, init, safe):
            return dict(node=node, init_status=init, read_5s_status="PASS" if init=="PASS" else "NOT_RUN",
                        safe_to_continue=safe)
        check = Mock(side_effect=[result(0, "FAIL", True), result(1, "PASS", True), result(2, "UNKNOWN", False)])
        out = self.root/"scan"
        summary = q.scan(object(), out, range(8), CS_N0_GPIO3, check=check, notify=lambda _: None)
        self.assertEqual(summary["checked_nodes"], [0,1,2])
        self.assertEqual(summary["unchecked_nodes"], [3,4,5,6,7])
        self.assertEqual(summary["status"], "FAIL")
        original = (out/"summary.json").read_bytes()
        with self.assertRaises(FileExistsError):
            q.scan(object(), out, range(8), check=check, notify=lambda _: None)
        self.assertEqual((out/"summary.json").read_bytes(), original)
