"""Check actual pair firmware against two independent CS emulators and its Python parser."""
import contextlib
import csv
import io
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from capture_spi_pair import Run, main


@unittest.skipUnless(shutil.which("gcc") and shutil.which("g++"), "C/C++ host compilers unavailable")
class PairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        root = Path(__file__).resolve().parents[1]
        api = root / "lib/BoschBMI270SensorAPI/src"
        dest = Path(cls.temp.name)
        cls.binary = dest / "pair"
        objects = []
        for name in ("bmi2", "bmi270"):
            obj = dest / f"{name}.o"
            subprocess.run(["gcc", "-std=c99", "-I", str(api), "-c", str(api / f"{name}.c"),
                            "-o", str(obj)], check=True)
            objects.append(str(obj))
        subprocess.run(["g++", "-std=c++11", "-Wall", "-Wextra", "-Werror",
                        *("-I" + str(p) for p in (api, root / "tests/spi_stubs",
                                                 root / "tests/stubs", root / "include")),
                        str(root / "tests/spi_pair_host.cpp"), *objects, "-o", str(cls.binary)],
                       check=True)

    def transcript(self, mode="normal", pair="02"):
        return subprocess.check_output([str(self.binary), mode, pair], text=True).splitlines()

    def parse(self, lines, pair="02"):
        self.run_model = Run(pair, "abc12345", lambda _: None)
        for line in lines:
            self.run_model.add(line)
        return self.run_model.report()

    def test_all_four_labels_and_both_independent_slots(self):
        for pair, cs in {"02": (4, 6), "13": (8, 7), "46": (15, 17), "57": (16, 18)}.items():
            with self.subTest(pair=pair):
                r = self.parse(self.transcript(pair=pair), pair)
                self.assertTrue(r["read_gate"])
                self.assertEqual(list(r["nodes"]), [f"N{x}" for x in pair])
                a, b = r["nodes"].values()
                self.assertEqual((a["cs_gpio"], b["cs_gpio"]), cs)
                self.assertEqual((r["wiring"]["cs_a"], r["wiring"]["cs_b"]), cs)
                self.assertTrue(r["wiring"]["firmware_mapping_confirmed"])
                self.assertGreater(a["bias_candidate_dps"][0], 0)
                self.assertLess(b["bias_candidate_dps"][0], 0)
                self.assertTrue(a["static_bias_gate"] and b["static_bias_gate"])
                self.assertTrue(all(m["isolation_gate"] for m in r["motion"].values()))

    def test_both_move_fails_isolation_but_preserves_static_verdicts(self):
        r = self.parse(self.transcript("coupled"))
        self.assertTrue(r["read_gate"])
        self.assertTrue(all(n["static_bias_gate"] for n in r["nodes"].values()))
        self.assertFalse(any(m["isolation_gate"] for m in r["motion"].values()))

    def test_one_failed_cs_is_identified(self):
        for mode, reason in (("disconnect", "status_error"), ("bad_chip", "init_failed")):
            with self.subTest(mode=mode):
                r = self.parse(self.transcript(mode))
                self.assertFalse(r["read_gate"])
                self.assertEqual((r["end"]["slot"], r["end"]["reason"]), (1, reason))

    def test_missing_rows_reset_and_wrong_pair_fail_closed(self):
        lines = self.transcript()
        with self.assertRaisesRegex(ValueError, "pair mismatch"):
            self.parse(lines, "13")
        i = next(i for i, line in enumerate(lines) if line.startswith("D,"))
        with self.assertRaisesRegex(ValueError, "missing sequence"):
            self.parse(lines[:i] + lines[i+1:])
        with self.assertRaisesRegex(ValueError, "reset"):
            self.parse(lines[:i] + lines[:1] + lines[i:])
        self.assertFalse(self.parse(lines[:-1])["read_gate"])

    def test_old_firmware_or_wrong_cs_map_stops_before_collecting_data(self):
        lines = self.transcript()
        start = next(i for i, line in enumerate(lines) if line.startswith("B,"))
        old = lines[start].replace("PAIR_V3", "PAIR_V2")
        bad_pin = lines[start].rsplit(",", 1)[0] + ",14"
        for row, expected in ((old, "Nạp lại"), (bad_pin, "CS mapping mismatch")):
            with self.subTest(row=row):
                with self.assertRaisesRegex(ValueError, expected):
                    self.parse(lines[:start] + [row] + lines[start+1:])
                self.assertFalse(self.run_model.started)
                self.assertEqual(self.run_model.records, [[], []])

    def test_pair_13_rejects_old_gpio5_map_before_capture(self):
        lines = self.transcript(pair="13")
        start = next(i for i, line in enumerate(lines) if line.startswith("B,"))
        self.assertEqual(lines[start], "B,BMI270_PAIR_V3,abc12345,1,3,8,7")
        lines[start] = "B,BMI270_PAIR_V3,abc12345,1,3,5,7"
        with self.assertRaisesRegex(ValueError, "CS mapping mismatch"):
            self.parse(lines, "13")
        self.assertFalse(self.run_model.started)
        self.assertEqual(self.run_model.records, [[], []])

    def test_firmware_leaves_bus_idle_for_unsupported_and_old_commands(self):
        for pair in ("01", "23", "45", "67", "70", "99", "0"):
            with self.subTest(pair=pair):
                self.assertEqual(self.transcript("invalid", pair), ["R,BMI270_PAIR_V3"])

    def test_cli_captures_both_explicit_node_ids_and_prompts(self):
        serial_data = io.BytesIO(("\n".join(self.transcript(pair="13")) + "\n").encode("ascii"))
        sent = []

        class Port:
            def __enter__(self):
                return self

            def __exit__(self, *_):
                serial_data.close()

            @property
            def in_waiting(self):
                return len(serial_data.getbuffer()) - serial_data.tell()

            def read(self, size):
                return serial_data.read(size)

            def write(self, data):
                sent.append(data)

            def reset_input_buffer(self):
                pass

        opened = []

        def open_port(port, baud, **kwargs):
            opened.append((port, baud))
            return Port()

        serial = types.SimpleNamespace(Serial=open_port, SerialException=OSError)
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as terminal:
            out = Path(temp) / "capture"
            args = ["capture_spi_pair.py", "--port", "COM5", "--pair", "13", "--out", str(out)]
            with patch.dict(sys.modules, {"serial": serial}), patch.object(sys, "argv", args), \
                 patch("capture_spi_pair.secrets.token_hex", return_value="abc12345"), \
                 patch("capture_spi_pair.time.sleep"):
                self.assertEqual(main(), 0)
            with (out / "samples.csv").open(newline="") as file:
                self.assertEqual({(r["slot"], r["node_id"]) for r in csv.DictReader(file)}, {("0", "1"), ("1", "3")})
            self.assertIn("XOAY N1", terminal.getvalue())
            self.assertIn("XOAY N3", terminal.getvalue())
        self.assertEqual(sent, [b"PAIR,13,abc12345\n"])
        self.assertEqual(opened, [("COM5", 250000)])

    def test_probe_reads_a_single_cs_and_leaves_capture_idle(self):
        for pin in ("8", "7"):
            with self.subTest(pin=pin):
                self.assertEqual(self.transcript("probe", pin),
                                 ["R,BMI270_PAIR_V3", "I,pre,0,36,1,0,1", f"CS_PROBE,GPIO{pin},OK"])
        self.assertEqual(self.transcript("probe_bad_chip", "7"),
                         ["R,BMI270_PAIR_V3", "F,init,0,-3", "CS_PROBE,GPIO7,FAIL"])
        for value in ("5", "12", "0", "7,4", ""):
            with self.subTest(value=value):
                self.assertEqual(self.transcript("probe_invalid", value),
                                 ["R,BMI270_PAIR_V3", "CS_PROBE,INVALID_GPIO"])

    def test_probe_all_summarizes_and_continues_after_a_failed_cs(self):
        pins = (4, 8, 6, 7, 15, 16, 17, 18)
        for mode, bad in (("probe_all", ()), ("probe_all_partial", (8,))):
            with self.subTest(mode=mode):
                reply = self.transcript(mode, "ALL")
                results = [line for line in reply if line.startswith("CS_PROBE,")]
                self.assertEqual(results, [f"CS_PROBE,GPIO{p},{'FAIL' if p in bad else 'OK'}" for p in pins])
                self.assertEqual(reply[-1], f"CS_PROBE_SUMMARY,OK={8-len(bad)},FAIL={len(bad)}")
                self.assertFalse(any(line.startswith(("B,", "D,", "E,")) for line in reply))
