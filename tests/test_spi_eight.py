"""SPI8 cross-language firmware/logger check against an emulated bus."""
import csv
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from capture_spi_eight import capture, PROFILE, HEADER, PROFILE_KEYS, CS, CS_N0_GPIO9, CS_N0_GPIO3
from protocol8 import cobs_decode, cobs_encode

ROOT = Path(__file__).resolve().parents[1]


class ByteSerial:
    def __init__(self, wire):
        self.wire = wire
        self.position = 0
        self.elapsed = 0
        self.command = b""

    def write(self, data):
        self.command += data
        return len(data)

    @property
    def in_waiting(self):
        return min(73, len(self.wire)-self.position)

    def clock(self):
        return self.elapsed

    def read(self, size):
        self.elapsed += .0005 if self.in_waiting else .2
        result = self.wire[self.position:self.position+size]
        self.position += len(result)
        return result


@unittest.skipUnless(shutil.which("gcc") and shutil.which("g++"), "host compilers unavailable")
class SPIEightTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        work = Path(cls.tmp.name)
        cls.program = work/"spi_eight"
        api = ROOT/"lib/BoschBMI270SensorAPI/src"
        objs = []
        for source in ("bmi2", "bmi270"):
            obj = work/(source+".o")
            subprocess.run(["gcc", "-std=c99", "-I", api, "-c", api/(source+".c"), "-o", obj], check=True)
            objs.append(obj)
        subprocess.run(["g++", "-std=c++11", "-Wall", "-Wextra", "-Werror",
                        "-I", ROOT/"tests/spi_stubs", "-I", ROOT/"tests/stubs",
                        "-I", ROOT/"include", "-I", api, ROOT/"tests/spi_eight_host.cpp",
                        *objs, "-o", cls.program], check=True)
        cls.extended = work/"spi_eight_session"
        subprocess.run(["g++", "-std=c++11", "-Wall", "-Wextra", "-Werror",
                        "-DTUNG_SPI8_EXTENDED=1",
                        "-I", ROOT/"tests/spi_stubs", "-I", ROOT/"tests/stubs",
                        "-I", ROOT/"include", "-I", api, ROOT/"tests/spi_eight_host.cpp",
                        *objs, "-o", cls.extended], check=True)
        cls.alt = work/"spi_eight_session_cs9"
        subprocess.run(["g++", "-std=c++11", "-Wall", "-Wextra", "-Werror",
                        "-DTUNG_SPI8_EXTENDED=1", "-DTUNG_N0_CS9=1",
                        "-I", ROOT/"tests/spi_stubs", "-I", ROOT/"tests/stubs",
                        "-I", ROOT/"include", "-I", api, ROOT/"tests/spi_eight_host.cpp",
                        *objs, "-o", cls.alt], check=True)
        cls.alt3 = work/"spi_eight_session_cs3"
        subprocess.run(["g++", "-std=c++11", "-Wall", "-Wextra", "-Werror",
                        "-DTUNG_SPI8_EXTENDED=1", "-DTUNG_N0_CS3=1",
                        "-I", ROOT/"tests/spi_stubs", "-I", ROOT/"tests/stubs",
                        "-I", ROOT/"include", "-I", api, ROOT/"tests/spi_eight_host.cpp",
                        *objs, "-o", cls.alt3], check=True)
        cls.normal = cls.run_firmware("normal")

    @classmethod
    def run_firmware(cls, mode, extended=False):
        return subprocess.run([cls.extended if extended else cls.program, mode], check=True, capture_output=True).stdout

    def run_capture(self, wire=None, nonce=0x1234abcd, profile=False, seconds=30, mount_node=None, cs_map=CS):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        out = Path(tmp.name)/"data"
        port = ByteSerial(self.normal if wire is None else wire)
        report = capture(port, out, nonce, port.clock, lambda _: None, profile=profile, seconds=seconds, mount_node=mount_node,cs_map=cs_map)
        return report, out, port

    def test_alternate_n0_cs9_preserves_logical_nodes_and_rejects_wrong_map(self):
        from spi8_workflow import audit_source, sha, write_json
        wire=subprocess.run([self.alt,"normal"],check=True,capture_output=True).stdout
        report,out,_=self.run_capture(wire,cs_map=CS_N0_GPIO9)
        self.assertEqual(report["status"],"complete",report)
        self.assertEqual(tuple(report["nodes"][f"N{i}"]["cs_gpio"] for i in range(8)),CS_N0_GPIO9)
        with (out/"samples.csv").open(newline="") as f:
            for row in csv.DictReader(f):
                n=int(row["node"])
                self.assertEqual(int(row["cs_gpio"]),CS_N0_GPIO9[n])
                self.assertEqual(int(row["gx_raw"]),-50+n)
        self.assertEqual(self.run_capture(wire)[0]["status"],"failed")
        self.assertEqual(self.run_capture(self.normal,cs_map=CS_N0_GPIO9)[0]["status"],"failed")
        meta=dict(mode="harness",layout=None,cs_gpio=list(CS_N0_GPIO9),
                  raw_sha256={f:sha(out/f) for f in ("serial.bin","samples.csv","report.json")})
        write_json(out/"workflow.json",meta)
        self.assertEqual(audit_source(out,"harness",None),report)
        meta["cs_gpio"]=list(CS)
        write_json(out/"workflow.json",meta)
        with self.assertRaisesRegex(ValueError,"Source CS map mismatch"):
            audit_source(out,"harness",None)

    def test_alternate_n0_cs3_full_and_single_node(self):
        from spi8_workflow import audit_source, sha, write_json
        wire = subprocess.run([self.alt3,"normal"],check=True,capture_output=True).stdout
        report,out,_ = self.run_capture(wire,cs_map=CS_N0_GPIO3)
        self.assertEqual(report["status"],"complete",report)
        self.assertEqual(tuple(report["nodes"][f"N{i}"]["cs_gpio"] for i in range(8)),CS_N0_GPIO3)
        with (out/"samples.csv").open(newline="") as f:
            for row in csv.DictReader(f):
                n=int(row["node"])
                self.assertEqual(int(row["cs_gpio"]),CS_N0_GPIO3[n])
                self.assertEqual(int(row["gx_raw"]),-50+n)
        self.assertEqual(self.run_capture(wire)[0]["status"],"failed")
        self.assertEqual(self.run_capture(self.normal,cs_map=CS_N0_GPIO3)[0]["status"],"failed")
        self.assertEqual(self.run_capture(wire,cs_map=CS_N0_GPIO9)[0]["status"],"failed")
        meta=dict(mode="harness",layout=None,cs_gpio=list(CS_N0_GPIO3),
                  raw_sha256={f:sha(out/f) for f in ("serial.bin","samples.csv","report.json")})
        write_json(out/"workflow.json",meta)
        self.assertEqual(audit_source(out,"harness",None),report)
        wire = subprocess.run([self.alt3,"mount_n0"],check=True,capture_output=True).stdout
        report,out,_ = self.run_capture(wire,cs_map=CS_N0_GPIO3,mount_node=0)
        self.assertEqual(report["status"],"complete",report)
        self.assertEqual(report["mount_node"],0)
        self.assertGreater(report["nodes"]["N0"]["records"],0)
        self.assertEqual(report["nodes"]["N0"]["cs_gpio"],3)
        self.assertTrue(all(report["nodes"][f"N{i}"]["records"]==0 for i in range(1,8)))
        self.assertEqual(self.run_capture(wire,cs_map=CS,mount_node=0)[0]["status"],"failed")

    def test_distinct_device_data_and_30s_transport(self):
        report, out, port = self.run_capture()
        self.assertEqual(port.command, b"\nRUN8,1234abcd\n")
        self.assertEqual(report["status"], "complete", report)
        self.assertEqual((out/"serial.bin").read_bytes(), self.normal)
        seen = {}
        ticks_n0 = []
        with (out/"samples.csv").open(newline="") as data:
            for row in csv.DictReader(data):
                if row["node"] == "0":
                    ticks_n0.append(int(row["sensor_time_ticks"]))
                seen.setdefault(int(row["node"]), set()).add(int(row["gx_raw"]))
        self.assertEqual(seen, {node: {-50+node} for node in range(8)})
        self.assertTrue(any(right < left for left, right in zip(ticks_n0, ticks_n0[1:])))
        self.assertTrue(all(r["zero_sensor_counter_deltas"] == 0 for r in report["nodes"].values()))
        self.assertTrue(all(r["max_sensor_delta_ticks"] < 384 for r in report["nodes"].values()))

    def test_no_data_status_and_invalid_chip_identify_node(self):
        for mode, reason, node in (("bad_chip", "init_failed", 6),
                                   ("disconnect", "status_error", 7),
                                   ("stall", "no_data", 4)):
            with self.subTest(mode=mode):
                report, _, _ = self.run_capture(self.run_firmware(mode))
                self.assertEqual(report["status"], "failed")
                self.assertEqual(report["run_end"]["reason"], reason)
                self.assertEqual(report["run_end"]["node"], node)
                self.assertEqual(report["nodes"]["N0"]["records"] > 0, mode != "bad_chip")

    def test_uart_faults_and_session_mismatch_fail(self):
        blocks = self.normal.split(b"\0")
        body = bytearray(cobs_decode(blocks[3]))
        body[-5] ^= 1
        corrupt = b"\0".join(blocks[:3]+[cobs_encode(body)]+blocks[4:])
        missing = b"\0".join(blocks[:3]+blocks[4:])
        for wire, nonce, error in ((corrupt, 0x1234abcd, "CRC mismatch"),
                                    (missing, 0x1234abcd, "missing/duplicate packet"),
                                    (self.normal, 12, "session mismatch"),
                                    (b"R,BMI270_PAIR_V3\n", 0x1234abcd, "no SPI8 START"),
                                    (self.normal[:-40], 0x1234abcd, "no SPI8 END")):
            with self.subTest(error=error):
                report, out, _ = self.run_capture(wire, nonce)
                self.assertEqual(report["status"], "failed")
                self.assertIn(error, report["error"])
                self.assertTrue((out/"report.json").is_file())

    def test_profile_real_firmware_metrics_and_unchanged_normal_command(self):
        report, _, port = self.run_capture(self.run_firmware("profile"), profile=True)
        self.assertEqual(port.command, b"\nPROF8,1234abcd\n")
        self.assertEqual(report["status"], "complete", report)
        self.assertEqual(len(report["timing"]), len(PROFILE_KEYS))
        for node in range(8):
            timing = report["timing"][f"sensor_burst_N{node}"]
            self.assertEqual(timing["calls"], report["nodes"][f"N{node}"]["records"])
            self.assertGreater(timing["mean_us"], 0)
            self.assertGreaterEqual(report["timing"][f"node_service_N{node}"]["mean_us"],
                                    report["timing"][f"status_N{node}"]["mean_us"])
        self.assertEqual(report["timing"]["serial_write"]["total_us"], 0)
        report, _, _ = self.run_capture()
        self.assertFalse(report["profiling_requested"])
        self.assertEqual(report["timing"], {})

    def test_injected_uart_wait_is_accounted_after_acquisition(self):
        report, _, _ = self.run_capture(self.run_firmware("profile_uart"), profile=True)
        self.assertIsNone(report["error"], report)
        self.assertTrue(report["gates"]["profile_summary_complete"])
        self.assertTrue(report["gates"]["profile_sample_counts_match"])
        uart = report["timing"]["serial_write"]
        self.assertEqual(uart["max_us"], 4000)
        self.assertEqual(uart["total_us"], uart["calls"]*4000)
        self.assertEqual(uart["mean_us"], 4000)

    def test_profile_requires_new_firmware_and_all_summary_metrics(self):
        report, _, _ = self.run_capture(profile=True)
        self.assertEqual(report["status"], "failed")
        self.assertFalse(report["gates"]["profile_summary_complete"])
        report, _, _ = self.run_capture(self.run_firmware("profile"))
        self.assertIn("unexpected SPI8 profile", report["error"])

    def test_profile_duplicate_and_corrupt_statistics_are_rejected(self):
        import struct
        import zlib
        blocks = self.run_firmware("profile").split(b"\0")
        indices = [i for i, block in enumerate(blocks) if block and
                   HEADER.unpack_from(cobs_decode(block))[2] == 4]
        for variant in ("duplicate_key", "invalid_total", "window"):
            copy = blocks[:]
            i = indices[1]
            body = bytearray(cobs_decode(copy[i]))
            if variant == "duplicate_key":
                original = cobs_decode(copy[indices[0]])
                body[HEADER.size:HEADER.size+3] = original[HEADER.size:HEADER.size+3]
            elif variant == "invalid_total":
                # max_us > total_us is impossible.
                struct.pack_into("<Q", body, HEADER.size+7, 0)
                struct.pack_into("<I", body, HEADER.size+15, 1)
            else:
                struct.pack_into("<Q", body, HEADER.size+19, 1)
            body[-4:] = struct.pack("<I", zlib.crc32(body[:-4]))
            copy[i] = cobs_encode(body)
            report, _, _ = self.run_capture(b"\0".join(copy), profile=True)
            self.assertEqual(report["status"], "failed", variant)
            self.assertIn("invalid SPI8 profile metric", report["error"])

    def test_rejected_tx_buffer_does_not_start_sensor_acquisition(self):
        report, _, _ = self.run_capture(self.run_firmware("tx_buffer_rejected"))
        self.assertEqual(report["status"], "failed")
        self.assertEqual(report["run_end"]["reason"], "tx_error")
        self.assertIsNone(report["start_mcu_us"])
        self.assertEqual(report["run_end"]["counts"], [0]*8)

    def test_extended_60s_and_600s_preserve_wire_and_counts(self):
        for seconds in (60,600):
            with self.subTest(seconds=seconds):
                report, _, port = self.run_capture(self.run_firmware(f"long{seconds}", extended=True),
                                                    profile=seconds==60, seconds=seconds)
                self.assertEqual(report["status"], "complete", report)
                self.assertEqual(report["requested_seconds"], seconds)
                self.assertTrue(all(95 <= r["observed_read_hz"] <= 105 for r in report["nodes"].values()))
                self.assertTrue(all(0 < n < 65536 for n in report["run_end"]["counts"]))
                self.assertTrue(port.command.endswith(f",{seconds}\n".encode()))

    def test_old_firmware_rejects_long_duration_and_new_bounds(self):
        self.assertEqual(self.run_firmware("long60"), b"")
        self.assertEqual(self.run_firmware("invalid_duration", extended=True), b"")
        report, _, _ = self.run_capture(self.normal, seconds=60)
        self.assertEqual(report["status"], "failed")
        self.assertIn("config mismatch", report["error"])

    def test_count_limit_terminates_before_wrap(self):
        # Inject count directly, so the deliberately short wire need not match its END count.
        wire = self.run_firmware("count_limit", extended=True)
        report, _, _ = self.run_capture(wire)
        self.assertEqual(report["status"], "failed")
        self.assertEqual(report["run_end"]["reason"], "count_limit")
        self.assertEqual(report["run_end"]["node"], 0)

    def test_mount_reads_only_selected_node_even_with_seven_absent(self):
        wire=self.run_firmware("mount",extended=True)
        report,out,port=self.run_capture(wire,mount_node=3)
        self.assertEqual(report["status"],"complete",report)
        self.assertEqual(port.command,b"\nMOUNT8,3,1234abcd\n")
        self.assertEqual(report["active_nodes"],[3])
        self.assertTrue(report["gates"]["only_selected_node"])
        self.assertGreater(report["run_end"]["counts"][3],2850)
        self.assertTrue(all(n==0 for i,n in enumerate(report["run_end"]["counts"]) if i!=3))
        from check_spi_mount import evaluate
        from capture_spi_eight import CSV_FIELDS
        with (out/"samples.csv").open(newline="") as f:
            rows=[tuple(int(r[k]) for k in CSV_FIELDS) for r in csv.DictReader(f)]
        self.assertEqual({r[0] for r in rows},{3})
        score=evaluate(rows,report,3,True,True,True)
        self.assertEqual(score["status"],"PASS",score)

    def test_quick_mount_stop_on_existing_cs3_firmware(self):
        from check_spi8_init import check_node
        wire = subprocess.run([self.alt3, "mount_quick_n0"], check=True, capture_output=True).stdout
        port = ByteSerial(wire)
        with tempfile.TemporaryDirectory() as tmp:
            result = check_node(port, Path(tmp)/"N0", 0, CS_N0_GPIO3, nonce=0x1234abcd,
                                clock=port.clock, notify=lambda _: None)
            self.assertEqual(result["init_status"], "PASS", result)
            self.assertEqual(result["read_5s_status"], "PASS", result)
            self.assertGreaterEqual(result["actual_seconds"], 5)
            self.assertLess(result["actual_seconds"], 5.1)
            self.assertEqual(port.command, b"\nMOUNT8,0,1234abcd\n\nSTOP\n")

    def test_mount_rejects_wrong_node_bad_chip_and_old_firmware(self):
        wire=self.run_firmware("mount",extended=True)
        report,_,_=self.run_capture(wire,mount_node=2)
        self.assertIn("mount node mismatch",report["error"])
        self.assertEqual(report["status"],"failed")
        bad,_,_=self.run_capture(self.run_firmware("mount_bad_chip",extended=True),mount_node=3)
        self.assertEqual(bad["run_end"]["reason"],"init_failed")
        self.assertEqual(bad["run_end"]["node"],3)
        self.assertEqual(self.run_firmware("mount"),b"")
        self.assertEqual(self.run_firmware("mount_bad_id",extended=True),b"")

    def test_normal_acquisition_reselects_all_after_mount(self):
        report,_,_=self.run_capture(self.run_firmware("mount_then_all",extended=True))
        self.assertEqual(report["status"],"complete",report)
        self.assertTrue(all(n>0 for n in report["run_end"]["counts"]))

    def run_detail(self, wire, cs_map=CS_N0_GPIO3, nonce=0x1234abcd):
        from check_spi8_init_detail import diagnose
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        out = Path(tmp.name)/"diag"
        port = ByteSerial(wire)
        messages = []
        report = diagnose(port, out, nonce, cs_map, clock=port.clock, notify=messages.append)
        self.assertEqual(port.command, f"\nDIAG8,{nonce:08x}\n".encode())
        self.assertEqual((out/"serial.bin").read_bytes(), wire[:port.position])
        self.assertTrue((out/"report.json").is_file())
        return report, messages

    def test_diag_mixed_chip_config_load_readback_and_all_nodes(self):
        wire = subprocess.run([self.alt3,"diag_mixed"], check=True, capture_output=True).stdout
        report, messages = self.run_detail(wire)
        self.assertTrue(report["transport_complete"], report)
        self.assertEqual(report["status"], "FAIL")
        n = report["nodes"]
        self.assertEqual(list(n), [f"N{i}" for i in range(8)])
        self.assertEqual([n[f"N{i}"]["chip_id"] for i in range(4)], [255, 0, 36, 36])
        self.assertEqual([n[f"N{i}"]["failure_rc"] for i in range(4)], [-3, -3, -9, None])
        self.assertEqual(n["N0"]["first_chip_id_unvalidated"], 255)
        self.assertIsNone(n["N0"]["configure_rc"]["get_sensor_config"])
        self.assertIsNone(n["N0"]["readback"]["chip_id"])
        self.assertEqual(n["N2"]["driver_load_status"], 0)
        self.assertEqual(n["N3"]["readback"]["chip_id"], 255)
        self.assertEqual(n["N3"]["failure_stage"], "readback_mismatch")
        self.assertFalse(n["N3"]["readback_checks"]["chip_id"])
        self.assertEqual([n[f"N{i}"]["status"] for i in range(4, 8)], ["PASS"]*4)
        self.assertEqual(report["unchecked_nodes"], [])
        self.assertIn("N7 GPIO18", "\n".join(messages))

    def test_diag_all_pass_and_correct_map(self):
        wire = subprocess.run([self.alt3,"diag_good"], check=True, capture_output=True).stdout
        report, _ = self.run_detail(wire)
        self.assertEqual(report["status"], "PASS", report)
        for i, row in enumerate(report["nodes"].values()):
            self.assertEqual(row["cs_gpio"], CS_N0_GPIO3[i])
            self.assertEqual(row["chip_id"], 0x24)
            self.assertEqual(row["driver_load_status"], 1)
            self.assertTrue(all(row["readback_checks"].values()))
        self.assertFalse(self.run_detail(wire, cs_map=CS)[0]["transport_complete"])
        self.assertFalse(self.run_detail(wire, nonce=1)[0]["transport_complete"])

    def test_diag_incomplete_duplicate_corrupt_and_legacy_fail_closed(self):
        wire = subprocess.run([self.alt3,"diag_good"], check=True, capture_output=True).stdout
        packets = wire.split(b"\x00")[1:-1]
        self.assertEqual(len(packets), 9)
        def encode(parts):
            return b"\x00" + b"\x00".join(parts) + b"\x00"
        incomplete = self.run_detail(encode(packets[:3]))[0]
        self.assertFalse(incomplete["transport_complete"])
        self.assertEqual(incomplete["unchecked_nodes"], [3,4,5,6,7])
        for bad in (encode([packets[0], packets[0]]),
                    encode([packets[-1]]),
                    encode([bytes([packets[0][0]^1])+packets[0][1:]]),
                    encode(packets[:-1]), b""):
            report, _ = self.run_detail(bad)
            self.assertFalse(report["transport_complete"], report)
            self.assertEqual(report["status"], "FAIL")

    def test_diag_followed_by_unchanged_full_acquisition(self):
        wire = subprocess.run([self.alt3,"diag_then_all"], check=True, capture_output=True).stdout
        report, _, _ = self.run_capture(wire, cs_map=CS_N0_GPIO3)
        self.assertEqual(report["status"], "complete", report)

    def test_diag_stage_decode_and_skipped_values(self):
        from check_spi8_init_detail import DETAIL, decode_node
        payload = DETAIL.pack(0,3,0,2,36,36,0,1,0,-5,127,127,
                              *([127]*5),0,0,0,0,0)
        row = decode_node(payload, 0, CS_N0_GPIO3)
        self.assertEqual(row["failure_stage"], "configure.set_sensor_config")
        self.assertEqual(row["failure_rc"], -5)
        self.assertIsNone(row["configure_rc"]["enable_accel_gyro"])
        self.assertIsNone(row["readback"]["error_register"])
        values = list(DETAIL.unpack(payload))
        values[2] = 1
        with self.assertRaises(ValueError):
            decode_node(DETAIL.pack(*values), 0, CS_N0_GPIO3)

    def test_existing_output_is_kept(self):
        _, path, _ = self.run_capture()
        original = (path/"report.json").read_bytes()
        with self.assertRaises(FileExistsError):
            capture(ByteSerial(b""), path, 12)
        self.assertEqual((path/"report.json").read_bytes(), original)


if __name__ == "__main__":
    unittest.main()


