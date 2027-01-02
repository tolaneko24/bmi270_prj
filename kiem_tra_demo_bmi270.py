"""Đối chiếu offline các thư mục demo SPI8 190 hoặc 240 s. Không mở COM, không sửa log.

py kiem_tra_demo_bmi270.py data/demo_01 --out data/qc_01.json
py kiem_tra_demo_bmi270.py data/replay_01 --raw data/demo_01
Chỉ dùng --return-flat khi cả hai cửa sổ đúng cùng gá cho mọi lượt đã chọn.
Các mốc là giây tính từ START, thời gian giữ yên do người đo xác nhận.
"""
import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path
import sys

import spi8_workflow as w
import numpy as np
from spi8_angle_manual import stillness

START, END = w.MOTION, w.DURATIONS["demo"]
RETURN = {"flat_start": (132., 138.), "flat_end": (183., 189.)}
FIELDS = {"MEKF_world": "points_m", "CF_world": "baseline_points_m",
          "MEKF_N0": "pelvis_points_m", "CF_N0": "pelvis_baseline_points_m"}
METRICS = ("nis", "innovation_deg", "acc_norm_g")
RAW = ("serial.bin", "samples.csv", "report.json")
ERRORS = (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError, OverflowError, csv.Error)


def read_json(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def quality(times, start, end):
    head, tail, worst = w.coverage_gaps(times, start, end)
    ticks = [round(x * 1e6) for x in [start, *times, end]]
    rate = len(times) / (end - start)
    return dict(frames=len(times), rate_hz=rate, head_ms=None if head is None else 1000*head,
                tail_ms=None if tail is None else 1000*tail,
                worst_including_edges_ms=None if worst is None else 1000*worst,
                gaps_over_150ms=sum(b-a > 150000 for a, b in zip(ticks, ticks[1:])),
                coverage_20hz_gap_150ms=len(times) >= 2 and rate >= 20 and worst <= .15)


def phases(confirm=False, rigid=None, holds=(), motion=(), *, end=END):
    # No inferred movement or hold from a planned cue, pose estimate or GUI.
    windows = dict(VERIFY=w.VERIFY, demo_all=(START, end))
    static = {}
    if confirm:
        static.update(RETURN)
        if end == w.LONG_SECONDS:
            static["flat_end"] = w.LONG_HOLDS[-2:]
    if rigid:
        if len(rigid) != 6:
            raise ValueError("Cần ba cặp thời gian giữ gá cứng")
        for i, name in enumerate(("horizontal", "upright", "horizontal_again")):
            static[name] = tuple(rigid[2*i:2*i+2])
        if not (rigid[1] <= rigid[2] and rigid[3] <= rigid[4]):
            raise ValueError("Ba cửa sổ gá cứng phải đúng thứ tự, không chồng nhau")
    for name, a, b in holds:
        if (not name or name in windows or name in static or name in RETURN or
                name in ("fit", "verify") or name.startswith("move_")):
            raise ValueError("Tên pha giữ yên trùng hoặc không hợp lệ")
        static[name] = (float(a), float(b))
    movements = {f"move_{i}": tuple(t) for i, t in enumerate(motion, 1)}
    for name, (a, b) in {**static, **movements}.items():
        if not START <= a < b <= end:
            raise ValueError(f"{name}: thời gian phải thuộc 130–{end} s")
    for i, (a, b) in enumerate(motion):
        if any(a < hi and lo < b for lo, hi in [*static.values(), *motion[:i]]):
            raise ValueError("Pha di chuyển trùng pha khác")
    windows.update(static)
    windows.update(movements)
    return windows, static


def distribution(values):
    if not values:
        return dict(count=0, median=None, p95=None, note="Không có giá trị được tính")
    median, p95 = np.percentile(values, (50, 95))
    return dict(count=len(values), median=float(median), p95=float(p95))


def orientation_stats(path, windows, expected=None, *, end=END):
    """Count all gravity decisions including pre-NIS rejections, separately per phase."""
    buckets = {k: [(Counter(), {m: [] for m in METRICS}) for _ in range(8)] for k in windows}
    counts, last = [0]*8, [-1.]*8
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        header = reader.fieldnames or []
        required = {"node", "t_s", "gravity_update", "gravity_reason"}
        if not required.issubset(header) or len(header) != len(set(header)):
            raise ValueError("Thiếu hoặc trùng cột orientation.csv")
        absent = [m for m in METRICS if m not in header]
        for row in reader:
            n, t = int(row["node"]), float(row["t_s"])
            if n not in range(8) or not w.VERIFY[0] <= t < end or t <= last[n]:
                raise ValueError("Node/thời gian orientation không hợp lệ")
            if None in row or None in row.values():
                raise ValueError("Sai số cột orientation")
            if expected is not None:
                actual = (n, int(row["read_seq"]), int(row["mcu_read_begin_us"]), round(t*1e6))
                if next(expected, None) != actual:
                    raise ValueError("orientation.csv không khớp node, seq hoặc thời gian raw")
            counts[n] += 1
            last[n] = t
            reason = row["gravity_reason"]
            if not reason or row["gravity_update"] not in ("0", "1") or (
                    (row["gravity_update"] == "1") != (reason == "GRAVITY_UPDATED")):
                raise ValueError("Trạng thái cập nhật trọng lực mâu thuẫn")
            values = {k: float(row[k]) for k in METRICS if row.get(k, "").strip()}
            if any(not math.isfinite(v) or v < 0 for v in values.values()):
                raise ValueError("Giá trị chẩn đoán không hợp lệ")
            for label, (a, b) in windows.items():
                if a <= t < b:
                    reasons, metrics = buckets[label][n]
                    reasons[reason] += 1
                    if reason != "INITIALIZED_FROM_ACCEL":
                        for key, value in values.items():
                            metrics[key].append(value)
    if expected is not None and next(expected, None) is not None:
        raise ValueError("orientation.csv thiếu mẫu cuối so với raw")
    result, totals = {}, {}
    for label, nodes in buckets.items():
        result[label] = {}
        for n, (reasons, metrics) in enumerate(nodes):
            init = reasons.pop("INITIALIZED_FROM_ACCEL", 0)
            accepted = reasons.pop("GRAVITY_UPDATED", 0)
            rejected = sum(reasons.values())
            total = accepted + rejected
            result[label][f"N{n}"] = dict(
                initialized_excluded=init, eligible=total, accepted=accepted, rejected=rejected,
                accepted_fraction=accepted/total if total else None,
                rejected_fraction=rejected/total if total else None,
                rejected_by_reason=dict(reasons),
                **{m: None if m in absent else distribution(metrics[m]) for m in METRICS})
        decisions = list(result[label].values())
        eligible = sum(n["eligible"] for n in decisions)
        yes = sum(n["accepted"] for n in decisions)
        reasons = Counter()
        for n in decisions:
            reasons.update(n["rejected_by_reason"])
        totals[label] = dict(eligible=eligible, accepted=yes, rejected=eligible-yes,
            accepted_fraction=yes/eligible if eligible else None,
            rejected_fraction=(eligible-yes)/eligible if eligible else None,
            rejected_by_reason=dict(reasons),
            initialized_excluded=sum(n["initialized_excluded"] for n in decisions))
    return dict(rows_per_node=counts, missing_columns=absent, phase_totals=totals,
                missing_reason="CSV cũ thiếu cột, không thay bằng 0" if absent else None,
                by_phase=result)


def check_points(value, shape):
    a = np.asarray(value)
    if a.shape != shape or a.dtype.kind not in "ifu" or not np.isfinite(a).all():
        raise ValueError(f"Cần tọa độ hữu hạn, kích thước {shape}")
    return a.astype(float)


def read_curves(path, analysis, start_us=None, *, end=END):
    times, rows, count, previous, rejected = [], [], 0, None, Counter()
    with path.open(encoding="utf-8-sig") as stream:
        for line in stream:
            f = json.loads(line)
            t = f["t_s"]
            if (type(t) not in (int, float) or not START <= t < end or
                    type(f["frame_seq"]) is not int or f["frame_seq"] != count or
                    (previous is not None and round(t*1e6) <= previous)):
                raise ValueError(f"Timestamp hoặc frame_seq lỗi ở dòng {count+1}")
            previous = round(t*1e6)
            if start_us is not None:
                clock = f["time_alignment"]["target_us"] if f.get("time_alignment") else f["t_eval_us"]
                if clock-start_us != previous:
                    raise ValueError("Thời gian frame và START không khớp")
            count += 1
            if f["status"] != "OK":
                rejected[f["status"]] += 1
                continue
            # A single mask for both filters and both coordinate systems.
            rows.append([check_points(f[key], (8, 3)) for key in FIELDS.values()])
            times.append(t)
    q = quality(times, START, end)
    bins = Counter(int(t) for t in times)
    q.update(rows_read=count, rejected=dict(rejected),
             counts_match_workflow=analysis.get("frames") == count and analysis.get("valid_frames") == len(times),
             min_valid_frames_per_1s=min(bins[s] for s in range(START, end)))
    return np.asarray(times), np.asarray(rows).reshape((-1, 4, 8, 3))*1000., q


def compare(first, last):
    a, b = first.mean(axis=0), last.mean(axis=0)
    delta = np.linalg.norm(a-b, axis=1)

    def jitter(x, mean):
        return float(np.sqrt(np.mean(np.sum((x[:, -1]-mean[-1])**2, axis=1))))

    return dict(displacement_N0_to_N7_mm=delta.tolist(), N7_displacement_mm=float(delta[-1]),
                rms_displacement_N1_to_N7_mm=float(np.sqrt(np.mean(delta[1:]**2))),
                N7_rms_jitter_start_end_mm=[jitter(first, a), jitter(last, b)],
                start_mean_mm=a.tolist(), end_mean_mm=b.tolist())


def shape_metrics(points):
    """Per-frame geometry, not the shape of an average during rotation."""
    d = points[:, -1] - points[:, 0]
    lengths = np.linalg.norm(d, axis=1)
    if np.any(lengths <= 1e-9):
        raise ValueError("Dây cung suy biến")
    relative = points[:, 1:7] - points[:, :1]
    distance = np.linalg.norm(np.cross(relative, d[:, None, :]), axis=2) / lengths[:, None]
    angle = np.degrees(np.arctan2(d[:, 2], np.linalg.norm(d[:, :2], axis=1)))
    return dict(chord_mm_mean=float(lengths.mean()), chord_mm_min=float(lengths.min()),
                chord_mm_max=float(lengths.max()), max_perpendicular_mm=float(distance.max()),
                frame_max_perpendicular_mm_median=float(np.median(distance.max(axis=1))),
                chord_elevation_deg_median=float(np.median(angle)))


def paired_difference(rows):
    """Descriptive differences on exactly the same frames. Neither is truth."""
    if not len(rows):
        return None
    result = {}
    for basis, a, b in (("world", 0, 1), ("N0", 2, 3)):
        delta = np.linalg.norm(rows[:, a] - rows[:, b], axis=2)
        result[basis] = dict(rms_per_node_mm=np.sqrt(np.mean(delta**2, axis=0)).tolist(),
                             max_mm=float(delta.max()), N7_max_mm=float(delta[:, -1].max()))
    return result


def paired_shape(rows):
    keep = np.all(np.linalg.norm(rows[:, :, -1]-rows[:, :, 0], axis=-1) > 1e-9, axis=1)
    return dict(used=int(keep.sum()), degenerate_frames_excluded=int((~keep).sum()),
                warning="Dây cung suy biến, bỏ cùng frame ở cả bốn đường" if not keep.all() else None,
                by_frame={name: shape_metrics(rows[keep, i]) for i, name in enumerate(FIELDS)}
                if keep.any() else None)


def n0_sensitivity(local, spacing_mm, degrees, axis):
    """Hypothetical local N0 rotation. Keep all other tangents and original gates.

    Changing the reference alone acts as R^T. Moving just the N0 tangent also
    shifts every downstream world point by d01/2 * (R*ex - ex), expressed here
    in the original N0 basis. A rotation preserves world displacement norms.
    """
    if axis not in ("Y", "Z") or not math.isfinite(degrees) or not abs(degrees) < 180:
        raise ValueError("Sai trục hoặc góc thử N0")
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    r = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]] if axis == "Y" else
                 [[c, -s, 0], [s, c, 0], [0, 0, 1]])
    e = np.array([1., 0., 0.])
    tangent1 = 2*(local[:, 1]-local[:, 0])/spacing_mm - e
    valid = tangent1 @ r[:, 0] > math.cos(math.radians(120))
    x = local[valid] - local[valid, :1]
    info = dict(frames_used=len(x), angle_guard_excluded=int((~valid).sum()))
    if not len(x):
        return info
    shift = spacing_mm/2 * (r[:, 0]-e)
    moved = x.copy()
    moved[:, 1:] += shift

    def endpoint(y):
        d = np.linalg.norm(y[:, -1]-x[:, -1], axis=1)
        return dict(rms_mm=float(np.sqrt(np.mean(d*d))), max_mm=float(d.max()))

    info.update(reference_only_N7=endpoint(x@r), tangent_only_world_N7=endpoint(moved),
                combined_local_N7=endpoint(moved@r))
    return info


