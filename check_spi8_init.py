"""Quick individual-node initialization and 5 s read check on session firmware.

Uses the existing 30 s MOUNT8 command, followed by STOP at the first verified
sample at/after 5 s from START. Keeps the original 30 s capture verdict intact.
"""
import argparse
import json
from pathlib import Path
import secrets
import time

from capture_spi_eight import BAUD, CS, add_cs_option, capture, selected_cs_map

CHECK_SECONDS = 5
STOP = b"\nSTOP\n"


def write_json(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def check_node(port, out, node, cs_map=CS, *, nonce=None, clock=time.monotonic,
               notify=print, serial_error=OSError):
    """START verifies initialization; read status separately verifies the short run."""
    out = Path(out)
    start_us = None
    stop_sent = False

    def began(t):
        nonlocal start_us
        start_us = t
        notify(f"N{node}: INIT PASS. Kiem tra doc trong {CHECK_SECONDS} s.")

    def batch(rows):
        nonlocal stop_sent
        if start_us is not None and not stop_sent and rows[-1][3] - start_us >= CHECK_SECONDS * 1_000_000:
            if port.write(STOP) != len(STOP):
                raise OSError("short UART STOP write")
            stop_sent = True

    raw = capture(port, out, secrets.randbits(32) if nonce is None else nonce,
                  clock=clock, notify=lambda msg: notify(msg) if not msg.startswith("DANG GHI ") else None,
                  serial_error=serial_error, seconds=30, mount_node=node,
                  cs_map=cs_map, on_start=began, on_batch=batch)
    end = raw["run_end"]
    sample = raw["nodes"][f"N{node}"]
    gates = raw["gates"]
    init_failed = (start_us is None and raw["error"] is None and end is not None
                   and end["reason"] == "init_failed" and end["node"] == node
                   and end["duration_us"] == 0 and end["counts"] == [0]*8)
    init_status = "PASS" if start_us is not None else "FAIL" if init_failed else "UNKNOWN"
    # STOP deliberately leaves the legacy 30 s transport verdict failed.
    # Only the dedicated short-check gates are used here, never for harness/S01-S14.
    read_gates = dict(
        init_confirmed=init_status == "PASS",
        acknowledged_stop=bool(stop_sent and end and end["reason"] == "stopped" and end["node"] is None),
        duration_5_to_6s=bool(end and CHECK_SECONDS * 1_000_000 <= end["duration_us"] <= 6_000_000),
        span_at_least_4_75s=sample["span_s"] >= .95 * CHECK_SECONDS,
        transport_integrity=gates["transport_integrity"],
        only_selected_node=gates["only_selected_node"],
        all_counts_match=gates["all_counts_match"],
        rate_95_to_105=95 <= (sample["observed_read_hz"] or 0) <= 105,
        p95_gap_at_most_15ms=sample["p95_read_gap_ms"] is not None and sample["p95_read_gap_ms"] <= 15,
        max_gap_at_most_25ms=sample["max_read_gap_ms"] is not None and sample["max_read_gap_ms"] <= 25,
        no_zero_sensor_counter_delta=sample["zero_sensor_counter_deltas"] == 0,
        no_saturated_rows=gates["no_saturated_rows"])
    read_status = ("PASS" if all(read_gates.values()) else "FAIL") if init_status == "PASS" else "NOT_RUN"
    result = dict(node=node, cs_gpio=cs_map[node], cs_map_verified=start_us is not None,
                  init_status=init_status, read_5s_status=read_status, target_seconds=CHECK_SECONDS,
                  actual_seconds=end["duration_us"]/1e6 if end else None,
                  records=sample["records"], observed_read_hz=sample["observed_read_hz"],
                  reason=end["reason"] if end else None, error=raw["error"], read_gates=read_gates,
                  raw_status=raw["status"],
                  note="STOP is expected for the short diagnostic. report.json remains the original 30 s capture result.")
    # Continue only when the selected request definitely finished and the UART
    # session is clean. An INIT failure has no START/map verification.
    result["safe_to_continue"] = bool(raw["error"] is None and end is not None and
                                     (init_failed or (start_us is not None and gates["all_counts_match"]
                                                      and gates["only_selected_node"])))
    write_json(out/"init_check.json", result)
    notify(f"N{node} GPIO{cs_map[node]} | INIT {init_status} | READ 5s {read_status} | "
           f"{sample['records']} mau | {result['reason'] or result['error'] or 'no END'}")
    return result


def scan(port, out, nodes, cs_map=CS, *, check=check_node, notify=print, serial_error=OSError):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    nodes = list(nodes)
    results = []
    for node in nodes:
        result = check(port, out/f"N{node}", node, cs_map, notify=notify, serial_error=serial_error)
        results.append(result)
        if not result["safe_to_continue"]:
            notify("Dung quet: phien UART chua ket thuc tin cay. Kiem tra cong/board truoc khi chay lai.")
            break
    summary = dict(requested_nodes=nodes, checked_nodes=[r["node"] for r in results],
                   unchecked_nodes=nodes[len(results):], target_seconds_per_node=CHECK_SECONDS,
                   results=results,
                   status="PASS" if len(results) == len(nodes) and all(
                       r["init_status"] == "PASS" and r["read_5s_status"] == "PASS" for r in results) else "FAIL",
                   note="Independent short node diagnostics, not simultaneous eight-node or 30 s harness acceptance.")
    write_json(out/"summary.json", summary)
    notify(f"SAVED: {out/'summary.json'} ({summary['status']})")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", required=True)
    parser.add_argument("--node", type=int, choices=range(8), help="Omit to scan N0..N7 in order")
    parser.add_argument("--out", type=Path, required=True)
    add_cs_option(parser)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Thu muc dau ra da ton tai. Doi hau to de giu log.")
    try:
        import serial
    except ImportError:
        parser.exit(1, "Chua co pyserial. Chay: py -m pip install -r requirements.txt\n")
    try:
        with serial.Serial(args.port, BAUD, timeout=.15, write_timeout=2) as port:
            time.sleep(2)
            port.reset_input_buffer()
            summary = scan(port, args.out, range(8) if args.node is None else [args.node],
                           selected_cs_map(args), serial_error=serial.SerialException)
    except (OSError, serial.SerialException) as err:
        parser.exit(1, f"Khong mo duoc cong/tep: {err}\n")
    return int(summary["status"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
