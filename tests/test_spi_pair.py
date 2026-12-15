"""Check actual pair firmware against two independent CS emulators and its Python parser."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from capture_spi_pair import Run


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

    def transcript(self, mode="normal", pair="01"):
        return subprocess.check_output([str(self.binary), mode, pair[0]], text=True).splitlines()

    def parse(self, lines, pair="01"):
        self.run_model = Run(pair, "abc12345", lambda _: None)
        for line in lines:
            self.run_model.add(line)
        return self.run_model.report()

    def test_all_four_labels_and_both_independent_slots(self):
        for pair, cs in {"01": (4, 5), "23": (6, 7), "45": (15, 16), "67": (17, 18)}.items():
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
            self.parse(lines, "23")
        i = next(i for i, line in enumerate(lines) if line.startswith("D,"))
        with self.assertRaisesRegex(ValueError, "missing sequence"):
            self.parse(lines[:i] + lines[i+1:])
        with self.assertRaisesRegex(ValueError, "reset"):
            self.parse(lines[:i] + lines[:1] + lines[i:])
        self.assertFalse(self.parse(lines[:-1])["read_gate"])

    def test_old_firmware_or_wrong_cs_map_stops_before_collecting_data(self):
        lines = self.transcript()
        start = next(i for i, line in enumerate(lines) if line.startswith("B,"))
        old = lines[start].replace("PAIR_V2", "PAIR_V1").rsplit(",", 2)[0]
        bad_pin = lines[start].rsplit(",", 1)[0] + ",14"
        for row, expected in ((old, "Nạp lại"), (bad_pin, "CS mapping mismatch")):
            with self.subTest(row=row):
                with self.assertRaisesRegex(ValueError, expected):
                    self.parse(lines[:start] + [row] + lines[start+1:])
                self.assertFalse(self.run_model.started)
                self.assertEqual(self.run_model.records, [[], []])