def reference_scores(rows, ref):
    axes = ref["axes"]
    if (ref.get("independent_reference_confirmed") is not True or
            not isinstance(ref.get("description"), str) or not ref["description"].strip() or
            ref.get("unit") != "mm" or ref.get("frame") not in ("world", "N0") or
            axes not in ("XY", "XZ", "YZ", "XYZ") or
            ref.get("source_type") not in ("planar_photo", "external_coordinates") or
            (ref["source_type"] == "planar_photo" and len(axes) != 2)):
        raise ValueError("Chuẩn phải độc lập, cùng hệ trục, mm, ảnh đơn chỉ được chọn hai trục")
    u = ref.get("uncertainty_mm")
    if type(u) not in (int, float) or not math.isfinite(u) or u < 0:
        raise ValueError("Thiếu bất định vị trí chuẩn")
    truth = check_points(ref["points_mm"], (8, len(axes)))
    if not np.allclose(truth[0], 0, atol=1e-9, rtol=0):
        raise ValueError("Khai tọa độ chuẩn với N0 làm gốc từ trước khi so sánh")
    idx = ["XYZ".index(a) for a in axes]
    results = {}
    for i, label in enumerate(FIELDS):
        if not label.endswith("_"+ref["frame"]):
            continue
        observed = rows[:, i][:, :, idx]
        delta = observed.mean(axis=0) - truth
        errors = np.linalg.norm(delta, axis=1)
        results[label] = dict(signed_coordinate_errors_mm=delta.tolist(),
            node_error_mm=errors.tolist(), rmse_mm=float(np.sqrt(np.mean(errors**2))),
            max_mm=float(errors.max()), N7_mm=float(errors[-1]),
            per_node_time_rmse_mm=np.sqrt(np.mean(np.sum((observed-truth)**2, axis=2), axis=0)).tolist())
    return dict(reference=ref, frames=len(rows), uncertainty_within_5mm=u <= 5,
                mean_pose_errors=results, note="Không fit. Một cửa sổ không nghiệm thu S12.")


