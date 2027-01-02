"""Final-harness test runner. Firmware stays a raw recorder; PC gates/MEKF are explicit.

All numbers called PASS are proposed engineering/function gates, not angle/ADC truth.
"""
import argparse
import csv
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import queue
import secrets
import threading
import tempfile
import time

# Small matrix operations on eight EKFs should not start a thread pool per sample.
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

from capture_spi_eight import BAUD, CS, SUPPORTED_CS_MAPS, CSV_FIELDS, Decoder, capture, report_cs_map, add_cs_option, selected_cs_map
from attitude_ekf import AttitudeEKF
from spi8_bias import CONTINUOUS, HOLD, VERIFY, HeldBias, recorded_policy
from attitude_core import advance, up_in_body, to_euler
from curve_geometry import qaxis, qmul, rotate, error_metrics, reconstruct
from pelvis_yaw import NeutralYaw, pelvic_points, relative_heading
from spi8_accel_cal import SixFace, SECONDS as ACCEL_CAL_SECONDS, cue as accel_cue, validated_offsets, calibration_from_workflow
from spi8_read_timing import read_timing
from spi8_shock_preview import ShockPreview
from spi8_time_align import ReadTimeAligner, DELAY_US, MAX_BRACKET_US, MAX_AGE_US

FIT = (5, 65)
MOTION = 130
IDENTITY_SLOT = 12
IDENTITY_START = 5
IDENTITY_SECONDS = IDENTITY_START + 8*IDENTITY_SLOT + 5
POSE_SLOT = 12
DEFAULT_TRANSITION_SECONDS = 5
POSE_MODES = ("angle-x", "angle-y", "shape")
ANGLES = (0, 15, -15, 30, -30, 45, -45)
SHAPES = ("straight", "C", "S", "3D")
DURATIONS = {"harness": 30, "static": 60, "endurance": 600,
             "identity": IDENTITY_SECONDS, "demo": 190, "yaw-demo": 260, "accel-cal": ACCEL_CAL_SECONDS,
             "angle-x": MOTION + len(ANGLES)*POSE_SLOT + 5,
             "angle-y": MOTION + len(ANGLES)*POSE_SLOT + 5,
             "shape": MOTION + len(SHAPES)*POSE_SLOT + 5}
LONG_PROFILE = "rigid_long"
LONG_SECONDS = 240
LONG_HOLDS = (132, 138, 178, 187, 232, 238)
RIGID_HOLDS = (132, 138, 153, 162, 183, 189)


def demo_seconds(meta):
    """Only the named long profile may extend demo. Legacy raw may lack a duration."""
    profile = meta.get("cue_profile")
    if profile not in (None, "flexible", "rigid", LONG_PROFILE):
        raise ValueError("Unknown demo cue profile")
    seconds = LONG_SECONDS if profile == LONG_PROFILE else DURATIONS["demo"]
    if meta.get("requested_seconds", seconds if profile != LONG_PROFILE else None) != seconds:
        raise ValueError("Demo duration differs from cue profile")
    return seconds


COUNTS_PER_G = 8192.
COUNTS_PER_DPS = 65.536


def bundled_calibration():
    """Operational offset snapshot; never substitute synthetic or unverified cal."""
    path=Path(__file__).resolve().parent/"manual_angle_config"/"accel_offset_snapshot.json"
    snapshot=json.loads(path.read_text(encoding="utf-8"))
    digest=snapshot["source_workflow_sha256"]
    if (snapshot.get("schema")!="tung.spi8.manual-angle-calibration-snapshot.v1" or
        not isinstance(digest,str) or len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest)):
        raise ValueError("Invalid stored offset snapshot")
    cal=calibration_from_workflow(snapshot["workflow_summary"],digest)
    cal.update(offset_snapshot_sha256=sha(path),offset_snapshot_schema=snapshot["schema"])
    return cal


def run_seconds(mode, transition_seconds=DEFAULT_TRANSITION_SECONDS):
    """Lengthen only the pose transition; keep seven seconds of static hold."""
    if type(transition_seconds) is not int or not 5 <= transition_seconds <= 50:
        raise ValueError("Pose transition must be an integer from 5 to 50 seconds")
    if mode not in POSE_MODES and transition_seconds != DEFAULT_TRANSITION_SECONDS:
        raise ValueError("Pose transition applies only to angle-x, angle-y or shape")
    count = len(SHAPES) if mode == "shape" else len(ANGLES)
    return DURATIONS[mode] + (count * (transition_seconds-DEFAULT_TRANSITION_SECONDS) if mode in POSE_MODES else 0)


def write_json(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)+"\n",
                          encoding="utf-8")


def sha(path):
    digest=hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda:stream.read(65536),b""):digest.update(chunk)
    return digest.hexdigest()


def transport_gates(report):
    nodes = report["nodes"]
    return dict(
        raw_transport=report["status"] == "complete",
        rate_95_to_105=all(95 <= (n["observed_read_hz"] or 0) <= 105 for n in nodes.values()),
        p95_gap_at_most_15ms=all(n.get("p95_read_gap_ms") is not None and
                                n["p95_read_gap_ms"] <= 15 for n in nodes.values()),
        max_gap_at_most_25ms=all(n["max_read_gap_ms"] is not None and
                                n["max_read_gap_ms"] <= 25 for n in nodes.values()),
        no_zero_sensor_counter_delta=all(n["zero_sensor_counter_deltas"] == 0 for n in nodes.values()))


