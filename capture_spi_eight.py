"""B5.2: collect an eight-node SPI recording (30 s legacy; 30–600 s session firmware) over UART at 250000."""
import argparse
import csv
import json
import math
from pathlib import Path
import secrets
import struct
import time
import zlib

from protocol8 import cobs_decode

BAUD = 250000
CS = (4, 8, 6, 7, 15, 16, 17, 18)
CS_N0_GPIO9 = (9, *CS[1:])
CS_N0_GPIO3 = (3, *CS[1:])
SUPPORTED_CS_MAPS = (CS, CS_N0_GPIO9, CS_N0_GPIO3)


def add_cs_option(parser):
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--n0-cs9", action="store_true", help="Require N0 CS GPIO9 alternate firmware")
    group.add_argument("--n0-cs3", action="store_true", help="Require N0 CS GPIO3 alternate firmware")


def selected_cs_map(args):
    if args.n0_cs3:
        return CS_N0_GPIO3
    if args.n0_cs9:
        return CS_N0_GPIO9
    return CS


def report_cs_map(report):
    pins = tuple(report["nodes"][f"N{i}"]["cs_gpio"] for i in range(8))
    if pins not in SUPPORTED_CS_MAPS:
        raise ValueError("Unsupported SPI8 CS map")
    return pins
DURATION_US = 30_000_000
MAX_RECORDS = 16
HEADER = struct.Struct("<2sBBII")
START = struct.Struct("<QI8B")
BATCH = struct.Struct("<QB")
RECORD = struct.Struct("<BHH3s6h")
END = struct.Struct("<QBB8H")
PROFILE = struct.Struct("<BBBIQIQ")
PROFILE_METRICS = ("status", "sensor_burst", "node_service", "scan",
                   "loop_delay", "encode", "serial_write")
PROFILE_KEYS = {(metric, node) for metric in range(3) for node in range(8)} | {
    (metric, 255) for metric in range(3, 7)}
CRC = struct.Struct("<I")
MAX_BODY = HEADER.size + BATCH.size + MAX_RECORDS * RECORD.size + CRC.size
MAX_BLOCK = MAX_BODY + MAX_BODY // 254 + 1
REASONS = ("duration", "init_failed", "status_error", "data_error",
           "no_data", "tx_error", "stopped", "readback_failed", "count_limit")
CSV_FIELDS = ("node", "cs_gpio", "read_seq", "mcu_read_begin_us", "sensor_time_ticks",
              "ax_raw", "ay_raw", "az_raw", "gx_raw", "gy_raw", "gz_raw")


class Decoder:
    def __init__(self):
        self.synced = False
        self.buffer = bytearray()

    def feed(self, chunk):
        for value in chunk:
            if not self.synced:
                self.synced = value == 0
            elif value == 0:
                if self.buffer:
                    body = cobs_decode(bytes(self.buffer))
                    self.buffer.clear()
                    if not HEADER.size + CRC.size <= len(body) <= MAX_BODY:
                        raise ValueError("invalid packet size")
                    if zlib.crc32(body[:-CRC.size]) != CRC.unpack_from(body, len(body)-CRC.size)[0]:
                        raise ValueError("CRC mismatch")
                    magic, version, kind, session, seq = HEADER.unpack_from(body)
                    if magic != b"S8" or version != 1:
                        raise ValueError("wrong firmware/packet schema")
                    yield kind, session, seq, body[HEADER.size:-CRC.size]
            else:
                if len(self.buffer) >= MAX_BLOCK:
                    raise ValueError("oversized SPI8 packet")
                self.buffer.append(value)