def audit_raw(folder, meta, raw_folder):
    """Use the repository's binary decoder. Never infer a capture from filenames."""
    replay = "source_sha256" in meta
    if raw_folder is not None and not replay and raw_folder.resolve() != folder.resolve():
        raise ValueError("--raw chỉ dùng để trỏ từ replay về phiên gốc")
    src = raw_folder or (Path(meta["source"]) if replay else folder)
    if not all((src / f).is_file() for f in (*RAW, "workflow.json")):
        return None, None, {"checked": False, "note": "Thiếu raw hoặc workflow gốc. Với replay dùng --raw."}
    original = read_json(src/"workflow.json")
    if replay and ("raw_sha256" in meta or meta.get("source_sha256") != original.get("raw_sha256") or
                   meta.get("source_bias_policy", w.CONTINUOUS) != w.recorded_policy(original) or
                   meta.get("cue_profile") != original.get("cue_profile") or
                   meta.get("applied_accel_calibration") != original.get("applied_accel_calibration") or
                   meta.get("live") is not False):
        raise ValueError("Replay khác nguồn raw, hiệu chuẩn hoặc cờ live")
    raw = w.audit_source(src, "demo", meta["layout"])
    if (w.report_cs_map(raw) != tuple(meta.get("cs_gpio", w.CS)) or
            raw["run_end"] != meta.get("run_end") or raw["status"] != meta.get("raw_status") or
            sum(raw["run_end"]["counts"]) != meta.get("expected_rows")):
        raise ValueError("CS, END, số mẫu hoặc trạng thái raw khác workflow")
    if meta.get("applied_accel_calibration") and w.report_cs_map(raw) != w.CS:
        if meta.get("same_physical_nodes_confirmed") is not True or original.get("same_physical_nodes_confirmed") is not True:
            raise ValueError("Chưa xác nhận cùng module khi chuyển CS và dùng offset")
    if w.demo_seconds(original) != w.demo_seconds(meta) or any(
            k in original and original[k] != val for k, val in (
                ("raw_status", raw["status"]), ("run_end", raw["run_end"]),
                ("expected_rows", sum(raw["run_end"]["counts"])))):
        raise ValueError("Thông tin của phiên gốc không khớp raw")
    return src, raw, dict(checked=True, source=str(src), original_status=original.get("status"),
        original_live=original.get("live"), original_failed_gates=[k for k, v in original.get("gates", {}).items() if not v],
        raw_sha256=original["raw_sha256"], source_origin=original.get("sample_origin", "unverified"),
        gates=w.transport_gates(raw), packets=raw["packets"], run_end=raw["run_end"],
        saturated_rows={k: v["saturated_rows"] for k, v in raw["nodes"].items()},
        node_reads={k: {name: v[name] for name in ("records", "observed_read_hz", "max_read_gap_ms",
                    "p95_read_gap_ms", "zero_sensor_counter_deltas")} for k, v in raw["nodes"].items()})