def cues(mode, t, transition_seconds=DEFAULT_TRANSITION_SECONDS, *, rigid=False, rigid_long=False):
    if mode == "accel-cal":
        return accel_cue(t)
    if mode == "identity":
        if t < IDENTITY_START:
            return "GIỮ YÊN tất cả node; chuẩn bị xoay RIÊNG N0."
        slot = int((t-IDENTITY_START)//IDENTITY_SLOT)
        if slot >= 8:
            return "GIỮ YÊN đến SAVED."
        phase = (t-IDENTITY_START) % IDENTITY_SLOT
        if phase < 3:
            return f"N{slot}: chuẩn bị, giữ yên."
        if phase < 9:
            return f"XOAY RIÊNG N{slot} chậm quanh X/Y, qua lại; 7 node còn lại cố định."
        return f"DỪNG N{slot}, đặt yên; chuẩn bị node kế."
    if mode not in ("demo", "yaw-demo", "shape", "angle-x", "angle-y"):
        return "Giữ yên tất cả node đến SAVED."
    if t < FIT[0]:
        return "Nằm PHẲNG, +Z lên, hướng đã căn N0→N7; giữ yên."
    if t < FIT[1]:
        return "BIAS FIT 60 s — tuyệt đối không chạm."
    if t < VERIFY[1]:
        return "BIAS VERIFY 60 s — tiếp tục giữ yên."
    if t < MOTION:
        return "ĐANG KIỂM BIAS — giữ yên thêm 5 s."
    if mode == "demo" and rigid_long:
        for until, instruction in (
            (140, "Nằm ngang, giữ yên"),
            (170, "DỰNG và tựa chắc tấm"),
            (190, "GIỮ ĐỨNG, không chạm"),
            (220, "HẠ và căn đúng mốc, đúng hướng"),
            (LONG_SECONDS, "GIỮ NGANG, không chỉnh đến SAVED"),
        ):
            if t < until:
                return f"{instruction} · còn {math.ceil(until-t)} s"
        return "Giữ yên đến SAVED."
    if mode == "demo" and rigid:
        if t < 140:
            return "GÁ CỨNG: giữ ngang và yên."
        if t < 150:
            return "GÁ CỨNG: dựng chậm cả gá, không uốn hay kéo dây."
        if t < 165:
            return "GÁ CỨNG: giữ yên gần đứng."
        if t < 180:
            return "GÁ CỨNG: hạ chậm về gá ngang ban đầu."
        return "GÁ CỨNG: giữ ngang và yên đến SAVED."
    if mode == "demo":
        if t < 140:
            return "DEMO: giữ thẳng và yên 10 s."
        if t < 180:
            return "DEMO: uốn chậm thành C, S, rồi 3D; giữ N0 cố định, không xoắn dây."
        return "DEMO: trở về thẳng, giữ yên tới SAVED."
    if mode == "yaw-demo":
        if t < 140:
            return "YAW: giữ dải thẳng trên gá chuẩn, N0 cố định."
        for i, (begin, end) in enumerate(((140, 180), (180, 220), (220, 260)), 1):
            if begin <= t < end:
                if t < end-15:
                    return f"LƯỢT {i}: uốn nhẹ / xoay; giữ N0 ở gá, không kéo dây."
                if t < end-10:
                    return f"LƯỢT {i}: đưa TẤT CẢ node về đúng gá thẳng phẳng ban đầu."
                return f"MỐC {i}: giữ nguyên gá thẳng phẳng đến hết lượt; nhớ số mốc nếu làm đúng."
        return "Giữ yên tới SAVED."
    labels = ANGLES if mode.startswith("angle-") else SHAPES
    slot = transition_seconds + 7
    i = int((t-MOTION)//slot)
    if i >= len(labels):
        return "KẾT THÚC: giữ yên tới SAVED."
    phase = (t-MOTION) % slot
    pose = f"góc {labels[i]}° quanh {mode[-1].upper()}" if mode.startswith("angle-") else f"hình {labels[i]}"
    return f"{'CHUYỂN THẾ' if phase < transition_seconds else 'GIỮ YÊN MỐC'}: {pose}"


def phase_index(mode, t, transition_seconds=DEFAULT_TRANSITION_SECONDS):
    if mode == "identity":
        i = int((t-IDENTITY_START)//IDENTITY_SLOT)
        phase = (t-IDENTITY_START)%IDENTITY_SLOT
        return i if t >= IDENTITY_START and 0 <= i < 8 and 3.5 <= phase < 8.5 else None
    if mode in ("shape", "angle-x", "angle-y"):
        slot = transition_seconds + 7
        i = int((t-MOTION)//slot)
        n = len(SHAPES) if mode == "shape" else len(ANGLES)
        phase = (t-MOTION)%slot
        return i if t >= MOTION and 0 <= i < n and transition_seconds+2 <= phase < transition_seconds+6.5 else None
    return None


def read_layout(path):
    obj = json.loads(Path(path).read_text(encoding="utf-8"))
    d = obj["distances_mm"]
    directions = obj["tangent_sensor_axes"]
    if (obj.get("schema")!="tung.spi8.layout.v1" or len(d) != 7 or any(type(v) not in (int, float) or not math.isfinite(v) or v <= 0 for v in d)
            or len(directions) != 8 or any(v not in ("+X", "-X", "+Y", "-Y") for v in directions)
            or obj.get("flat_alignment_confirmed") is not True):
        raise ValueError("Layout needs 7 measured distances, 8 tangent directions and flat alignment")
    resolution = obj.get("ruler_resolution_mm")
    if type(resolution) not in (int, float) or not 0 < resolution <= 1:
        raise ValueError("Record actual ruler resolution <=1 mm for S11")
    return obj


def make_layout(path):
    if Path(path).exists():
        raise FileExistsError(path)
    print("Đo khoảng dọc dải phẳng từ TÂM chip BMI270 này tới TÂM chip kế; không nhập chiều dài dây.")
    d = [float(input(f"N{i}→N{i+1} (mm): ")) for i in range(7)]
    print("Tất cả module mặt +Z hướng lên. Chỉ rõ trục sensor hướng dọc N0→N7.")
    axes = [input(f"N{i} (+X/-X/+Y/-Y): ").strip().upper() for i in range(8)]
    resolution = float(input("Độ chia nhỏ nhất thực tế của thước (mm): "))
    if input("Đã đo 7 khoảng và có thể đặt/căn dải thẳng, phẳng, đúng hướng? Gõ YES: ") != "YES":
        raise ValueError("Chưa xác nhận mốc vật lý")
    obj = dict(schema="tung.spi8.layout.v1", distances_mm=d, tangent_sensor_axes=axes,
               flat_alignment_confirmed=True, ruler_resolution_mm=resolution)
    # Validate before saving user-declared actual measurements.
    if (any(not math.isfinite(v) or v <= 0 for v in d) or not 0 < resolution <= 1 or
            any(v not in ("+X", "-X", "+Y", "-Y") for v in axes)):
        raise ValueError("Invalid measurements/directions")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    write_json(path, obj)
    print("SAVED:", path)


def static_stats(rows, bias=None, accel_offset=None):
    a = np.asarray(rows, dtype=float)
    if a.ndim != 2 or len(a) < 5700:
        raise ValueError("Insufficient 60 s static samples (need >=5700/node)")
    if a[-1, 0]-a[0, 0] < 59.5 or np.any(np.diff(a[:,0])<=0) or np.max(np.diff(a[:,0]))>.05:
        raise ValueError("Insufficient static time span or gap >50 ms")
    acc, gyr = a[:, 1:4]/COUNTS_PER_G, a[:, 4:7]/COUNTS_PER_DPS
    if accel_offset is not None:
        acc = acc-np.asarray(accel_offset)
    norms = np.linalg.norm(acc, axis=1)
    mean = np.mean(gyr, axis=0)
    resid = mean if bias is None else mean-bias
    # Engineering stillness clues, not a proof of mechanical immobility.
    still = (abs(float(norms.mean())-1) <= .05 and norms.std() <= .01
             and np.max(gyr.std(axis=0)) <= .15
             and np.max(np.linalg.norm(gyr-mean, axis=1)) <= 2.
             and np.max(np.linalg.norm(acc-acc.mean(axis=0), axis=1)) <= .05)
    return dict(count=len(a), span_s=float(a[-1, 0]-a[0, 0]), gyro_mean_dps=mean.tolist(),
                gyro_std_dps=gyr.std(axis=0).tolist(), acc_mean_g=acc.mean(axis=0).tolist(),
                acc_norm_mean_g=float(norms.mean()), acc_norm_std_g=float(norms.std()),
                residual_dps=resid.tolist(), stillness_gate=bool(still),
                residual_gate=None if bias is None else bool(np.max(np.abs(resid)) <= .05))


class LiveNode:
    def __init__(self, bias, direction, accel_offset=None, *, hold_bias=False):
        self.bias = np.asarray(bias)
        self.accel_offset = np.zeros(3) if accel_offset is None else np.asarray(accel_offset)
        self.ekf = HeldBias(HOLD) if hold_bias else AttitudeEKF()
        self.q_sc = qaxis((0, 0, 1), math.radians({"+X":0, "-X":180, "+Y":90, "-Y":-90}[direction]))
        self.q_wb = None
        self.base = None
        self.last = None
        self.last_acc = self.last_gyro = None
        self.q_gyro = None
        self.initial = None

    def update(self, t, axes):
        if any(v in (-32768, 32767) for v in axes):
            raise ValueError("raw saturation")
        return self._step(t, axes)

    def step_for_display(self, t, axes):
        """For a private preview copy only, after strict processing has stopped."""
        if self.last is None:
            raise ValueError("Preview requires an initialized filter")
        return self._step(t, axes)

    def _step(self, t, axes):
        acc = np.asarray(axes[:3])/COUNTS_PER_G-self.accel_offset
        gyro = np.asarray(axes[3:])/COUNTS_PER_DPS-self.bias
        state = self.ekf.update(t, acc, gyro)
        q = state["q"]
        if self.last is None:
            # Fixture declares horizontal tangent alignment. Accelerometer still
            # determines roll/pitch, no zeroing tilt or fitting to later truth.
            tangent = rotate(qmul(q, self.q_sc), (1, 0, 0))
            if acc[2] < .95 or abs(tangent[2]) > math.sin(math.radians(5)):
                raise ValueError("initial fixture not flat +Z-up within pilot tolerance")
            self.q_wb = qaxis((0, 0, 1), -math.atan2(tangent[1], tangent[0]))
            self.base = q.copy()
            self.q_gyro = q.copy()
            self.initial = self.aligned(q)
        else:
            dt = t-self.last
            omega = np.radians((self.last_gyro+gyro)*.5)
            self.q_gyro = advance(self.q_gyro, omega, dt)
            norm = np.linalg.norm(self.last_acc)
            correction = 2*np.cross(self.last_acc/norm, up_in_body(self.base)) if .9 <= norm <= 1.1 else 0
            self.base = advance(self.base, omega+correction, dt)
        self.last = t
        self.last_acc, self.last_gyro = acc, gyro
        return self.aligned(q), self.aligned(self.base), self.aligned(self.q_gyro), state

    def aligned(self, q):
        return qmul(qmul(self.q_wb, q), self.q_sc)


def angle_deg(q):
    # Individual Euler values only; heading change below uses circular difference.
    return to_euler(np.asarray([q]))[0].tolist()


def coverage_gaps(times, start_s, stop_s):
    """Return first, last and worst gaps in seconds for the entire MCU window."""
    if not (math.isfinite(start_s) and math.isfinite(stop_s) and start_s < stop_s):
        raise ValueError("Invalid coverage window")
    if len(times) == 0:
        return None, None, None
    # t_s originates in integer MCU microseconds, with an optional SLERP delay.
    # Compare at that resolution so exactly 150 ms is not rejected by roundoff.
    stamps = np.asarray(times, dtype=float)
    if (stamps.ndim != 1 or not np.isfinite(stamps).all() or stamps[0] < start_s or stamps[-1] >= stop_s
            or np.any(np.diff(stamps) <= 0)):
        raise ValueError("Invalid frame times for coverage")
    ticks = np.rint(stamps * 1e6).astype(np.int64)
    if np.any(np.diff(ticks) <= 0):
        raise ValueError("Frame timestamps must advance at MCU microsecond resolution")
    gaps = np.diff(ticks, prepend=round(start_s * 1e6), append=round(stop_s * 1e6))
    return int(gaps[0])/1e6, int(gaps[-1])/1e6, int(gaps.max())/1e6


def render_intervals(rendered):
    """Host time between distinct GUI updates. No clock sync or latency claim."""
    times = np.asarray(rendered, dtype=float)
    if times.ndim != 1 or not np.isfinite(times).all() or np.any(np.diff(times) < 0):
        raise ValueError("Invalid monotonic GUI timestamps")
    dt_ms = np.diff(times) * 1000
    return dict(
        distinct_render_interval_ms_p95=float(np.percentile(dt_ms, 95)) if dt_ms.size else None,
        distinct_render_interval_ms_max=float(dt_ms.max()) if dt_ms.size else None)


class Analyzer:
    """One epoch. No automatic yaw reset or cross-run bias reuse."""
    def __init__(self, mode, layout, out, snapshot=lambda x: None, skew_us=5000, neutral_returns=(), accel_cal=None, align_time=False,
                 transition_seconds=DEFAULT_TRANSITION_SECONDS, manual_windows=None, duration_override=None, shock_preview=False,
                 hold_bias=False, rigid_long=False):
        if hold_bias and (mode != "demo" or layout is None):
            raise ValueError("--hold-bias-after-verify requires a demo layout")
        self.hold_bias = hold_bias
        self.held_bias_dps = None
        if shock_preview and (mode != "demo" or not align_time or layout is None):
            raise ValueError("Shock preview requires aligned demo")
        self.shock_preview = shock_preview
        self.preview = None
        self.mode, self.layout, self.out = mode, layout, Path(out)
        self.transition_seconds = transition_seconds
        self.duration = run_seconds(mode, transition_seconds)
        if rigid_long:
            if mode != "demo":
                raise ValueError("--rigid-long requires --mode demo")
            self.duration = LONG_SECONDS
        self.manual_windows = manual_windows
        if manual_windows is not None:
            if mode not in ("angle-x", "angle-y") or type(duration_override) is not int or not 180 <= duration_override <= 600:
                raise ValueError("Manual angle windows require angle-x/y and duration 180..600 s")
            self.duration = duration_override
        elif duration_override is not None:
            raise ValueError("Custom duration requires manual windows")
        self.snapshot, self.skew_us = snapshot, skew_us
        if align_time and (layout is None or skew_us != 5000):
            raise ValueError("Time alignment requires layout and cannot be combined with diagnostic skew")
        self.aligner = ReadTimeAligner() if align_time else None
        if neutral_returns and mode != "yaw-demo":
            raise ValueError("neutral-return requires yaw-demo")
        self.yaw = NeutralYaw(neutral_returns)
        self.six_face = SixFace() if mode == "accel-cal" else None
        self.accel_cal = accel_cal
        self.accel_offsets = (validated_offsets(accel_cal["calibration"]) if accel_cal else None)
        self.fit = [[] for _ in CS]
        self.verify = [[] for _ in CS]
        self.identity = [[[] for _ in CS] for _ in CS]
        self.fit_report = self.verify_report = None
        self.filters = None
        self.latest = {}
        self.next_frame = MOTION + (DELAY_US/1e6 if self.aligner else 0)
        self.last_frame = None
        self.frames = 0
        self.valid = 0
        self.frame_times = []
        self.reasons = {}
        self.pose_values = {}
        self.heading_starts, self.heading_ends = {}, {}
        self.error = None
        self.derived = None
        self.curves = None
        self.processed = 0
        self.start = None
        self.frame_spans = []
        self.frame_ages = []
        self.frame_brackets = []
        self.yaw_geometry_rejections = 0

    def open(self):
        if self.layout is not None:
            self.derived = (self.out/"orientation.csv").open("x", newline="", encoding="utf-8")
            self.curves = (self.out/"curve.jsonl").open("x", encoding="utf-8")
            self.writer = csv.writer(self.derived)
            self.writer.writerow(["node", "read_seq", "mcu_read_begin_us", "t_s",
                *[f"{b}_{v}" for b in ("ekf", "baseline", "gyro") for v in ("qw","qx","qy","qz","roll","pitch","yaw")],
                "gravity_update", "gravity_reason", "nis", "innovation_deg", "acc_norm_g"])

    def close(self):
        for f in (self.derived, self.curves):
            if f is not None:
                f.close()

    def begin(self, start):
        self.start = start

    def rows(self, batch):
        if self.error:
            return
        try:
            for row in batch:
                if self.shock_preview and self.preview is None and self.verify_report is not None and (
                        row[3]-self.start >= MOTION*1_000_000 and
                        any(x in (-32768, 32767) for x in row[5:])):
                    self.preview = ShockPreview(self.filters, self.layout["distances_mm"],
                                                self.start, self.snapshot)
                if self.preview is not None:
                    self.preview.add(row)
                else:
                    self.row(row)
                    self.processed += 1
        except (ValueError, ArithmeticError, np.linalg.LinAlgError) as exc:
            self.error = str(exc)
            self.snapshot(dict(status="FAILED", detail=self.error, points_m=[]))
            print("PHÂN TÍCH FAIL:", self.error, "— giữ dữ liệu gốc.", flush=True)

    def row(self, row):
        node, _, seq, us, _, *axes = row
        t = (us-self.start)/1e6
        if self.six_face is not None:
            self.six_face.add(t, node, axes)
            return
        if self.mode == "identity":
            i = phase_index(self.mode, t)
            if i is not None:
                self.identity[i][node].append(np.asarray(axes[3:])/COUNTS_PER_DPS)
            return
        if self.layout is None:
            return
        if FIT[0] <= t < FIT[1]:
            self.fit[node].append([t,*axes])
        if t < VERIFY[0]:
            return
        if self.filters is None:
            self.fit_report = [static_stats(r, accel_offset=None if self.accel_offsets is None else self.accel_offsets[i])
                               for i,r in enumerate(self.fit)]
            if not all(r["stillness_gate"] for r in self.fit_report):
                raise ValueError("BIAS FIT stillness failed")
            self.filters = [LiveNode(r["gyro_mean_dps"], axis, None if self.accel_offsets is None else self.accel_offsets[i],
                                     hold_bias=self.hold_bias)
                            for i,(r, axis) in enumerate(zip(self.fit_report, self.layout["tangent_sensor_axes"]))]
        if t < VERIFY[1]:
            self.verify[node].append([t,*axes])
        elif self.verify_report is None:
            self.verify_report = [static_stats(r, np.asarray(f.bias), f.accel_offset) for r,f in zip(self.verify,self.filters)]
            if not all(r["stillness_gate"] and r["residual_gate"] for r in self.verify_report):
                raise ValueError("BIAS VERIFY failed: inspect per-node residual/stillness")
            if self.hold_bias:
                # No post-VERIFY sample reaches any filter until all 8 pass.
                self.held_bias_dps = [np.degrees(f.ekf.bias_rad_s).tolist() for f in self.filters]
                print("BIAS VERIFY: PASS 8/8. Đã giữ bias dư MEKF. Tiếp tục giữ yên.", flush=True)
            else:
                print("BIAS VERIFY: PASS 8/8. Giữ yên đến khi báo chuyển thế.", flush=True)
        ekf, baseline, gyro, state = self.filters[node].update(t, axes)
        ea, ba, ga = map(angle_deg,(ekf,baseline,gyro))
        self.writer.writerow([node,seq,us,t,*ekf,*ea,*baseline,*ba,*gyro,*ga,
                              int(state["accel_update_accepted"]),state["accel_update_reason"],
                              state["nis"], state["innovation_deg"], state["acc_norm_g"]])
        self.latest[node] = (us,ekf,baseline,ea,ba)
        if self.aligner:
            self.aligner.add(node,us,ekf,baseline)
        if t < MOTION:
            if t < VERIFY[1]:
                self.heading_starts.setdefault(node, ea[2])
                self.heading_ends[node] = ea[2]
            return
        # Raw mode preserves the original 5 ms rejection. Aligned mode instead
        # estimates both orientations on the same delayed read-time axis.
        times = [v[0] for v in self.latest.values()]
        spread = max(times)-min(times)
        if t < self.next_frame:
            return
        if not self.aligner and spread > self.skew_us and t < self.next_frame+.025:
            return
        self.next_frame = t+.025
        aligned = self.aligner.at(us) if self.aligner else None
        if self.aligner:
            status = "OK" if aligned is not None else "ALIGNMENT_BRACKET_OR_AGE"
            frame_t = (us-DELAY_US-self.start)/1e6
        else:
            status = "OK" if len(times)==8 and spread <= self.skew_us and us-min(times)<=50000 else "READ_SKEW_OR_AGE"
            frame_t = t
        age = aligned["max_source_age_us"] if aligned else us-min(times)
        result = dict(t_s=frame_t, t_eval_us=us, frame_seq=self.frames, read_span_us=spread,
                      max_age_us=age, status=status, points_m=[], baseline_points_m=[],
                      pelvis_points_m=[], pelvis_baseline_points_m=[], yaw_corrected_points_m=[])
        if self.aligner:
            result["time_alignment"] = dict(method="read_time_slerp",
                target_us=us-DELAY_US, delay_us=DELAY_US,
                bounds_us=aligned["bounds_us"] if aligned else None,
                max_bracket_us=aligned["max_bracket_us"] if aligned else None)
        if status == "OK":
            try:
                qs = aligned["qs"] if aligned else [self.latest[i][1] for i in range(8)]
                baselines = aligned["baselines"] if aligned else [self.latest[i][2] for i in range(8)]
                for field, orientations in (("points_m",qs),("baseline_points_m",baselines)):
                    nodes = [dict(node_id=i,valid=True,q_ws=orientations[i],q_sc=(1,0,0,0)) for i in range(8)]
                    result[field] = reconstruct(nodes,[d/1000 for d in self.layout["distances_mm"]])["points_m"]
                if self.mode in ("demo", "yaw-demo"):
                    distances = [d/1000 for d in self.layout["distances_mm"]]
                    result["pelvis_points_m"] = pelvic_points(qs, distances)
                    result["pelvis_baseline_points_m"] = pelvic_points(baselines, distances)
                    if self.mode == "yaw-demo":
                        self.yaw.step(frame_t, qs, [f.last_acc for f in self.filters],
                                      [f.last_gyro for f in self.filters])
                        corrected = self.yaw.corrected(qs)
                        # A rejected corrected geometry must not erase the raw comparison.
                        try:
                            result["yaw_corrected_points_m"] = pelvic_points(corrected, distances)
                        except ValueError:
                            result["yaw_corrected_points_m"] = []
                            self.yaw_geometry_rejections += 1
                        result["yaw_offsets_deg"] = list(map(math.degrees, self.yaw.offsets))
                        result["relative_heading_deg"] = [None if h is None else math.degrees(h)
                                                           for h in relative_heading(qs)]
                        result["yaw_corrected_relative_heading_deg"] = [
                            None if h is None else math.degrees(h) for h in relative_heading(corrected)]
            except ValueError:
                result.update(status="GEOMETRY_REJECTED", points_m=[], baseline_points_m=[],
                              pelvis_points_m=[], pelvis_baseline_points_m=[], yaw_corrected_points_m=[])
        if result["status"] == "OK":
            self.valid += 1
            self.frame_times.append(frame_t)
            self.frame_spans.append(spread)
            self.frame_ages.append(age)
            if aligned:
                self.frame_brackets.append(aligned["max_bracket_us"])
            i = (phase_index(self.mode,frame_t,self.transition_seconds)
                 if self.manual_windows is None else
                 next((j for j,w in enumerate(self.manual_windows) if w["start_s"] <= frame_t < w["end_s"]),None))
            if i is not None:
                self.pose_values.setdefault(i,[]).append(dict(
                    points_m=result["points_m"], baseline_points_m=result["baseline_points_m"],
                    ekf_angles=[angle_deg(q) for q in qs],
                    baseline_angles=[angle_deg(q) for q in baselines]))
        else:
            self.yaw.reject()
            self.reasons[result["status"]] = self.reasons.get(result["status"],0)+1
        self.frames += 1
        self.curves.write(json.dumps(result,allow_nan=False)+"\n")
        self.snapshot(result)

    def report(self):
        if self.six_face is not None:
            cal=self.six_face.report()
            return dict(accel_calibration=cal, gates={"accel_six_face_8":cal["all_nodes_pass"],
                                                     "calibration_processing_complete":self.error is None})
        if self.mode == "identity":
            checks = []
            for i, measurements in enumerate(self.identity):
                rms = [float(np.sqrt(np.mean(np.sum(np.asarray(a)**2,axis=1)))) if len(a)>=450 else None
                       for a in measurements]
                peak = [float(np.max(np.linalg.norm(a,axis=1))) if len(a)>=450 else None for a in measurements]
                others = [rms[j] for j in range(8) if j!=i]
                passed = (all(x is not None for x in rms) and rms[i]>=5 and peak[i]>=15 and
                          max(others)<=3 and rms[i]>=3*max(others))
                checks.append(dict(target=i, rms_dps=rms, peak_dps=peak, pass_gate=bool(passed)))
            return dict(identity=checks, gates={"isolated_motion_8":all(c["pass_gate"] for c in checks)})
        if self.layout is None:
            return dict(gates={})
        drift = {f"N{i}":abs((self.heading_ends[i]-self.heading_starts[i]+180)%360-180)
                 for i in self.heading_ends if i in self.heading_starts}
        n_times = len(self.frame_times)
        span = self.frame_times[-1]-self.frame_times[0] if n_times > 1 else 0
        rate = (n_times-1)/span if span else 0
        # Include rejected intervals and the beginning/end of demo; rate alone
        # cannot hide outages. p95 latency is NOT measured here.
        duration = self.duration-MOTION
        coverage_rate = self.valid/duration
        head_gap, tail_gap, worst_gap = coverage_gaps(self.frame_times, MOTION, self.duration)
        gates = dict(
            filter_completed=self.error is None and self.preview is None and self.verify_report is not None,
            bias_fit_8=bool(self.fit_report and all(r["stillness_gate"] for r in self.fit_report)),
            bias_verify_8=bool(self.verify_report and all(r["stillness_gate"] and r["residual_gate"] for r in self.verify_report)),
            heading_drift_60s=len(drift)==8 and all(v<=3 for v in drift.values()),
            output_20hz=(self.valid == len(self.frame_times) and self.valid >= 2
                         and coverage_rate >= 20 and worst_gap is not None and worst_gap <= .15))
        raw_group_gate=self.valid>0 and all(v<=5000 for v in self.frame_spans) and all(v<=50000 for v in self.frame_ages)
        if self.aligner:
            gates["aligned_brackets_valid"]=(self.valid>0 and len(self.frame_brackets)==self.valid and
                all(v<=MAX_BRACKET_US for v in self.frame_brackets) and all(v<=MAX_AGE_US for v in self.frame_ages))
        else:
            gates.update(valid_group_limits=raw_group_gate,strict_skew=self.skew_us==5000)
        if self.hold_bias:
            gates["residual_bias_held"] = bool(self.held_bias_dps is not None and
                len(self.held_bias_dps) == len(self.filters) == 8 and
                all(f.ekf.held and np.array_equal(saved, np.degrees(f.ekf.bias_rad_s))
                    for f, saved in zip(self.filters, self.held_bias_dps)))
        poses={}
        for i, values in self.pose_values.items():
            # Preserve average static poses for independent reference scoring.
            poses[str(i)] = dict(count=len(values),
                **{k:np.mean([v[k] for v in values],axis=0).tolist() for k in values[0]})
        if self.mode in ("angle-x","angle-y","shape"):
            n=(len(self.manual_windows) if self.manual_windows is not None else
               len(SHAPES) if self.mode=="shape" else len(ANGLES))
            gates["pose_windows_present"]=n>0 and all(poses.get(str(i),{}).get("count",0)>=80 for i in range(n))
        if self.mode == "yaw-demo" and self.yaw.confirmed:
            gates["confirmed_neutral_updates_applied"] = self.yaw.confirmed == self.yaw.events.keys()
            gates["corrected_geometry_valid"] = self.valid > 0 and self.yaw_geometry_rejections == 0
        return dict(gates=gates,error=self.error or ("raw saturation" if self.preview else None),
                    **({"shock_preview": self.preview.report()} if self.preview else {}),
                    fit=self.fit_report,verify=self.verify_report,
                    **(dict(held_residual_bias_dps=self.held_bias_dps,
                            hold_from_s=VERIFY[1]) if self.hold_bias else {}),
                    **({"yaw": dict(self.yaw.report(), corrected_geometry_rejections=self.yaw_geometry_rejections)}
                       if self.mode == "yaw-demo" else {}),
                    heading_endpoint_drift_deg=drift,valid_frames=self.valid,frames=self.frames,
                    valid_rate_hz=rate,valid_per_requested_demo_second=coverage_rate,
                    first_valid_frame_gap_s=head_gap,last_valid_frame_gap_s=tail_gap,
                    max_valid_frame_gap_s=worst_gap,frame_gap_includes_edges=True,
                    rejected=reasons_json(self.reasons),poses=poses,
                    max_valid_read_span_us=max(self.frame_spans,default=None),
                    time_alignment=(dict(method="read_time_slerp",delay_us=DELAY_US,
                        max_allowed_bracket_us=MAX_BRACKET_US,
                        max_valid_bracket_us=max(self.frame_brackets,default=None),
                        max_valid_source_age_us=max(self.frame_ages,default=None),
                        raw_group_5ms_met=raw_group_gate,
                        note="Aligned estimates only; raw read spread unchanged, ADC time/sync unknown.")
                        if self.aligner else None),
                    note="Heading is relative to declared fixture; no absolute yaw/ADC synchronization, no latency measurement.")

def reasons_json(reasons):
    return dict(reasons)


def reference_score(path, reference, out):
    summary=json.loads(Path(path).read_text(encoding="utf-8"))
    ref=json.loads(Path(reference).read_text(encoding="utf-8"))
    if summary.get("manual_angle_schema"):
        raise ValueError("Manual angle pilot must use spi8_angle_manual.py replay, not fixed-angle reference score")
    if summary.get("status")!="PASS" or summary["mode"] not in ("angle-x","angle-y","shape"):
        raise ValueError("Need a passed pose acquisition; independent reference is still required")
    if not ref.get("reference_description") or not ref.get("independent_reference_confirmed"):
        raise ValueError("Describe actual independent reference and confirm independent measurement")
    poses=summary["analysis"]["poses"]
    mode=summary["mode"]
    results=[]
    if mode.startswith("angle"):
        u=ref["uncertainty_deg"]
        values=ref["angles_deg"]
        if len(values)!=7 or not math.isfinite(u) or u<0 or not all(math.isfinite(v) for v in values):
            raise ValueError("Need seven independently measured angles and finite nonnegative uncertainty")
        axis=0 if mode=="angle-x" else 1
        for i,v in enumerate(values):
            pose=poses[str(i)]
            results.append(dict(pose=i,reference_deg=v,
                ekf_errors_deg=[(a[axis]-v+180)%360-180 for a in pose["ekf_angles"]],
                baseline_errors_deg=[(a[axis]-v+180)%360-180 for a in pose["baseline_angles"]]))
        metrics={}
        for name in ("ekf","baseline"):
            e=np.asarray([r[name+"_errors_deg"] for r in results])
            metrics[name]=dict(rmse_deg=float(np.sqrt(np.mean(e**2))),max_abs_deg=float(np.max(np.abs(e))))
        ok=u<=.5 and metrics["ekf"]["rmse_deg"]<=2 and metrics["ekf"]["max_abs_deg"]<=5
    else:
        u=ref["uncertainty_mm"]
        if not math.isfinite(u) or u<0: raise ValueError("Reference uncertainty must be finite and nonnegative")
        for i,name in enumerate(SHAPES[:3]):
            truth=np.asarray(ref["points_mm"][name],dtype=float)/1000
            if truth.shape!=(8,3) or not np.isfinite(truth).all() or np.linalg.norm(truth[0])>1e-9:
                raise ValueError("8 measured points in declared world frame; N0=(0,0,0)")
            pose=poses[str(i)]
            results.append(dict(pose=name,ekf=error_metrics(pose["points_m"],truth),
                                baseline=error_metrics(pose["baseline_points_m"],truth)))
        metrics={}
        ok=u<=5 and all(r["ekf"]["node_rmse_mm"]<=25 for r in results)
    result=dict(status="PASS" if ok else "FAIL", mode=mode, reference=ref, results=results, metrics=metrics,
                workflow_sha256=sha(path),source_hashes=summary.get("raw_sha256",summary.get("source_sha256")),
                note="One trial only. S09/S12 require >=3 independently remounted trials; no best fit, 3D qualitative.")
    if Path(out).exists():raise FileExistsError(out)
    write_json(out,result)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return int(not ok)


class RecordedPort:
    """Read-only captured byte stream, used to re-run the exact transport decoder."""
    def __init__(self, stream):
        self.stream=stream
        self.elapsed=0.
    def write(self,data):return len(data)
    @property
    def in_waiting(self):return 4096
    def read(self,size):
        result=self.stream.read(size)
        self.elapsed+=.00001 if result else .2
        return result
    def clock(self):return self.elapsed


def reports_match(decoded, original):
    # Python 3.12 changed float summation; old Windows Python may differ
    # in the mean of accelerometer norms by a few ulps. Raw bytes, CSV,
    # all discrete fields, timing, counters, and verdicts remain exact.
    a,b=copy.deepcopy(decoded),copy.deepcopy(original)
    if set(a.get("nodes",{})) != set(b.get("nodes",{})):
        return False
    for key in a.get("nodes",{}):
        if "mean_accel_norm_g" not in a["nodes"][key] or "mean_accel_norm_g" not in b["nodes"][key]:
            return False
        x=a["nodes"][key].get("mean_accel_norm_g")
        y=b["nodes"][key].get("mean_accel_norm_g")
        if x is None or y is None:
            if x != y:return False
        elif (type(x) not in (int,float) or type(y) not in (int,float)
              or not math.isclose(x,y,rel_tol=0.,abs_tol=1e-12)):
            return False
        a["nodes"][key]["mean_accel_norm_g"]=b["nodes"][key]["mean_accel_norm_g"]=None
    return a==b


def audit_source(path, mode, layout, transition_seconds=DEFAULT_TRANSITION_SECONDS, manual_seconds=None):
    report=json.loads((path/"report.json").read_text(encoding="utf-8"))
    meta=json.loads((path/"workflow.json").read_text(encoding="utf-8"))
    seconds=run_seconds(mode,transition_seconds)
    if mode == "demo":
        seconds = demo_seconds(meta)
    manual=meta.get("manual_angle_schema")=="tung.spi8.manual-angle.v1"
    if manual != (manual_seconds is not None):
        raise ValueError("Use the matching fixed/manual pose replay")
    if manual:
        if mode not in ("angle-x","angle-y") or type(manual_seconds) is not int or not 180 <= manual_seconds <= 600:
            raise ValueError("Invalid manual angle duration")
        if meta.get("requested_seconds") != manual_seconds:
            raise ValueError("Manual angle duration mismatch")
        seconds=manual_seconds
    if (report["status"]!="complete" or report.get("requested_seconds")!=seconds
            or meta.get("mode")!=mode or meta.get("layout")!=layout
            or meta.get("pose_transition_seconds", DEFAULT_TRANSITION_SECONDS)!=transition_seconds):
        raise ValueError("Source mode/duration/layout mismatch or incomplete transport")
    cs_map=report_cs_map(report)
    if tuple(meta.get("cs_gpio", CS))!=cs_map:
        raise ValueError("Source CS map mismatch")
    for f,digest in meta["raw_sha256"].items():
        if f not in ("serial.bin","samples.csv","report.json") or sha(path/f)!=digest:
            raise ValueError("Raw source changed: "+f)
    if set(meta["raw_sha256"]) != {"serial.bin","samples.csv","report.json"}:
        raise ValueError("Need all three source hashes")
    with (path/"serial.bin").open("rb") as raw:
        decoder=Decoder()
        first=None
        while first is None:
            chunk=raw.read(4096)
            if not chunk:raise ValueError("Missing START in recorded bytes")
            first=next(decoder.feed(chunk),None)
        if first[0]!=1:raise ValueError("Missing first START")
        raw.seek(0)
        port=RecordedPort(raw)
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/"decoded"
            checked=capture(port,dest,first[1],clock=port.clock,notify=lambda _:None,
                            profile=report["profiling_requested"],seconds=seconds,cs_map=cs_map)
            if (checked["status"]!="complete" or not reports_match(checked,report) or
                    sha(dest/"serial.bin")!=sha(path/"serial.bin") or
                    sha(dest/"samples.csv")!=sha(path/"samples.csv")):
                raise ValueError("Binary/CSV/report do not match on replay")
    return report


def replay_rows(path, analyzer):
    report=audit_source(path,analyzer.mode,analyzer.layout,analyzer.transition_seconds,
                        manual_seconds=analyzer.duration if analyzer.manual_windows is not None else None)
    if report["requested_seconds"] != analyzer.duration:
        raise ValueError("Replay timeline differs from source")
    cs_map=report_cs_map(report)
    analyzer.begin(report["start_mcu_us"])
    counts=[0]*8
    last=None
    with (path/"samples.csv").open(newline="",encoding="utf-8") as f:
        reader=csv.DictReader(f)
        if tuple(reader.fieldnames)!=CSV_FIELDS:raise ValueError("CSV schema mismatch")
        batch=[]
        for row in reader:
            r=tuple(int(row[k]) for k in CSV_FIELDS)
            n,cs,seq,us,*_=r
            if (not 0<=n<8 or cs!=cs_map[n] or seq!=counts[n]+1 or
                not analyzer.start<=us<analyzer.start+analyzer.duration*1e6 or
                (last is not None and us<last)):
                raise ValueError("CSV identity/sequence/clock mismatch")
            counts[n]+=1
            last=us
            batch.append(r)
            if len(batch)>=16:analyzer.rows(batch);batch=[]
        if batch:analyzer.rows(batch)
    if counts != report["run_end"]["counts"]:raise ValueError("CSV count mismatch")
    return report


def finalize(mode,out,raw,analyzer,extra):
    analysis=analyzer.report()
    source=Path(extra.get("source",out))
    if (source/"samples.csv").exists():
        analysis["read_timing"]=read_timing(source/"samples.csv",raw)
    gates={**transport_gates(raw),**analysis["gates"]}
    if "processing_error" in extra:
        gates["processing_complete"]=extra["processing_error"] is None
    if extra.get("live"):
        gates["gui_distinct_rendered_20hz"]=extra["gui"]["rendered_per_demo_second"]>=20
    if "expected_rows" in extra:
        gates["all_rows_processed"]=analyzer.processed==extra["expected_rows"]
    status="PASS" if all(gates.values()) else "FAIL"
    result=dict(mode=mode,status=status,gates=gates,analysis=analysis,**extra,
        raw_status=raw["status"],raw_error=raw.get("error"),run_end=raw.get("run_end"),
        note="Local gates only; no independent angle/shape truth or completed system acceptance.",
        requested_seconds=analyzer.duration)
    if mode == "demo":
        result["bias_policy"] = HOLD if analyzer.hold_bias else CONTINUOUS
        # Files are closed before finalize. Hash them outside the acquisition loop.
        result["derived_sha256"] = {name: sha(Path(out)/name)
                                    for name in ("orientation.csv", "curve.jsonl")
                                    if (Path(out)/name).is_file()}
    if mode in POSE_MODES:
        result["pose_transition_seconds"]=analyzer.transition_seconds
    write_json(Path(out)/"workflow.json",result)
    print("\n"+json.dumps({k:result[k] for k in ("status","gates","raw_error","run_end")},ensure_ascii=False,indent=2))
    print("SAVED:",Path(out)/"workflow.json",status,flush=True)
    return result


def diagnose(path):
    path=Path(path)
    w=json.loads((path/"workflow.json").read_text(encoding="utf-8")) if (path/"workflow.json").exists() else {}
    raw=json.loads((path/"report.json").read_text(encoding="utf-8")) if (path/"report.json").exists() else {}
    print("TRẠNG THÁI:",w.get("status",raw.get("status","missing")))
    print("Gates FAIL:",[k for k,v in {**raw.get("gates",{}),**w.get("gates",{})}.items() if not v])
    end=raw.get("run_end") or {}
    error=raw.get("error") or w.get("error") or ""
    reason=end.get("reason")
    node=end.get("node")
    if node is not None:print(f"Node liên quan N{node}, CS GPIO{report_cs_map(raw)[node]}")
    if not raw or "START" in error or "config mismatch" in error:
        print("Kiểm COM5, đóng Monitor; nạp đúng esp32s3_spi_eight_session nếu >30 s.")
    if reason in ("init_failed","readback_failed","status_error","data_error","no_data"):
        print("Tắt USB trước khi chỉnh dây. Kiểm VCC/GND, CS node lỗi, MISO/MOSI/SCK. Dùng PROBE,ALL ở firmware PAIR để khoanh vùng.")
    if "CRC" in error or "sequence" in error or reason=="tx_error":
        print("Kiểm cáp USB/UART, giữ baud 250000 và TX buffer 2048; đóng phần mềm tranh COM; thử lại baseline 30 s.")
    if reason=="count_limit":print("Counter 16 bit đạt giới hạn: run dài FAIL; không tự wrap hoặc tăng ngưỡng.")
    if "2 s" in error:print("Mất luồng dữ liệu: dừng an toàn ở PC, thử cáp/nguồn/reset; raw giữ nguyên.")
    if w.get("analysis",{}).get("error"):print("Phân tích:",w["analysis"]["error"])
    if raw.get("gates",{}).get("no_saturated_rows") is False:
        print("Bão hòa cảm biến:", {n: v["saturated_rows"] for n,v in raw["nodes"].items() if v["saturated_rows"]})
        for event in w.get("analysis",{}).get("shock_preview",{}).get("events",[]):
            print(f'{event["start_s"]:.3f}–{event["end_s"]:.3f} s',event["axes_by_node"])
        print("Đỡ dải và hạ chậm. Đo lại khi cần kết quả định lượng.")
    if w.get("processing_error"):print("PC:",w["processing_error"])
    gates=w.get("gates",{})
    if gates.get("bias_fit_8") is False or gates.get("bias_verify_8") is False:
        print("Kiểm residual và stillness từng node; để yên xuyên suốt hai cửa sổ, không tái fit đoạn VERIFY.")
    if gates.get("isolated_motion_8") is False:print("Kiểm đúng module/nhãn và giữ 7 node không di chuyển, nới neo dây nếu kéo node khác.")
    if gates.get("output_20hz") is False or gates.get("valid_group_limits") is False or gates.get("aligned_brackets_valid") is False:
        print("Xem read_span/tần số nhóm. Replay --align-time để căn quaternion về mốc chung; không chứng minh raw 5 ms/ADC sync.")
    if raw.get("status")=="complete" and w.get("mode") in ("demo","yaw-demo","shape","angle-x","angle-y"):
        print("Nếu lỗi GUI/PC: replay từ bộ raw này, không cần đo lại khi raw/pha thao tác đã hợp lệ.")
    print("Giữ thư mục gốc. Xem Tung/Tung_17_Debug_va_backup_SPI8.md; không ghi đè lần FAIL.")


def make_reference(mode,path):
    if path.exists():raise FileExistsError(path)
    desc=input("Mốc ngoài thực tế (thước/khuôn, cách đo, cách giữ gốc N0): ").strip()
    if not desc:raise ValueError("Need independent reference description")
    obj=dict(independent_reference_confirmed=True,reference_description=desc)
    if mode.startswith("angle-"):
        obj["uncertainty_deg"]=float(input("Bất định góc tham chiếu (độ), tính từ dụng cụ/mốc: "))
        obj["angles_deg"]=[float(input(f"Mốc độc lập ở lượt {v:+}° danh nghĩa (độ): ")) for v in ANGLES]
    else:
        obj["uncertainty_mm"]=float(input("Bất định đo tọa độ mốc (mm): "))
        points={}
        for name in SHAPES[:3]:
            print(name,"— đặt gốc N0, +X và +Y theo hệ lúc căn phẳng; nhập tọa độ độc lập mm.")
            p=[[0.,0.,0.]]
            for i in range(1,8):
                v=[float(x) for x in input(f"N{i} (x y z): ").split()]
                if len(v)!=3:raise ValueError("Need exactly x y z")
                p.append(v)
            points[name]=p
        obj["points_mm"]=points
    if input("Các mốc trên lấy từ dụng cụ/hình mẫu độc lập, không lấy từ đồ thị IMU? YES: ")!="YES":
        raise ValueError("Reference must be independently measured")
    path.parent.mkdir(parents=True,exist_ok=True)
    write_json(path,obj)
    print("SAVED:",path)


def verdict_bundle(paths,out):
    """Summarize repeatability and independent scoring; no implicit full acceptance."""
    if out.exists():raise FileExistsError(out)
    grouped={}
    unique=set()
    for p in paths:
        entry=json.loads(p.read_text(encoding="utf-8"))
        if entry.get("manual_angle_schema") or entry.get("sample_origin")=="SYNTHETIC_ONLY":
            raise ValueError("Manual angle pilot or synthetic fixture cannot count in fixed-mode acceptance summary")
        # Source hash is actual bytes, not a renamed folder.
        hashes=entry.get("raw_sha256") or entry.get("source_sha256") or entry.get("source_hashes")
        if not hashes or "serial.bin" not in hashes:raise ValueError(f"{p}: missing raw source hash")
        key=(entry["mode"],"reference" if "reference" in entry else "workflow",hashes["serial.bin"])
        if key in unique:raise ValueError("Duplicate raw capture cannot count as a new trial")
        unique.add(key)
        grouped.setdefault(key[:2],[]).append(dict(path=str(p),status=entry["status"],serial_sha256=key[2]))
    rows=[dict(mode=k[0],type=k[1],trials=v,pass_count=sum(e["status"]=="PASS" for e in v))
          for k,v in grouped.items()]
    write_json(out,dict(results=rows, note="Need separate physical remount/restart confirmation, voltage, external uncertainty and latency. Counts alone are not final acceptance."))
    print(json.dumps(rows,ensure_ascii=False,indent=2))
    print("SAVED:",out)


def view_html(source,out):
    if out.exists():raise FileExistsError(out)
    frames=[json.loads(line) for line in (source/"curve.jsonl").read_text(encoding="utf-8").splitlines() if line]
    if not frames:raise ValueError("No curve frames")
    summary=json.loads((source/"workflow.json").read_text(encoding="utf-8"))
    length=sum(summary["layout"]["distances_mm"])/1000
    template=(Path(__file__).parent/"templates/spi8_replay.html").read_text(encoding="utf-8")
    pelvis = summary["mode"] in ("demo", "yaw-demo") and any(f.get("pelvis_points_m") for f in frames)
    corrected = (summary["mode"] == "yaw-demo" and
                 bool(summary.get("analysis", {}).get("yaw", {}).get("confirmed_slots")))
    if pelvis:
        for f in frames:
            f["baseline_points_m"] = f.get("pelvis_points_m" if corrected else "pelvis_baseline_points_m", [])
            f["points_m"] = f.get("yaw_corrected_points_m" if corrected else "pelvis_points_m", [])
    payload=json.dumps(dict(frames=frames,length=length,status=summary["status"],
        pelvis=pelvis, corrected=corrected, held=recorded_policy(summary)==HOLD),ensure_ascii=False,allow_nan=False).replace("<","\\u003c")
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(template.replace("/*__DATA__*/",payload),encoding="utf-8")
    print("SAVED:",out)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="cmd",required=True)
    l=sub.add_parser("layout");l.add_argument("--out",required=True,type=Path)
    for cmd in ("run","replay"):
        p=sub.add_parser(cmd)
        p.add_argument("--mode",choices=DURATIONS,required=True)
        p.add_argument("--out",type=Path,required=True)
        p.add_argument("--layout",type=Path)
        p.add_argument("--accel-cal",type=Path,help="Passed accel-cal workflow.json from the same physical nodes")
        p.add_argument("--diagnostic-skew",action="store_true",help="10 ms diagnostic only; strict gate fails")
        p.add_argument("--align-time",action="store_true",help="Causal SLERP to common delayed read time, separate from raw 5 ms gate")
        p.add_argument("--hold-bias-after-verify", action="store_true",
                       help="Experimental demo: hold MEKF residual bias once all 8 VERIFY gates pass. Replay inherits the source policy.")
        p.add_argument("--transition-seconds", type=int, help="Angle/shape transition time 5..50 s (default 5; replay inherits source)")
        if cmd=="run":
            p.add_argument("--port",default="COM5")
            p.add_argument("--record-only",action="store_true",help="Record raw now; analyze later by replay")
            p.add_argument("--no-gui",action="store_true")
            p.add_argument("--rigid-long", action="store_true", help="240 s rigid demo with two 30 s moves and two 20 s holds")
            p.add_argument("--rigid-cues", action="store_true", help="Demo only: show rigid-fixture cues on the same 190 s timeline")
            p.add_argument("--shock-preview", action="store_true",
                           help="Aligned fast demo: damp live view and resume preview only after clipping; QC still fails")
            p.add_argument("--fast-gui",action="store_true",help="Optional lightweight interactive Tk 3D projection (demo/yaw-demo)")
            p.add_argument("--bundled-accel-cal",action="store_true",help="Explicitly reuse the verified bundled offset snapshot for the same physical modules and layout")
            add_cs_option(p)
            p.add_argument("--same-physical-nodes",action="store_true",help="Confirm only N0 CS wire moved; same modules, IDs, mounting for stored calibration")
        else:
            p.add_argument("--source",required=True,type=Path)
            p.add_argument("--neutral-return", type=int, choices=(1,2,3), action="append", default=[],
                           help="Confirm actual return to same flat straight fixture; yaw-demo replay only")
    p=sub.add_parser("score")
    p.add_argument("--workflow",required=True,type=Path)
    p.add_argument("--reference",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path)
    p=sub.add_parser("diagnose");p.add_argument("--source",required=True,type=Path)
    p=sub.add_parser("reference");p.add_argument("--mode",choices=("angle-x","angle-y","shape"),required=True);p.add_argument("--out",required=True,type=Path)
    p=sub.add_parser("summary");p.add_argument("--inputs",nargs="+",required=True,type=Path);p.add_argument("--out",required=True,type=Path)
    p=sub.add_parser("view");p.add_argument("--source",required=True,type=Path);p.add_argument("--out",required=True,type=Path)
    a=parser.parse_args()
    try:
        if a.cmd=="diagnose":diagnose(a.source);return 0
        if a.cmd=="reference":make_reference(a.mode,a.out);return 0
        if a.cmd=="summary":verdict_bundle(a.inputs,a.out);return 0
        if a.cmd=="view":view_html(a.source,a.out);return 0
        if a.cmd=="layout":make_layout(a.out);return 0
        if a.cmd=="score":return reference_score(a.workflow,a.reference,a.out)
        needs_layout=a.mode in ("demo","yaw-demo","shape","angle-x","angle-y")
        if needs_layout and not a.layout:raise ValueError("--layout is required for this mode")
        layout=read_layout(a.layout) if needs_layout else None
        if a.align_time and (not needs_layout or a.diagnostic_skew):
            raise ValueError("--align-time requires orientation mode and excludes --diagnostic-skew")
        if a.accel_cal and not needs_layout:
            raise ValueError("--accel-cal applies to orientation modes only")
        if a.hold_bias_after_verify and (a.mode != "demo" or getattr(a, "record_only", False)):
            raise ValueError("--hold-bias-after-verify requires processed --mode demo")
        if a.cmd == "run" and a.rigid_long:
            if a.mode != "demo":
                raise ValueError("--rigid-long requires --mode demo")
            a.rigid_cues = True
        if a.cmd=="run" and a.rigid_cues and a.mode!="demo":
            raise ValueError("--rigid-cues requires --mode demo")
        if a.cmd=="run" and a.shock_preview and (a.mode!="demo" or not a.fast_gui or not a.align_time):
            raise ValueError("--shock-preview requires run --mode demo --fast-gui --align-time")
        if a.cmd=="run" and a.fast_gui and (a.no_gui or a.record_only or a.mode not in ("demo","yaw-demo")):
            raise ValueError("--fast-gui requires live demo or yaw-demo")
        if a.cmd=="run" and a.bundled_accel_cal and (a.accel_cal or not needs_layout or not layout):
            raise ValueError("--bundled-accel-cal requires orientation mode and excludes --accel-cal")
        cal=(calibration_from_workflow(json.loads(a.accel_cal.read_text(encoding="utf-8")),sha(a.accel_cal))
             if a.accel_cal else None)
        if a.cmd=="run" and a.bundled_accel_cal:
            cal=bundled_calibration()
        a.cs_map=CS
        a.same_physical_nodes=False if a.cmd=="replay" else a.same_physical_nodes
        if a.cmd=="run":
            a.cs_map=selected_cs_map(a)
            if a.cs_map!=CS and a.mode=="accel-cal":
                raise ValueError("Alternate CS calibration acquisition is not supported; use saved calibration only for the same physical nodes")
        if a.cmd=="replay":
            meta=json.loads((a.source/"workflow.json").read_text(encoding="utf-8"))
            if a.mode == "demo":
                a.hold_bias_after_verify = recorded_policy(meta) == HOLD or a.hold_bias_after_verify
            a.cs_map=tuple(meta.get("cs_gpio",CS))
            if a.cs_map not in SUPPORTED_CS_MAPS:
                raise ValueError("Unsupported source CS map")
            a.same_physical_nodes=meta.get("same_physical_nodes_confirmed") is True
        if a.cmd=="replay" and needs_layout:
            saved=meta.get("applied_accel_calibration")
            if saved and cal and saved!=cal:
                raise ValueError("Calibration differs from the recorded session")
            cal=cal or saved
            recorded_transition=meta.get("pose_transition_seconds",DEFAULT_TRANSITION_SECONDS)
            if a.transition_seconds is not None and a.transition_seconds!=recorded_transition:
                raise ValueError("Pose transition differs from the recorded session")
            a.transition_seconds=recorded_transition
        if a.cs_map!=CS and cal and not a.same_physical_nodes:
            raise ValueError("Old CS4 calibration can be applied only after confirming the same physical modules/IDs/mounting (--same-physical-nodes)")
        if a.transition_seconds is None:a.transition_seconds=DEFAULT_TRANSITION_SECONDS
        run_seconds(a.mode,a.transition_seconds)
        a.accel_calibration=cal
        if a.out.exists():raise FileExistsError(a.out)
        skew=10000 if a.diagnostic_skew else 5000
        if a.cmd=="replay":
            if a.neutral_return and a.mode != "yaw-demo":
                raise ValueError("--neutral-return only for yaw-demo replay")
            a.out.mkdir(parents=True,exist_ok=False)
            analyzer=Analyzer(a.mode,layout,a.out,skew_us=skew,neutral_returns=a.neutral_return,accel_cal=cal,align_time=a.align_time,
                              transition_seconds=a.transition_seconds,hold_bias=a.hold_bias_after_verify,
                              rigid_long=a.mode=="demo" and demo_seconds(meta)==LONG_SECONDS)
            analyzer.open()
            try:raw=replay_rows(a.source,analyzer)
            finally:analyzer.close()
            result=finalize(a.mode,a.out,raw,analyzer,dict(source=str(a.source),
                expected_rows=sum(raw["run_end"]["counts"]),source_sha256={f:sha(a.source/f) for f in ("serial.bin","samples.csv","report.json")},
                layout=layout, live=False, applied_accel_calibration=cal,
                **(dict(source_bias_policy=recorded_policy(meta)) if a.mode=="demo" else {}),
                **{k: meta[k] for k in ("sample_origin", "cue_profile") if k in meta},
                **(dict(cs_gpio=list(a.cs_map),same_physical_nodes_confirmed=a.same_physical_nodes) if a.cs_map!=CS else {})))
            return int(result["status"]!="PASS")
        return run_live(a,layout,skew)
    except (ValueError,OSError,KeyError) as exc:
        parser.exit(1,f"FAIL: {exc}\n")


def run_live(a, layout, skew):
    import serial
    if a.record_only and a.mode not in ("demo","yaw-demo","shape","angle-x","angle-y","identity","accel-cal"):
        raise ValueError("Record-only applies to identity/attitude tasks; static already records raw.")
    use_gui = layout is not None and not a.record_only and not a.no_gui
    fast_gui = use_gui and getattr(a,"fast_gui",False)
    shock_preview = getattr(a,"shock_preview",False)
    hold_bias = getattr(a, "hold_bias_after_verify", False)
    rigid_long = getattr(a, "rigid_long", False)
    rigid = rigid_long or getattr(a, "rigid_cues", False)
    if hold_bias:
        print("MEKF thử nghiệm · Giữ bias dư sau VERIFY · CF giữ nguyên", flush=True)
    fast_viewer = None
    if fast_gui:
        from spi8_fast_viewer import FastViewer
        fast_viewer=FastViewer(sum(layout["distances_mm"])/1000, a.mode in ("demo","yaw-demo"))
        if shock_preview:
            fast_viewer.enable_damping()
        if hold_bias:
            fast_viewer.show_bias_policy()
    elif use_gui:
        import matplotlib.pyplot as plt
    stop=threading.Event()
    done=threading.Event()
    mailbox_lock=threading.Lock()
    mailbox=dict(frame=None,cue="Đang kết nối",arrival=0.,latest_read_us=None)
    shared={}
    pending=queue.Queue(maxsize=400)
    sentinel=object()
    processor_error=None
    receiver_start=None
    last_cue=None
    last_progress=-5
    processing = not a.record_only and (layout is not None or a.mode in ("identity","accel-cal"))

    def snapshot(frame):
        with mailbox_lock:
            mailbox["frame"]=frame
            mailbox["arrival"]=time.monotonic()

    analyzer=Analyzer(a.mode,layout,a.out,snapshot,skew,accel_cal=a.accel_calibration,align_time=a.align_time,
                      transition_seconds=a.transition_seconds,shock_preview=shock_preview,hold_bias=hold_bias,rigid_long=rigid_long)
    def processor():
        nonlocal processor_error
        try:
            while True:
                rows=pending.get()
                if rows is sentinel:break
                analyzer.rows(rows)
        except Exception as exc:
            processor_error=str(exc)
            snapshot(dict(status="FAILED",detail=processor_error,points_m=[]))
        finally:
            try:analyzer.close()
            except OSError as exc:processor_error=str(exc)

    def started(start):
        nonlocal receiver_start
        receiver_start=start
        if processing:
            analyzer.begin(start)
            analyzer.open()

    def batch(rows):
        nonlocal last_cue,last_progress,processor_error
        t=(rows[-1][3]-receiver_start)/1e6
        cue=cues(a.mode,t,a.transition_seconds,rigid=rigid,rigid_long=rigid_long)
        if a.record_only and layout is not None and VERIFY[1]<=t<MOTION:
            cue="Đã ghi FIT + VERIFY; sẽ chấm bias khi REPLAY. Tiếp tục giữ yên."
        if processing and layout is not None and t>=MOTION and analyzer.verify_report is None:
            cue="CHỜ kết quả VERIFY — giữ yên; nếu xử lý chậm, dùng record-only/replay."
        if shock_preview and not rigid and 170 <= t < 183:
            cue="Đỡ dải trước khi rút kê, hạ từ từ về gá trước giây 183. Tránh thả rơi."
        if hold_bias and analyzer.held_bias_dps is not None:
            cue = "Đã giữ bias dư · " + cue
        if analyzer.preview is not None:
            cue="QC FAIL do bão hòa. Chỉ xem trước, hướng có thể sai. " + cue
        if processor_error or analyzer.error:
            cue="PHÂN TÍCH THẤT BẠI — giữ yên, lưu raw; xem workflow.json."
        with mailbox_lock:
            mailbox["cue"]=cue
            mailbox["latest_read_us"]=rows[-1][3]
        if cue!=last_cue or t-last_progress>=5:
            print(f"[{t:6.1f}/{analyzer.duration} s] {cue}",flush=True)
            last_cue=cue;last_progress=t
        if processing and processor_error is None:
            try:pending.put_nowait(rows)
            except queue.Full:
                processor_error="PC processing queue full; raw acquisition continues. Use record-only/replay."
                snapshot(dict(status="FAILED",detail=processor_error,points_m=[]))
                print("PHÂN TÍCH FAIL:",processor_error,flush=True)

    def receive():
        worker=None
        try:
            if processing:
                worker=threading.Thread(target=processor,daemon=True)
                worker.start()
            with serial.Serial(a.port,BAUD,timeout=.15,write_timeout=2) as port:
                time.sleep(2)
                port.reset_input_buffer()
                raw=capture(port,a.out,secrets.randbits(32),seconds=analyzer.duration,
                            profile=a.mode=="harness",on_start=started,on_batch=batch,
                            stop_event=stop,serial_error=serial.SerialException,cs_map=a.cs_map)
            shared["raw"]=raw
        except Exception as exc:
            shared["error"]=str(exc)
        finally:
            if worker is not None:
                while worker.is_alive():
                    try:pending.put(sentinel,timeout=.1);break
                    except queue.Full:pass
                worker.join()
            done.set()

    # GUI construction on main thread before COM is opened.
    if use_gui and not fast_gui:
        fig=plt.figure(figsize=(9,7))
        ax=fig.add_subplot(111,projection="3d")
        fig.subplots_adjust(top=.80)
        status_text=fig.text(.05,.94,"Đang kết nối — giữ yên",va="top",fontsize=11,wrap=True)
        detail=fig.text(.05,.86,"",fontsize=10)
        length=sum(layout["distances_mm"])/1000
        pelvis_view = a.mode in ("demo", "yaw-demo")
        frame_label = "N0" if pelvis_view else "chung"
        ax.set(xlim=(-length,length),ylim=(-length,length),zlim=(-length,length),
               xlabel=f"X {frame_label} (m)",ylabel=f"Y {frame_label} (m)",zlabel=f"Z {frame_label} (m)")
        ax.set_box_aspect((1,1,1))
        line,=ax.plot([],[],[],"o-",label="MEKF · Giữ bias dư sau VERIFY" if hold_bias else "EKF")
        baseline,=ax.plot([],[],[],".--",alpha=.55,label="Complementary")
        ax.legend()
        plt.show(block=False)
    worker=threading.Thread(target=receive,daemon=True)
    worker.start()
    rendered=[]
    read_lags=[]
    last_seq=None
    try:
        if fast_gui:
            while not done.is_set():
                if fast_viewer.closed:
                    stop.set();break
                with mailbox_lock:state=mailbox.copy()
                update=fast_viewer.tick(state,processor_error is not None or analyzer.error is not None)
                if update is not None and update[0]!=last_seq:
                    last_seq,lag=update
                    rendered.append(time.monotonic())
                    read_lags.append(lag)
                time.sleep(.008)
        elif use_gui:
            while not done.is_set():
                if not plt.fignum_exists(fig.number):
                    stop.set();break
                with mailbox_lock:state=mailbox.copy()
                frame=state["frame"]
                good=(processor_error is None and analyzer.error is None and frame is not None and frame.get("status")=="OK" and
                      time.monotonic()-state["arrival"]<=.5 and
                      state["latest_read_us"]-frame["t_eval_us"]<=150000)
                status_text.set_text(state["cue"])
                if good:
                    points=np.asarray(frame["pelvis_points_m" if pelvis_view else "points_m"])
                    line.set_data_3d(*points.T)
                    baseline.set_data_3d(*np.asarray(frame["pelvis_baseline_points_m" if pelvis_view else "baseline_points_m"]).T)
                    timing = frame.get("time_alignment")
                    label = "SLERP 15 ms | spread đọc gốc" if timing else "Nhóm đọc"
                    detail.set_text(f"{label} {frame['read_span_us']/1000:.2f} ms | {'hệ khung chậu N0' if pelvis_view else 'gốc N0'} | không có yaw tuyệt đối")
                else:
                    line.set_data_3d([],[],[]);baseline.set_data_3d([],[],[])
                    detail.set_text("Chờ nhóm hợp lệ / không có đường cong hiện hành" if not frame else frame["status"])
                # Count distinct frames actually drawn, not timer ticks.
                fig.canvas.draw()
                if good and frame["frame_seq"]!=last_seq:
                    rendered.append(time.monotonic());last_seq=frame["frame_seq"]
                fig.canvas.flush_events()
                plt.pause(.005)
        else:
            while not done.wait(.2):pass
    except KeyboardInterrupt:
        stop.set()
    finally:
        # Keep the raw recorder alive until it has closed its files.
        worker.join()
        if fast_gui:fast_viewer.destroy()
        elif use_gui:plt.close(fig)
    if "raw" not in shared:
        if a.out.exists():
            write_json(a.out/"workflow.json",dict(status="FAIL",mode=a.mode,error=shared.get("error"),
                **(dict(bias_policy=HOLD) if hold_bias else {}), gates={"capture_started":False}))
        raise ValueError(shared.get("error","Raw acquisition missing"))
    raw=shared["raw"]
    extra=dict(layout=layout,live=use_gui,processing_error=processor_error,
        applied_accel_calibration=a.accel_calibration,
        raw_sha256={f:sha(a.out/f) for f in ("serial.bin","samples.csv","report.json")},
        gui=dict(distinct_rendered_frames=len(rendered),
                 distinct_render_rate_hz=(len(rendered)-1)/(rendered[-1]-rendered[0]) if len(rendered)>1 else None,
                 rendered_per_demo_second=len(rendered)/max(1,analyzer.duration-MOTION),
                 latency_measured=False,
                 **render_intervals(rendered),
                 backend="tk_canvas" if fast_gui else "matplotlib" if use_gui else "none",
                 read_clock_lag_ms_p95=float(np.percentile(read_lags,95)) if read_lags else None,
                 read_clock_lag_ms_max=max(read_lags) if read_lags else None))
    if shock_preview:
        extra["gui"].update(shock_preview_enabled=True, display_tau_ms=fast_viewer.damping_ms,
                            preview_frames_rendered=fast_viewer.preview_rendered)
    if a.mode == "demo":
        extra["cue_profile"] = LONG_PROFILE if rigid_long else "rigid" if rigid else "flexible"
        if a.record_only:
            extra["requested_seconds"] = analyzer.duration
    if a.cs_map!=CS:
        extra.update(cs_gpio=list(a.cs_map),same_physical_nodes_confirmed=a.same_physical_nodes)
    if a.record_only:
        gates=transport_gates(raw)
        result=dict(status="PENDING_REPLAY" if all(gates.values()) else "FAIL",mode=a.mode,gates=gates,**extra)
        if a.mode in POSE_MODES:result["pose_transition_seconds"]=analyzer.transition_seconds
        write_json(a.out/"workflow.json",result)
        print("SAVED:",a.out/"workflow.json",result["status"],flush=True)
        return int(result["status"]=="FAIL")
    if processing:
        extra["expected_rows"]=sum(n["records"] for n in raw["nodes"].values())
    # Layout is a user declaration; store the exact one used alongside raw data.
    result=finalize(a.mode,a.out,raw,analyzer,extra)
    return int(result["status"]!="PASS")


if __name__=="__main__":
    raise SystemExit(main())
