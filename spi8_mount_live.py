"""Live, gravity-based fixture alignment aid for the existing eight-node RUN8.

Shows static roll/pitch/tilt without zeroing attitude or fitting references.
Not an MEKF, absolute yaw, dynamic angle measurement, or accuracy acceptance.
Raw frames keep the standard SPI8 transport provenance.
"""
import argparse
from collections import deque
import csv
import math
from pathlib import Path
import secrets
import sys
import threading
import time

import numpy as np

from capture_spi_eight import BAUD, CS, capture, add_cs_option, selected_cs_map
from spi8_accel_cal import validated_offsets
from spi8_angle_manual import DEFAULT_LAYOUT, load_calibration
import spi8_workflow as w

SCHEMA = "tung.spi8.mount-live.v1"
HOST_STALE_S = 0.5
MCU_STALE_S = 0.10
FIELDS = ("host_elapsed_s", "mcu_t_s", "node", "status", "samples",
          "roll_x_deg", "pitch_y_deg", "tilt_deg", "relative_to_n0_deg",
          "acc_norm_g", "gyro_sd_max_dps", "stable")
DIRECTIONS = {
    "+X": ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
    "-X": ((-1, 0, 0), (0, -1, 0), (0, 0, 1)),
    "+Y": ((0, 1, 0), (-1, 0, 0), (0, 0, 1)),
    "-Y": ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
}


def common_gravity(acc, direction):
    """Sensor gravity vector -> nominal common fixture axes (X=N0→N7)."""
    return np.asarray(DIRECTIONS[direction], dtype=float) @ np.asarray(acc, dtype=float)


def angular_separation(u, v):
    """Angle between two unit gravity directions (not full relative attitude)."""
    return math.degrees(math.atan2(float(np.linalg.norm(np.cross(u, v))),
                                   float(np.clip(np.dot(u, v), -1., 1.))))


def empty_node(node, status, count=0):
    return dict(node=f"N{node}", status=status, samples=count, roll_x_deg=None,
                pitch_y_deg=None, tilt_deg=None, relative_to_n0_deg=None,
                acc_norm_g=None, gyro_sd_max_dps=None, stable=False, up=None)


def assess_node(node, rows, direction, offset, window_s, target_deg):
    """Conservative short-window screening; movement may still have display-only estimates."""
    if len(rows) < math.ceil(80 * window_s * .8):
        return empty_node(node, "WAIT", len(rows))
    a = np.asarray(rows, dtype=float)
    dt = np.diff(a[:, 0])
    if a[-1, 0] - a[0, 0] < .8 * window_s * 1e6:
        return empty_node(node, "WAIT", len(rows))
    if np.any(dt <= 0) or np.max(dt) > 50_000:
        return empty_node(node, "GAP", len(rows))
    if not np.isfinite(a).all() or np.any((a[:, 1:] == 32767) | (a[:, 1:] == -32768)):
        return empty_node(node, "BAD", len(rows))
    acc = a[:, 1:4] / w.COUNTS_PER_G - offset
    gyro = a[:, 4:7] / w.COUNTS_PER_DPS
    acc_mean = acc.mean(axis=0)
    v = common_gravity(acc_mean, direction)
    norm = float(np.linalg.norm(v))
    if norm < 1e-8:
        return empty_node(node, "BAD", len(rows))
    u = v / norm
    gx, gy, gz = u
    # Absolute gravity-relative tilt, not zeroed from the first sample.
    roll = math.degrees(math.atan2(gy, gz))
    pitch = math.degrees(math.atan2(-gx, math.hypot(gy, gz)))
    tilt = math.degrees(math.atan2(math.hypot(gx, gy), gz))
    gyro_sd = float(np.max(gyro.std(axis=0)))
    gyro_mean = gyro.mean(axis=0)
    acc_norms = np.linalg.norm(acc, axis=1)
    # No batch gyro bias is fitted here. Mean guard is deliberately loose;
    # stationary screening is heuristic, not proof of no linear acceleration.
    stable = bool(abs(float(acc_norms.mean()) - 1.) <= .05
                  and acc_norms.std() <= .01
                  and np.max(np.linalg.norm(acc - acc_mean, axis=1)) <= .05
                  and gyro_sd <= .15
                  and np.max(np.linalg.norm(gyro - gyro_mean, axis=1)) <= 2.
                  and np.linalg.norm(gyro_mean) <= 3.)
    status = ("MOVE" if not stable else "LEVEL" if tilt <= target_deg else "ADJUST")
    return dict(node=f"N{node}", status=status, samples=len(rows),
                roll_x_deg=roll, pitch_y_deg=pitch, tilt_deg=tilt,
                relative_to_n0_deg=None, acc_norm_g=norm,
                gyro_sd_max_dps=gyro_sd, stable=stable, up=u)