def raw_checks(src, raw, meta, static):
    """Recheck bias windows against raw and retain the exact post-FIT sample order."""
    cal = meta.get("applied_accel_calibration")
    offsets = w.validated_offsets(cal["calibration"]) if cal else np.zeros((8, 3))
    cuts = {"fit": w.FIT, "verify": w.VERIFY, **static}
    bins = {k: [[] for _ in range(8)] for k in cuts}
    order = []
    with (src/"samples.csv").open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        if tuple(next(reader, [])) != w.CSV_FIELDS:
            raise ValueError("Sai tiêu đề samples.csv")
        for row in reader:
            n, _, seq, us, _, *axes = map(int, row)
            elapsed = us-raw["start_mcu_us"]
            t = elapsed/1e6
            if t >= w.VERIFY[0]:
                order.append((n, seq, us, elapsed))
            for label, (a, b) in cuts.items():
                if a <= t < b:
                    bins[label][n].append([t, *axes])
    bias = []
    verify = []
    for i in range(8):
        fit = w.static_stats(bins["fit"][i], accel_offset=offsets[i])
        v = w.static_stats(bins["verify"][i], np.array(fit["gyro_mean_dps"]), offsets[i])
        for key, row in (("fit", fit), ("verify", v)):
            declared = meta["analysis"][key][i]
            if not (row["stillness_gate"] and declared["stillness_gate"] and
                    (key == "fit" or row["residual_gate"] and declared["residual_gate"]) and
                    row["count"] == declared["count"] and
                    np.allclose(row["gyro_mean_dps"], declared["gyro_mean_dps"], rtol=0, atol=1e-10) and
                    np.allclose(row["residual_dps"], declared["residual_dps"], rtol=0, atol=1e-10)):
                raise ValueError(f"{key} N{i} không đạt hoặc khác raw")
        bias.append(np.asarray(fit["gyro_mean_dps"]))
        verify.append(v["residual_dps"])
    checks = {}
    for key, (a, b) in static.items():
        summaries = {}
        for i, rows in enumerate(bins[key]):
            check = stillness(rows, bias[i], offsets[i])
            # Existing 6 s pilot stays in force, including when a longer hold is requested.
            check["covers_hold"] = (len(rows) >= math.ceil(95*(b-a)) and
                                    rows[-1][0]-rows[0][0] >= (b-a)-.2)
            summaries[f"N{i}"] = check
        checks[key] = dict(nodes=summaries,
            all_static=all(x["pass_gate"] and x["covers_hold"] for x in summaries.values()))
    return iter(order), checks, verify


