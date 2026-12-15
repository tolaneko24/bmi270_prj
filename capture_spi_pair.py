"""Capture one physical pair; preserve the transcript and summarize each test separately."""
import argparse
import csv
import hashlib
import json
import math
import secrets
import statistics
import time
from pathlib import Path

BAUD = 460800
FW = "BMI270_PAIR_V3"
NODE_CS = (4, 5, 6, 7, 15, 16, 17, 18)
DURATIONS = (3, 20, 20, 10, 10)
PAIRS = {"02": (0, 2), "13": (1, 3), "46": (4, 6), "57": (5, 7)}
READ_RATE = (80.0, 120.0)  # Screening gates for this pilot, not Bosch specifications.
RESIDUAL_MAX = 0.05
STATIC_STD_MAX = 0.15
MOVE_MIN = 12.0
OTHER_MAX = 5.0
VALUE_COLS = ("ax", "ay", "az", "gx", "gy", "gz")


def gyro_stats(rows):
    columns = list(zip(*(tuple(v / 65.536 for v in row[4][3:]) for row in rows)))
    return ([statistics.mean(c) for c in columns],
            [statistics.stdev(c) for c in columns]) if len(rows) >= 2 else (None, None)


def p95_speed(rows, bias):
    if not rows or bias is None:
        return None
    speeds = sorted(math.dist([v / 65.536 for v in row[4][3:]], bias) for row in rows)
    return speeds[math.ceil(0.95 * len(speeds)) - 1]