class LiveMount:
    """Bounded live buffers; acquisition callback never renders or does matrix work."""
    def __init__(self, directions, offsets, window_s=1.5, target_deg=1.):
        self.directions = tuple(directions)
        self.offsets = np.asarray(offsets, dtype=float)
        if len(self.directions) != 8 or any(d not in DIRECTIONS for d in self.directions):
            raise ValueError("Need eight declared sensor tangent axes")
        if self.offsets.shape != (8, 3) or not np.isfinite(self.offsets).all():
            raise ValueError("Need finite 8x3 offsets")
        if not math.isfinite(window_s) or not .5 <= window_s <= 5:
            raise ValueError("Window must be 0.5..5 seconds")
        if not math.isfinite(target_deg) or not 0.1 <= target_deg <= 10:
            raise ValueError("Visual tilt target must be 0.1..10 degrees")
        self.window_s = window_s
        self.target_deg = target_deg
        self.lock = threading.Lock()
        self.start_us = None
        self.latest_us = None
        # Upper cap also bounds storage should timestamps stall or rates become excessive.
        self.rows = [deque(maxlen=math.ceil(window_s * 150) + 16) for _ in range(8)]
        self.received = [None] * 8

    def started(self, start_us):
        with self.lock:
            self.start_us = start_us

    def batch(self, rows, arrival=None):
        if not rows:
            return
        arrival = time.monotonic() if arrival is None else arrival
        with self.lock:
            for node, _, _, t, _, *axes in rows:
                self.rows[node].append((t, *axes))
                self.received[node] = arrival
                self.latest_us = t
            cutoff = self.latest_us - self.window_s * 1e6
            for q in self.rows:
                while q and q[0][0] < cutoff:
                    q.popleft()

    def snapshot(self, now=None):
        now = time.monotonic() if now is None else now
        with self.lock:
            start, latest = self.start_us, self.latest_us
            copies = [list(q) for q in self.rows]
            received = list(self.received)
        result = []
        for node, rows in enumerate(copies):
            if received[node] is None:
                status = "WAIT" if latest is None else "MISSING"
                result.append(empty_node(node, status))
            elif (now - received[node] > HOST_STALE_S or not rows
                  or latest - rows[-1][0] > MCU_STALE_S * 1e6):
                result.append(empty_node(node, "STALE", len(rows)))
            else:
                result.append(assess_node(node, rows, self.directions[node],
                                          self.offsets[node], self.window_s, self.target_deg))
        if result[0]["stable"]:
            for item in result:
                if item["stable"]:
                    item["relative_to_n0_deg"] = angular_separation(result[0]["up"], item["up"])
        all_stable = all(item["stable"] for item in result)
        max_pair = (max(angular_separation(a["up"], b["up"])
                        for i, a in enumerate(result) for b in result[i + 1:])
                    if all_stable else None)
        for item in result:
            item.pop("up")
        return dict(mcu_t_s=None if start is None or latest is None else (latest - start) / 1e6,
                    nodes=result, all_stable=all_stable, max_pair_tilt_deg=max_pair)


def format_value(value, digits=2):
    return "     --" if value is None else f"{value:+7.{digits}f}"


def render(snapshot, seconds, target, message=""):
    t = snapshot["mcu_t_s"]
    header = f"SPI8 - KIEM TRA GA LIVE | MCU {'--' if t is None else f'{t:.1f}'}/{seconds}s"
    lines = [header, f"X: trai (+)/phai (-), nhin N0->N7 | Y: nang N0 (+)/N7 (-)",
             f"Muc tieu co khi: tilt <= {target:g} deg (khong phai accuracy PASS)",
             "NODE    X (deg)   Y (deg)  TILT(deg)   dN0(deg)  GYRO SD    TRANG THAI",
             "-" * 76]
    for n in snapshot["nodes"]:
        lines.append(f"{n['node']:<5} {format_value(n['roll_x_deg']):>9} "
                     f"{format_value(n['pitch_y_deg']):>9} {format_value(n['tilt_deg']):>9} "
                     f"{format_value(n['relative_to_n0_deg']):>10} "
                     f"{format_value(n['gyro_sd_max_dps'], 3):>9}    {n['status']}")
    pair = snapshot["max_pair_tilt_deg"]
    lines += ["-" * 76, f"Lech tilt lon nhat giua cap node: {'--' if pair is None else f'{pair:.2f} deg'}",
              "LEVEL = trong muc tieu; ADJUST = lech; MOVE = doi ga yen, goc chi tham khao.",
              "WAIT/GAP/STALE/MISSING/BAD = chua du du lieu tot. Khong tu gan 0.",
              "Ctrl+C de dung va luu, hoac cho het phien. Khong thao/cam day khi co nguon.",
              message]
    return "\n".join(lines)


def write_snapshot(writer, snapshot, host_elapsed):
    for n in snapshot["nodes"]:
        writer.writerow(dict(host_elapsed_s=host_elapsed, mcu_t_s=snapshot["mcu_t_s"],
                             **{k: n[k] for k in FIELDS if k not in ("host_elapsed_s", "mcu_t_s")}))