def workflow_ok(meta):
    duration = w.demo_seconds(meta) - START
    gates = meta.get("gates", {})
    required = {"raw_transport", "filter_completed", "bias_fit_8", "bias_verify_8",
                "heading_drift_60s", "output_20hz", "all_rows_processed"}
    analysis = meta["analysis"]
    if w.recorded_policy(meta) == w.HOLD:
        required.add("residual_bias_held")
        saved = np.asarray(analysis.get("held_residual_bias_dps"))
        if (analysis.get("hold_from_s") != w.VERIFY[1] or saved.shape != (8, 3) or
                saved.dtype.kind not in "iuf" or not np.isfinite(saved).all()):
            return False
    elif "residual_bias_held" in gates or "held_residual_bias_dps" in analysis:
        return False
    if analysis.get("time_alignment"):
        required.add("aligned_brackets_valid")
    else:
        required.update(("valid_group_limits", "strict_skew"))
    if type(meta.get("live")) is not bool:
        return False
    if meta["live"]:
        gui = meta.get("gui") or {}
        count = gui.get("distinct_rendered_frames")
        if (type(count) is not int or count < 20*duration or count > analysis["valid_frames"] or
                gui.get("rendered_per_demo_second") != count/duration):
            return False
        required.update(("processing_complete", "gui_distinct_rendered_20hz"))
    return (meta.get("status") == "PASS" and required.issubset(gates) and
            all(v is True for v in gates.values()) and not meta.get("processing_error")
            and bool(analysis.get("gates")) and all(v is True and gates.get(k) is True
                                                   for k, v in analysis["gates"].items())
            and not meta.get("raw_error") and not meta["analysis"].get("error"))