class Run:
    def __init__(self, pair, token, on_phase=print):
        self.pair = pair
        self.node_ids = PAIRS[pair]
        self.token = token
        self.on_phase = on_phase
        self.started = False
        self.phase = -1
        self.infos = {}
        self.failures = []
        self.records = [[], []]
        self.end = None

    def add(self, line):
        p = line.split(",")
        if not self.started:
            if len(p) >= 3 and p[0] == "B" and p[2] == self.token:
                if p[1] != FW:
                    raise ValueError(f"Firmware {p[1]} cũ/khác phiên bản. Nạp lại esp32s3_spi_pair.")
                if len(p) != 7 or p[3:5] != [str(node) for node in self.node_ids]:
                    raise ValueError("firmware pair mismatch")
                expected_cs = [str(NODE_CS[node]) for node in self.node_ids]
                if p[5:7] != expected_cs:
                    raise ValueError(f"firmware CS mapping mismatch: {p[5:7]} vs {expected_cs}")
                self.started = True
            return
        if p[0] == "P":
            _, phase, ms = p
            phase = int(phase)
            if phase != self.phase + 1 or not 0 <= phase < len(DURATIONS) or int(ms) != DURATIONS[phase] * 1000:
                raise ValueError("unexpected phase")
            self.phase = phase
            a, b = (f"N{node}" for node in self.node_ids)
            self.on_phase((
                "Chuẩn bị 3 giây: đặt cả hai module yên trên bàn.",
                "BIAS 20 giây: giữ yên cả hai module.",
                "VERIFY 20 giây: tiếp tục giữ yên cả hai, không đụng dây.",
                f"XOAY {a} trong 10 giây: xoay qua lại nhẹ vài lần, giữ {b} yên.",
                f"XOAY {b} trong 10 giây: xoay qua lại nhẹ vài lần, giữ {a} yên.",
            )[phase])
        elif p[0] == "D":
            if len(p) != 12:
                raise ValueError("invalid data length")
            slot, seq, phase, mcu_us, ticks, *raw = map(int, p[1:])
            if not 0 <= slot < 2 or phase != self.phase or not 1 <= phase <= 4:
                raise ValueError("unexpected data slot or phase")
            if not 0 <= ticks < 2**24 or any(not -32768 <= v <= 32767 for v in raw):
                raise ValueError("data outside wire range")
            records = self.records[slot]
            if seq != len(records) + 1 or mcu_us < 0 or (records and mcu_us <= records[-1][2]):
                raise ValueError(f"missing sequence or nonmonotonic read time on slot {slot}")
            records.append((seq, phase, mcu_us, ticks, raw))
            return slot, records[-1]
        elif p[0] == "I":
            _, stage, slot, chip, status, err, ok = p
            slot, chip, status, err, ok = map(int, (slot, chip, status, err, ok))
            key = (stage, slot)
            if (stage not in ("pre", "post") or not 0 <= slot < 2 or key in self.infos or
                    (stage == "pre" and self.phase != -1) or (stage == "post" and self.phase != 4)):
                raise ValueError("unexpected readback")
            self.infos[key] = {"chip_id": chip, "internal_status": status, "err_reg": err,
                               "pass": ok == 1 and chip == 0x24 and status & 0x0F == 1 and err == 0}
        elif p[0] == "F":
            self.failures.append(line)
        elif p[0] == "E":
            _, token, reason, slot, a, b = p
            if token != self.token:
                raise ValueError("session changed")
            self.end = {"reason": reason, "slot": int(slot), "counts": [int(a), int(b)]}
        else:
            raise ValueError("unexpected line within capture (reset or damaged stream)")

    def report(self):
        per_node = {}
        peaks = {}
        for slot, records in enumerate(self.records):
            phases = {i: [r for r in records if r[1] == i] for i in range(1, 5)}
            counts = {i: len(rows) for i, rows in phases.items()}
            rates = {}
            for i, rows in phases.items():
                span = (rows[-1][2] - rows[0][2]) * 1e-6 if len(rows) > 1 else 0
                rates[i] = (len(rows) - 1) / span if span > 0 else None
            range_ok = all(READ_RATE[0] * DURATIONS[i] <= counts[i] <= READ_RATE[1] * DURATIONS[i]
                           and rates[i] is not None and READ_RATE[0] <= rates[i] <= READ_RATE[1]
                           for i in range(1, 5))
            fit, fit_std = gyro_stats(phases[1])
            verify, verify_std = gyro_stats(phases[2])
            residual = [b - a for a, b in zip(fit, verify)] if fit and verify else None
            enough_static = all(READ_RATE[0] * DURATIONS[i] <= counts[i] for i in (1, 2))
            still = bool(enough_static and fit_std and verify_std and
                         max(fit_std + verify_std) < STATIC_STD_MAX)
            bias_ok = bool(still and residual and max(map(abs, residual)) < RESIDUAL_MAX)
            peaks[slot] = {i: p95_speed(phases[i], fit) for i in (3, 4)}
            rails = sum(v in (-32768, 32767) for r in records for v in r[4])
            checks = {s: self.infos.get((s, slot)) for s in ("pre", "post")}
            per_node[f"N{self.node_ids[slot]}"] = {
                "cs_gpio": NODE_CS[self.node_ids[slot]], "counts": counts, "mcu_read_hz": rates,
                "raw_rail_values": rails, "readback": checks,
                "read_gate": range_ok and rails == 0 and all(c and c["pass"] for c in checks.values()),
                "bias_candidate_dps": fit, "verify_residual_dps": residual,
                "fit_std_dps": fit_std, "verify_std_dps": verify_std,
                "stillness_gate": still, "static_bias_gate": bias_ok,
            }

        motion = {}
        for slot in (0, 1):
            p = slot + 3
            selected, other = peaks[slot][p], peaks[1-slot][p]
            motion[f"N{self.node_ids[slot]}"] = {
                "target_p95_dps": selected, "other_p95_dps": other,
                "isolation_gate": selected is not None and other is not None and
                                  selected >= MOVE_MIN and other < OTHER_MAX,
            }
        completed = (self.end is not None and self.end["reason"] == "duration" and self.phase == 4
                     and self.end["slot"] == -1 and not self.failures
                     and self.end["counts"] == [len(r) for r in self.records])
        return {
            "pair": self.pair, "session": self.token, "firmware_protocol": FW,
            "wiring": {"miso": 10, "mosi": 11, "sck": 12,
                       "cs_a": NODE_CS[self.node_ids[0]], "cs_b": NODE_CS[self.node_ids[1]],
                       "firmware_mapping_confirmed": self.started},
            "odr_hz": 100, "spi_hz": 1000000, "serial_baud": BAUD, "end": self.end,
            "firmware_failures": self.failures, "sequence_and_end_gate": completed,
            "read_gate": completed and all(n["read_gate"] for n in per_node.values()),
            "nodes": per_node, "motion": motion,
            "limits_pilot_only": {"read_rate_hz": READ_RATE, "bias_residual_dps": RESIDUAL_MAX,
                "still_gyro_std_dps": STATIC_STD_MAX, "target_min_p95_dps": MOVE_MIN,
                "other_max_p95_dps": OTHER_MAX},
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", required=True)
    parser.add_argument("--pair", required=True, choices=PAIRS)
    parser.add_argument("--out", required=True, type=Path, help="New directory under data/")
    args = parser.parse_args()
    try:
        import serial
    except ImportError:
        parser.exit(2, "Cài py -m pip install -r requirements.txt trước.\n")
    try:
        args.out.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        parser.exit(2, "Thư mục đã có. Dùng tên lượt mới để giữ bằng chứng cũ.\n")

    def cue(msg):
        print(msg, flush=True)

    run = Run(args.pair, secrets.token_hex(4), cue)
    error = None
    raw_path, csv_path = (args.out / name for name in ("serial.txt", "samples.csv"))
    with raw_path.open("wb") as trace, csv_path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(("node_id", "slot", "seq", "phase", "mcu_read_us", "sensor_ticks", *VALUE_COLS))
        try:
            with serial.Serial(args.port, BAUD, timeout=0.1, write_timeout=2) as port:
                try:
                    cue("Đã mở cổng. Chờ ESP32, chuẩn bị đặt yên cả hai module.")
                    time.sleep(2)
                    port.reset_input_buffer()
                    port.write(f"PAIR,{run.pair},{run.token}\n".encode("ascii"))
                    deadline = time.monotonic() + 85
                    first_deadline = time.monotonic() + 10
                    buffer = bytearray()
                    while run.end is None:
                        if not run.started and time.monotonic() >= first_deadline:
                            raise TimeoutError("không nhận firmware pair; kiểm tra đúng cổng và đã Upload bản mới nhất của env esp32s3_spi_pair")
                        if time.monotonic() >= deadline:
                            raise TimeoutError("không nhận tín hiệu kết thúc")
                        chunk = port.read(max(1, min(port.in_waiting, 4096)))
                        trace.write(chunk)
                        buffer.extend(chunk)
                        while b"\n" in buffer and run.end is None:
                            line, _, remaining = buffer.partition(b"\n")
                            buffer = bytearray(remaining)
                            if not run.started and not line.startswith(b"B,"):
                                continue
                            result = run.add(line.decode("ascii").rstrip("\r"))
                            if result:
                                slot, (seq, phase, t, ticks, raw) = result
                                writer.writerow((run.node_ids[slot], slot, seq, phase, t, ticks, *raw))
                        if len(buffer) > 1024:
                            raise ValueError("serial line too long")
                finally:
                    if run.end is None:
                        try:
                            port.write(b"STOP\n")
                        except (OSError, serial.SerialException):
                            pass
        except (OSError, ValueError, serial.SerialException, KeyboardInterrupt) as exc:
            error = "cancelled" if isinstance(exc, KeyboardInterrupt) else f"{type(exc).__name__}: {exc}"

    report = run.report()
    report["port"] = args.port
    report["error"] = error
    report["status"] = "failed" if error or not report["sequence_and_end_gate"] else "review"
    if (report["status"] == "review" and report["read_gate"] and
            all(n["static_bias_gate"] for n in report["nodes"].values()) and
            all(m["isolation_gate"] for m in report["motion"].values())):
        report["status"] = "pilot_pass"
    report["files_sha256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (raw_path, csv_path)}
    (args.out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    cue(f"SAVED: {args.out} | {report['status']} | đã đóng cổng.")
    if error:
        cue(error)
    return 0 if report["status"] == "pilot_pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