def summarize(rows, end, duration_us=DURATION_US, mount_node=None, cs_map=CS):
    results = {}
    for node, samples in enumerate(rows):
        count = len(samples)
        span = (samples[-1][0] - samples[0][0]) / 1e6 if count >= 2 else 0
        hz = (count-1) / span if span else None
        gaps = [b[0]-a[0] for a, b in zip(samples, samples[1:])]
        ordered_gaps = sorted(gaps)
        p95 = ordered_gaps[math.ceil(.95*len(gaps))-1]/1000 if gaps else None
        ticks = [(b[1]-a[1]) & 0xffffff for a, b in zip(samples, samples[1:])]
        rails = sum(any(x in (-32768, 32767) for x in row[2]) for row in samples)
        norms = [math.sqrt(sum(x*x for x in row[2][:3]))/8192 for row in samples]
        results[f"N{node}"] = {
            "cs_gpio": cs_map[node], "records": count, "span_s": span, "observed_read_hz": hz,
            "max_read_gap_ms": max(gaps)/1000 if gaps else None,
            "p95_read_gap_ms": p95,
            "intervals_over_15ms": sum(gap > 15_000 for gap in gaps),
            "max_sensor_delta_ticks": max(ticks, default=None),
            "zero_sensor_counter_deltas": ticks.count(0),
            "saturated_rows": rails, "mean_accel_norm_g": sum(norms)/count if count else None,
        }
    selected = list(results.values()) if mount_node is None else [results[f"N{mount_node}"]]
    gates = {
        "end_reason_duration": bool(end and end["reason"] == "duration"),
        ("reported_duration_at_least_30s" if duration_us == DURATION_US else "reported_duration_at_least_requested"): bool(end and end["duration_us"] >= duration_us),
        "all_counts_match": bool(end and end["counts"] == [len(s) for s in rows]),
        "all_spans_at_least_95_percent": all(r["span_s"] >= .95 * duration_us / 1e6 for r in selected),
        "all_read_rates_80_to_120_hz": all(80 <= (r["observed_read_hz"] or 0) <= 120 for r in selected),
        "no_saturated_rows": all(r["saturated_rows"] == 0 for r in results.values()),
    }
    if mount_node is not None:
        gates["only_selected_node"] = all(not records for i, records in enumerate(rows) if i != mount_node)
    return results, gates