def audit(folder, confirm=False, *, raw_folder=None, rigid=None, holds=(), motion=(),
          reference=None, n0_deg=None):
    folder = Path(folder)
    meta = read_json(folder/"workflow.json")
    end = w.demo_seconds(meta)
    if meta.get("mode") != "demo" or meta.get("requested_seconds") != end:
        raise ValueError("Cần workflow demo đúng lịch với curve.jsonl")
    if end == w.LONG_SECONDS:
        if rigid is not None and tuple(rigid) != w.LONG_HOLDS:
            raise ValueError("Lịch 240 s dùng cố định 132–138, 178–187, 232–238 s")
        rigid = w.LONG_HOLDS
    analysis = meta["analysis"]
    windows, static = phases(confirm, rigid, holds, motion, end=end)
    hashes = meta.get("raw_sha256") or meta.get("source_sha256") or {}
    digest = hashes.get("serial.bin")
    replay = "source_sha256" in meta
    live = meta.get("live") is True and not replay
    cal = meta.get("applied_accel_calibration")
    info = dict(folder=str(folder), workflow_sha256=w.sha(folder/"workflow.json"),
                serial_sha256=digest, sample_origin=meta.get("sample_origin", "unverified"),
                status=meta["status"], failed_gates=[k for k, v in meta["gates"].items() if not v],
                live=live, replay=replay, gui=meta.get("gui") if live else None,
                errors=[e for e in (meta.get("processing_error"), meta.get("raw_error"), analysis.get("error")) if e],
                layout=meta.get("layout"), cs_gpio=meta.get("cs_gpio", list(w.CS)),
                calibration_workflow_sha256=cal.get("workflow_sha256") if cal else None,
                bias_policy=w.recorded_policy(meta), cue_profile=meta.get("cue_profile"), windows_s=windows,
                time_alignment=analysis.get("time_alignment"), static_holds={},
                return_by_frame=None, reference_comparison=None)
    src, raw, info["raw_audit"] = audit_raw(folder, meta, raw_folder)
    if info["raw_audit"].get("source_origin") == "SYNTHETIC_ONLY":
        info["sample_origin"] = "SYNTHETIC_ONLY"
    verified = raw is not None and all(info["raw_audit"]["gates"].values())
    paths = ("orientation.csv", "curve.jsonl")
    declared = meta.get("derived_sha256")
    actual = {k: w.sha(folder/k) for k in paths if (folder/k).is_file()}
    if declared is not None and declared != actual:
        raise ValueError("Hash orientation.csv hoặc curve.jsonl không khớp workflow")
    info["derived_sha256"] = actual
    info["derived_hashes_verified"] = declared is not None and len(actual) == 2
    expected = None
    checks = {}
    if verified and analysis.get("fit") and analysis.get("verify"):
        expected, checks, residuals = raw_checks(src, raw, meta, static)
        info["verify_residuals_dps"] = residuals
    if "orientation.csv" in actual:
        info["gravity"] = orientation_stats(folder/"orientation.csv", windows, expected, end=end)
    else:
        info["gravity"] = None
    t, data, cover = read_curves(folder/"curve.jsonl", analysis, raw["start_mcu_us"] if raw else None, end=end)
    info["curve_coverage"] = cover
    info["shape_all"] = paired_shape(data)
    info["MEKF_CF_difference"] = paired_difference(data)
    ok = bool(verified and expected is not None and workflow_ok(meta) and cover["counts_match_workflow"]
              and cover["coverage_20hz_gap_150ms"] and info["gravity"] and
              all(info["gravity"]["rows_per_node"]))
    info["eligible_for_window_checks"] = ok
    groups = {}
    for name, (a, b) in static.items():
        mask = (a <= t) & (t < b)
        groups[name] = data[mask]
        q = quality(t[mask].tolist(), a, b)
        stable = checks.get(name)
        shape = paired_shape(groups[name])
        eligible = bool(ok and q["coverage_20hz_gap_150ms"] and stable and stable["all_static"]
                        and shape["degenerate_frames_excluded"] == 0)
        info["static_holds"][name] = dict(coverage=q, stillness=stable, eligible=eligible, shape=shape)
    if info["sample_origin"] == "SYNTHETIC_ONLY":
        info["scope"] = "SYNTHETIC_ONLY. Các chỉ số chỉ kiểm phần mềm trên dữ liệu mô phỏng."
    if not confirm:
        info["return_note"] = "Chưa xác nhận cùng gá. Không tính hồi vị."
    elif not all(info["static_holds"][k]["eligible"] for k in RETURN):
        info["return_note"] = "Bỏ qua hồi vị. Kiểm tra raw, trạng thái, độ phủ, đủ node và độ tĩnh."
    else:
        info["return_by_frame"] = {label: compare(*(groups[k][:, i] for k in RETURN))
                                   for i, label in enumerate(FIELDS)}
        info["return_note"] = "Dịch chuyển giữa hai trung bình theo khai báo cùng gá, không chấm độ đúng."
    if rigid:
        names = ("horizontal", "upright", "horizontal_again")
        eligible = all(info["static_holds"][k]["eligible"] for k in names)
        info["rigid"] = dict(ordered_holds=list(names), three_stationary_holds=eligible,
            note="Kiểm góc nâng dây cung hệ chung trước khi diễn giải. Tên pha do người đo khai, không xác nhận góc đứng.")
        if eligible:
            info["rigid"]["changes"] = {}
            for label in FIELDS:
                states = [info["static_holds"][k]["shape"]["by_frame"][label] for k in names]
                info["rigid"]["changes"][label] = {
                    metric: [state[metric]-states[0][metric] for state in states[1:]]
                    for metric in ("chord_mm_mean", "max_perpendicular_mm", "chord_elevation_deg_median")}
    if reference is not None:
        name = reference["hold"]
        if (name not in groups or not digest or reference.get("serial_sha256") != digest or
                "hold_s" in reference and tuple(reference["hold_s"]) != static[name]):
            raise ValueError("Chuẩn phải khai đúng hold và SHA-256 serial.bin của phiên")
        if not info["static_holds"][name]["eligible"]:
            info["reference_note"] = "Thiếu điều kiện đối chiếu tại cửa sổ đã chọn"
        else:
            info["reference_comparison"] = reference_scores(groups[name], reference)
    if n0_deg is not None:
        info["hypothetical_N0"] = dict(degrees=n0_deg, basis="N0 local, perturbation only, no refit",
            effects={name: {axis: n0_sensitivity(data[:, i], meta["layout"]["distances_mm"][0], n0_deg, axis)
                            for axis in ("Y", "Z")} for i, name in ((2, "MEKF"), (3, "CF"))})
    return info