def run(a):
    import serial
    if not 30 <= a.seconds <= 600:
        raise ValueError("--seconds must be 30..600")
    if not math.isfinite(a.refresh_hz) or not 1 <= a.refresh_hz <= 10:
        raise ValueError("--refresh-hz must be 1..10")
    if a.out.exists():
        raise FileExistsError(a.out)
    cs_map = selected_cs_map(a)
    if cs_map != CS and not a.same_physical_nodes:
        raise ValueError("Alternate CS requires --same-physical-nodes to reuse offsets")
    layout = w.read_layout(a.layout)
    cal = load_calibration(a.accel_cal)
    offsets = validated_offsets(cal["calibration"])
    live = LiveMount(layout["tangent_sensor_axes"], offsets, a.window, a.target_deg)
    stop, done = threading.Event(), threading.Event()
    shared = {"message": "Connecting..."}
    def receive():
        try:
            with serial.Serial(a.port, BAUD, timeout=.15, write_timeout=2) as port:
                time.sleep(2)
                port.reset_input_buffer()
                shared["raw"] = capture(port, a.out, secrets.randbits(32), seconds=a.seconds,
                                        cs_map=cs_map, on_start=live.started, on_batch=live.batch,
                                        stop_event=stop, serial_error=serial.SerialException,
                                        notify=lambda message: shared.update(message=message))
        except Exception as exc:
            shared["error"] = str(exc)
        finally:
            done.set()

    worker = threading.Thread(target=receive, daemon=True)
    worker.start()
    start = time.monotonic()
    stream = None
    writer = None
    interrupted = False
    use_ansi = sys.stdout.isatty() and not a.plain
    frames = 0
    try:
        if use_ansi:
            print("\033[2J\033[H", end="", flush=True)
        while not done.wait(1. / a.refresh_hz):
            snap = live.snapshot()
            if stream is None and a.out.is_dir():
                stream = (a.out / "mount_angles.csv").open("x", newline="", encoding="utf-8")
                writer = csv.DictWriter(stream, fieldnames=FIELDS)
                writer.writeheader()
            if writer is not None:
                write_snapshot(writer, snap, time.monotonic() - start)
                stream.flush()
            print(("\033[H\033[J" if use_ansi else "\n") +
                  render(snap, a.seconds, a.target_deg, shared["message"]), flush=True)
            frames += 1
    except KeyboardInterrupt:
        interrupted = True
        stop.set()
    finally:
        stop.set()
        worker.join()
        if stream is not None:
            stream.close()
    if not a.out.is_dir():
        raise RuntimeError(shared.get("error", "No capture output directory"))
    raw = shared.get("raw", {})
    error = shared.get("error") or raw.get("error")
    w.write_json(a.out / "mount_live.json", dict(
        schema=SCHEMA, diagnostic_only=True, requested_seconds=a.seconds,
        status="OPERATOR_STOP" if interrupted and error == "cancelled by operator" else
               "COMPLETE" if raw.get("status") == "complete" else "FAILED",
        raw_status=raw.get("status"), raw_error=error, displayed_frames=frames,
        window_s=a.window, refresh_hz=a.refresh_hz, target_deg=a.target_deg,
        layout=layout, calibration_source_sha256=cal["workflow_sha256"],
        offset_snapshot_sha256=cal.get("offset_snapshot_sha256"), cs_gpio=list(cs_map),
        same_physical_nodes_confirmed=a.same_physical_nodes,
        raw_sha256={name: w.sha(a.out / name) for name in ("serial.bin", "samples.csv", "report.json")
                    if (a.out / name).is_file()},
        note="Gravity tilt / fixture guidance only, no initial zero or dynamic angle truth; "
             "gyro uncorrected, stability screening only. Yaw and true mounting accuracy not established."))
    print(f"SAVED: {a.out} | raw={raw.get('status', 'missing')}"
          + (f" | {error}" if error else ""), flush=True)
    return 0 if raw.get("status") == "complete" or (interrupted and error == "cancelled by operator") else 1


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port", default="COM5")
    p.add_argument("--seconds", type=int, default=600)
    p.add_argument("--window", type=float, default=1.5, help="MCU rolling static window, seconds")
    p.add_argument("--refresh-hz", type=float, default=4.)
    p.add_argument("--target-deg", type=float, default=1., help="Operator visual target only")
    p.add_argument("--layout", type=Path, default=DEFAULT_LAYOUT)
    p.add_argument("--accel-cal", type=Path, help="Original PASS workflow; default uses bundled verified offsets")
    add_cs_option(p)
    p.add_argument("--same-physical-nodes", action="store_true", help="Confirm same modules, IDs and mounting for offsets")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--plain", action="store_true", help="Print successive tables without ANSI screen clearing")
    a = p.parse_args()
    try:
        return run(a)
    except (ValueError, OSError, RuntimeError, KeyError) as exc:
        p.exit(1, f"FAIL: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