def capture(serial, out, nonce, clock=time.monotonic, notify=print, serial_error=OSError,
            profile=False, seconds=30, on_start=None, on_batch=None, stop_event=None, mount_node=None, cs_map=CS):
    if tuple(cs_map) not in SUPPORTED_CS_MAPS:
        raise ValueError("Unsupported SPI8 CS map")
    cs_map=tuple(cs_map)
    if mount_node is not None and (type(mount_node) is not int or mount_node not in range(8) or profile or seconds != 30):
        raise ValueError("mount_node must be 0..7, 30 s, no profile")
    if type(seconds) is not int or not 30 <= seconds <= 600:
        raise ValueError("seconds must be integer 30..600")
    duration_us = seconds * 1_000_000
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    rows = [[] for _ in CS]
    decoder = Decoder()
    start = end = error = last_read = None
    packets = 0
    metrics = {}
    profile_window = None
    last_packet_clock = None
    with (out/"serial.bin").open("wb") as raw, (out/"samples.csv").open("w", newline="", encoding="utf-8") as data:
        csv_out = csv.writer(data)
        csv_out.writerow(CSV_FIELDS)
        try:
            suffix = "" if seconds == 30 else f",{seconds}"
            command = f"\n{'PROF8' if profile else 'RUN8'},{nonce:08x}{suffix}\n".encode("ascii")
            if mount_node is not None:
                command = f"\nMOUNT8,{mount_node},{nonce:08x}\n".encode("ascii")
            if serial.write(command) != len(command):
                raise OSError("short UART command write")
            deadline = clock()+20
            notify("DANG KHOI TAO N0..N7. Dat bo nam yen." if mount_node is None else
                   f"DANG KHOI TAO N{mount_node}, CS GPIO{cs_map[mount_node]}.")
            while end is None:
                if stop_event is not None and stop_event.is_set():
                    raise KeyboardInterrupt
                if start is not None and last_packet_clock is not None and clock()-last_packet_clock > 2:
                    raise TimeoutError("no SPI8 END: no valid packet for >2 s")
                if clock() >= deadline:
                    raise TimeoutError("no SPI8 END" if start is not None else
                                       "no SPI8 START: check firmware (esp32s3_spi_eight_session for MOUNT8), port and baud")
                chunk = serial.read(min(4096, max(1, serial.in_waiting)))
                raw.write(chunk)
                for kind, got_nonce, seq, payload in decoder.feed(chunk):
                    if end is not None:
                        raise ValueError("packet after END")
                    if got_nonce != nonce or seq != packets:
                        raise ValueError("session mismatch or missing/duplicate packet")
                    packets += 1
                    last_packet_clock = clock()
                    if kind == 1:
                        if start is not None or len(payload) != START.size:
                            raise ValueError("invalid SPI8 START")
                        start, duration, *cs = START.unpack(payload)
                        if tuple(cs) != cs_map or duration != duration_us:
                            raise ValueError("SPI8 config mismatch")
                        deadline = clock()+duration/1e6+8
                        notify(f"DANG GHI {seconds} s" + (" + TIMING" if profile else "") +
                               (". Lam theo huong dan tung pha." if on_start else ". Giu ca tam node yen den khi bao SAVED."))
                        if on_start:
                            on_start(start)
                    elif kind == 2:
                        if metrics:
                            raise ValueError("SPI8 BATCH after profile summary")
                        if start is None or len(payload) < BATCH.size:
                            raise ValueError("SPI8 BATCH without START")
                        base, count = BATCH.unpack_from(payload)
                        if not 1 <= count <= MAX_RECORDS or len(payload) != BATCH.size+count*RECORD.size:
                            raise ValueError("SPI8 batch size/count mismatch")
                        accepted = []
                        for node, read_seq, delta, tick_bytes, *axes in RECORD.iter_unpack(payload[BATCH.size:]):
                            t = base+delta
                            if (node >= len(CS) or not start <= t < start+duration_us or
                                    (last_read is not None and t < last_read)):
                                raise ValueError("invalid node or read timestamp")
                            if mount_node is not None and node != mount_node:
                                raise ValueError(f"mount node mismatch: expected N{mount_node}, got N{node}")
                            series = rows[node]
                            if read_seq != len(series)+1 or (series and t <= series[-1][0]):
                                raise ValueError(f"N{node}: invalid sequence or nonincreasing read timestamp")
                            tick = int.from_bytes(tick_bytes, "little")
                            series.append((t, tick, axes))
                            last_read = t
                            row = (node, cs_map[node], read_seq, t, tick, *axes)
                            csv_out.writerow(row)
                            accepted.append(row)
                        if on_batch:
                            on_batch(accepted)
                    elif kind == 4:
                        if not profile or start is None or len(payload) != PROFILE.size:
                            raise ValueError("unexpected SPI8 profile summary")
                        version, metric, node, count, total, maximum, window = PROFILE.unpack(payload)
                        key = metric, node
                        if (version != 1 or key not in PROFILE_KEYS or key in metrics or
                                window == 0 or (profile_window is not None and window != profile_window) or
                                maximum > total or total > count*maximum or
                                (count == 0 and (total or maximum))):
                            raise ValueError("invalid SPI8 profile metric")
                        profile_window = window
                        name = PROFILE_METRICS[metric] + (f"_N{node}" if node != 255 else "")
                        metrics[key] = dict(name=name, calls=count, total_us=total,
                                            mean_us=total/count if count else None,
                                            max_us=maximum, window_fraction=total/window)
                    elif kind == 3:
                        if len(payload) != END.size:
                            raise ValueError("invalid SPI8 END")
                        duration, reason, node, *counts = END.unpack(payload)
                        if reason >= len(REASONS) or (node != 255 and node >= len(CS)):
                            raise ValueError("invalid SPI8 end reason/node")
                        if start is None and reason not in (1, 5):
                            raise ValueError("END without START")
                        end = dict(duration_us=duration, reason=REASONS[reason],
                                   node=None if node == 255 else node, counts=counts)
                    else:
                        raise ValueError("unknown SPI8 packet type")
            if decoder.buffer:
                raise ValueError("incomplete packet after END")
        except KeyboardInterrupt:
            error = "cancelled by operator"
            try:
                serial.write(b"\nSTOP\n")
            except (OSError, serial_error):
                pass
        except (OSError, ValueError, serial_error) as exc:
            error = str(exc)
            try:
                serial.write(b"\nSTOP\n")
            except (OSError, serial_error):
                pass

    node_results, gates = summarize(rows, end, duration_us, mount_node, cs_map)
    gates["transport_integrity"] = error is None and start is not None and end is not None
    if profile:
        gates["profile_summary_complete"] = set(metrics) == PROFILE_KEYS
        gates["profile_sample_counts_match"] = all(
            metrics.get((1, node), {}).get("calls") == len(samples)
            for node, samples in enumerate(rows))
    status = "complete" if all(gates.values()) else "failed"
    report = dict(status=status, error=error, protocol="SPI8 v1", baud=BAUD, packets=packets,
                  odr_config_hz=100, accel_range_g=4, gyro_range_dps=500,
                  start_mcu_us=start, run_end=end, requested_seconds=seconds, gates=gates, nodes=node_results,
                  profiling_requested=profile, profile_window_us=profile_window,
                  timing={v["name"]: {k: value for k, value in v.items() if k != "name"}
                          for v in metrics.values()},
                  interpretation=("Bench transport QC. 80–120 Hz and time-span gates are pilot criteria. "
                                  "MCU read times and local counters do not establish ADC completeness, "
                                  "synchronization, angle accuracy, or power stability."))
    if mount_node is not None:
        report.update(mount_node=mount_node, active_nodes=[mount_node],
                      interpretation="Single-node mounting screening transport; other nodes intentionally not sampled. Not an eight-node transport acceptance.")
    (out/"report.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    return report


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--port", required=True)
    args.add_argument("--out", type=Path, required=True)
    args.add_argument("--seconds", type=int, choices=range(30,601), metavar="30..600", default=30,
                      help=">30 requires esp32s3_spi_eight_session")
    args.add_argument("--profile", action="store_true", help="request firmware SPI/poll/UART timing")
    args.add_argument("--node", type=int, choices=range(8), help="30 s single-node MOUNT8 transport diagnostic (session firmware)")
    add_cs_option(args)
    opts = args.parse_args()
    if opts.node is not None and (opts.profile or opts.seconds != 30):
        args.error("--node only supports 30 s without --profile")
    try:
        import serial
    except ImportError:
        args.exit(1, "Chua co pyserial. Chay: py -m pip install -r requirements.txt\n")
    if opts.out.exists():
        args.error("Thu muc dau ra da ton tai. Doi hau to de giu du lieu goc.")
    try:
        with serial.Serial(opts.port, BAUD, timeout=.15, write_timeout=2) as dev:
            time.sleep(2)
            dev.reset_input_buffer()
            report = capture(dev, opts.out, secrets.randbits(32), serial_error=serial.SerialException, profile=opts.profile, seconds=opts.seconds, mount_node=opts.node,
                             cs_map=selected_cs_map(opts))
    except OSError as exc:
        args.exit(1, f"Khong mo duoc cong/tep: {exc}\n")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if opts.profile and report["timing"]:
        print("TIMING: mean/max la thoi gian goi ham, khong phai do tre ADC.")
        for name in ("scan", "loop_delay", "encode", "serial_write"):
            metric = report["timing"].get(name)
            if metric:
                print(f"{name}: mean={metric['mean_us']:.1f} us, max={metric['max_us']} us")
    print(f"SAVED: {opts.out / 'report.json'} ({report['status']})")
    return int(report["status"] != "complete")


if __name__ == "__main__":
    raise SystemExit(main())