def summarize(sessions, same_setup=False):
    seen, selected = set(), {}
    for r in sessions:
        digest = r.get("serial_sha256")
        r["duplicate_raw_in_list"] = digest in seen if digest else None
        if digest:
            seen.add(digest)
        if r.get("raw_audit", {}).get("checked") and digest:
            if digest not in selected or (not selected[digest].get("return_by_frame") and r.get("return_by_frame")):
                selected[digest] = r
    out = dict(sessions=sessions, distinct_audited_raw=len(selected), repeatability=None,
               note="Một SHA raw là một lượt. Thống kê NIS có điều kiện. Replay không đo GUI, lag không phải latency. Không tự nghiệm thu S12–S14.")
    out["distinct_synthetic_raw"] = sum(r["sample_origin"] == "SYNTHETIC_ONLY" for r in selected.values())
    if not same_setup:
        out["repeatability_note"] = "Cần --same-setup sau xác nhận cùng cấu hình và thao tác."
        return out
    trials = [r for r in selected.values() if r.get("return_by_frame")]
    out["eligible_return_trials"] = [r["serial_sha256"] for r in trials]
    if len(trials) < 2:
        out["repeatability_note"] = "Chưa đủ hai raw riêng có hồi vị hợp lệ."
        return out
    def setup(r):
        return (r["layout"], r["cs_gpio"], r["calibration_workflow_sha256"], r.get("bias_policy", w.CONTINUOUS),
                r["sample_origin"], r["cue_profile"], (r["time_alignment"] or {}).get("method"))
    if any(setup(r) != setup(trials[0]) for r in trials[1:]):
        out["repeatability_note"] = "Cấu hình không đồng nhất. Tách nhóm trước khi so sánh."
        return out
    out["repeatability"] = {}
    for label in FIELDS:
        runs = [r["return_by_frame"][label] for r in trials]
        shifts = [v["N7_displacement_mm"] for v in runs]
        result = dict(trials=len(runs), N7_return_mean_mm=float(np.mean(shifts)),
                      N7_return_sample_sd_mm=float(np.std(shifts, ddof=1)))
        for phase in ("start", "end"):
            x = np.array([v[phase+"_mean_mm"] for v in runs])
            result[phase+"_rms_about_grand_mean_per_node_mm"] = np.sqrt(
                np.mean(np.sum((x-x.mean(axis=0))**2, axis=2), axis=0)).tolist()
        out["repeatability"][label] = result
    return out


def failure(folder, error):
    """Retain the original failure even when processing never reached a curve."""
    info = dict(folder=str(folder), error=str(error), eligible_for_window_checks=False,
                return_by_frame=None, reference_comparison=None)
    try:
        meta = read_json(folder/"workflow.json")
        info.update(status=meta.get("status"), raw_status=meta.get("raw_status"),
                    run_end=meta.get("run_end"), live=meta.get("live"), gui=meta.get("gui"),
                    sample_origin=meta.get("sample_origin", "unverified"),
                    failed_gates=[k for k, v in meta.get("gates", {}).items() if not v])
    except ERRORS:
        pass
    return info


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folders", type=Path, nargs="+")
    p.add_argument("--out", type=Path, help="Ghi JSON mới, mặc định in ra terminal")
    p.add_argument("--raw", type=Path, help="Thư mục gốc khi di chuyển replay")
    p.add_argument("--return-flat", action="store_true", help="Xác nhận cùng gá, mốc và hướng tại hai khoảng ngang theo lịch đã lưu")
    p.add_argument("--same-setup", action="store_true", help="Xác nhận cùng cấu hình, gá và thao tác ở các lượt")
    p.add_argument("--motion", nargs=2, type=float, action="append", default=[], metavar=("START", "END"))
    p.add_argument("--hold", nargs=3, action="append", default=[], metavar=("NAME", "START", "END"))
    p.add_argument("--rigid", type=float, nargs=6, metavar=("H1", "H2", "V1", "V2", "R1", "R2"),
                   help="Ba cửa sổ giữ yên ngang, gần đứng, ngang theo thời gian thực")
    p.add_argument("--n0-deg", type=float, help="Góc lệch N0 giả định, thử riêng quanh Y và Z cục bộ")
    p.add_argument("--make-reference", type=Path, help="Tạo mẫu chuẩn trống cho đúng một --hold")
    p.add_argument("--reference", type=Path, help="JSON tọa độ tâm độc lập, khớp SHA và tên pha giữ")
    a = p.parse_args(argv)
    if len(a.folders) > 1 and (a.raw or a.reference or a.rigid or a.motion or a.hold):
        p.error("Khai mốc thực tế, chuẩn hoặc thư mục raw cho từng phiên riêng")
    if a.make_reference:
        if (len(a.hold) != 1 or a.reference or a.make_reference.exists() or
                a.out and a.make_reference.resolve() == a.out.resolve()):
            p.error("--make-reference yêu cầu đúng một --hold, tệp mới riêng và không dùng --reference")
    if a.out and a.out.exists():
        p.error("Tệp đã có, hãy đặt tên khác")
    if a.n0_deg is not None and not math.isfinite(a.n0_deg):
        p.error("Góc thử phải hữu hạn")
    sessions = []
    for folder in a.folders:
        try:
            sessions.append(audit(folder, a.return_flat, raw_folder=a.raw, rigid=a.rigid,
                                  holds=a.hold, motion=a.motion, n0_deg=a.n0_deg,
                                  reference=read_json(a.reference) if a.reference else None))
        except ERRORS as exc:
            sessions.append(failure(folder, exc))
    result = summarize(sessions, a.same_setup)
    try:
        if a.make_reference:
            current = sessions[0]
            if not current.get("raw_audit", {}).get("checked"):
                raise ValueError(current.get("error", "Cần raw đã kiểm để lập mẫu tham chiếu"))
            template = dict(hold=a.hold[0][0], hold_s=current["windows_s"][a.hold[0][0]],
                serial_sha256=current["serial_sha256"], independent_reference_confirmed=False,
                description="", source_type=None, frame=None, axes=None, unit="mm",
                uncertainty_mm=None, points_mm=[[None, None] for _ in range(8)])
            with a.make_reference.open("x", encoding="utf-8") as file:
                json.dump(template, file, ensure_ascii=False, indent=2, allow_nan=False)
            print("SAVED", a.make_reference, file=sys.stderr)
        body = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)
        if a.out:
            with a.out.open("x", encoding="utf-8") as stream:
                stream.write(body+"\n")
            print("SAVED", a.out)
            for r in sessions:
                if "error" not in r:
                    print(r["folder"], r["status"], "bias_policy=", r["bias_policy"], "raw_audit=", r["raw_audit"]["checked"],
                          "live_gui=", r["live"], "curve_Hz=", round(r["curve_coverage"]["rate_hz"], 3),
                          "return=", bool(r["return_by_frame"]), "origin=", r["sample_origin"])
                    if "rigid" in r:
                        for label in r["rigid"]["ordered_holds"]:
                            hold = r["static_holds"][label]
                            nodes = (hold["stillness"] or {}).get("nodes", {})
                            passed = sum(v["pass_gate"] and v["covers_hold"] for v in nodes.values())
                            print(" ", label, r["windows_s"][label], f"{passed}/8" if nodes else "N/A",
                                  "eligible=", hold["eligible"])
            print("Raw distinct:", result["distinct_audited_raw"])
        else:
            print(body)
    except ERRORS as exc:
        p.exit(1, f"Lỗi ghi báo cáo: {exc}\n")
    for row in sessions:
        if row.get("error"):
            print(row["folder"], row["error"], file=sys.stderr)
    return int(any("error" in r for r in sessions))


if __name__ == "__main__":
    raise SystemExit(main())
