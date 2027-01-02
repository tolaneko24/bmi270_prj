"""Offline-only sensitivity study for complete, aligned 190 or 240 s SPI8 demos.

Preserve production MEKF, CF, Q/R, initialization, gates and original files.
No orientation reset or end-pose feedback. Never imported by the live workflow.
"""
import argparse
import copy
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import spi8_workflow as w
import numpy as np
import kiem_tra_demo_bmi270 as qc
from attitude_ekf import AttitudeEKF
from spi8_bias import HeldBias, HOLD, CONTINUOUS
from spi8_time_align import ReadTimeAligner, DELAY_US

METHODS = ("MEKF", "CF", "hold_after_verify", "fit_only")
HOLDS = w.RIGID_HOLDS


def replay_node(args):
    """Independent node worker, rows in acquisition order, never fit the return."""
    rows, start, bias, axis = args
    node = w.LiveNode(bias, axis)
    fixed = HeldBias("fit_only")
    held = None
    quats = np.empty((len(rows), len(METHODS), 4))
    bias_z = np.empty((len(rows), 3))
    accepted = np.empty((len(rows), 3), dtype=bool)
    for i, row in enumerate(rows):
        t = (int(row[3]) - start) / 1e6
        if t >= w.VERIFY[1] and held is None:
            # Fork the live state immediately before the first post-VERIFY
            # prediction. All preceding measurements are identical by design.
            if node.ekf.previous is None:
                raise ValueError("Missing pre-VERIFY history")
            held = HeldBias("hold_after_verify")
            held.q, held.P = node.ekf.q.copy(), node.ekf.P.copy()
            held.bias_rad_s = node.ekf.bias_rad_s.copy()
            held.previous = copy.deepcopy(node.ekf.previous)
        original, cf, _, state = node.update(t, row[5:])
        acc, gyro = node.last_acc, node.last_gyro
        h = state if held is None else held.update(t, acc, gyro)
        f = fixed.update(t, acc, gyro)
        quats[i] = original, cf, node.aligned(h["q"]), node.aligned(f["q"])
        for j, sample in enumerate((state, h, f)):
            bias_z[i, j] = sample["residual_bias_dps"][2]
            accepted[i, j] = sample["accel_update_accepted"]
    return quats, bias_z, accepted


def inputs(folder):
    meta = qc.read_json(folder / "workflow.json")
    report = qc.read_json(folder / "report.json")
    if (meta.get("applied_accel_calibration") or "source_sha256" in meta or
            (meta["analysis"].get("time_alignment") or {}).get("method") != "read_time_slerp"):
        raise ValueError("Require original aligned SPI8 demo without optional accel calibration")
    start = report["start_mcu_us"]
    raw = np.loadtxt(folder / "samples.csv", delimiter=",", skiprows=1, dtype=np.int64)
    rows = raw[raw[:, 3] >= start + w.VERIFY[0]*1000000]
    tasks = [(rows[rows[:, 0] == n], start, meta["analysis"]["fit"][n]["gyro_mean_dps"],
              meta["layout"]["tangent_sensor_axes"][n]) for n in range(8)]
    return rows, tasks


def require_source(audit):
    if not (audit["eligible_for_window_checks"] and audit["derived_hashes_verified"]
            and audit["raw_audit"]["checked"] and not audit["curve_coverage"]["rejected"]
            and audit["live"] and not audit["replay"]):
        raise ValueError("Require complete audited live source, all frames valid")


def geometry(qs, distances):
    nodes = [dict(node_id=i, valid=True, q_ws=q, q_sc=(1, 0, 0, 0))
             for i, q in enumerate(qs)]
    world = w.reconstruct(nodes, distances)["points_m"]
    return np.asarray([world, w.pelvic_points(qs, distances)]) * 1000.


def aligned_curves(folder, rows, results, distances, policy=CONTINUOUS):
    """Use exactly the live evaluation instants and causal brackets for all arms."""
    aligners = [ReadTimeAligner(), ReadTimeAligner()]
    counts = [0]*8
    frames, times = [], []
    index = 0
    max_error = 0.
    with (folder / "curve.jsonl").open(encoding="utf-8-sig") as stream:
        for line in stream:
            record = json.loads(line)
            now = record["t_eval_us"]
            timing = record["time_alignment"]
            if record["status"] != "OK" or timing["target_us"] != now - DELAY_US:
                raise ValueError("Invalid or unsupported evaluation time")
            while index < len(rows) and rows[index, 3] <= now:
                n, us = int(rows[index, 0]), int(rows[index, 3])
                qs = results[n][0][counts[n]]
                aligners[0].add(n, us, qs[0], qs[1])
                aligners[1].add(n, us, qs[2], qs[3])
                counts[n] += 1
                index += 1
            frame = []
            for aligner in aligners:
                aligned = aligner.at(now)
                if not aligned or aligned["bounds_us"] != timing["bounds_us"]:
                    raise ValueError("Missing or mismatched SLERP bracket")
                for key in ("qs", "baselines"):
                    frame.append(geometry(aligned[key], distances))
            recorded = METHODS.index(HOLD) if policy == HOLD else 0
            for i, keys in ((recorded, ("points_m", "pelvis_points_m")),
                            (1, ("baseline_points_m", "pelvis_baseline_points_m"))):
                expected = np.array([record[key] for key in keys]) * 1000.
                if not np.allclose(frame[i], expected, rtol=0, atol=1e-5):
                    raise ValueError("Original MEKF/CF curve not reproduced")
                max_error = max(max_error, float(np.max(np.abs(frame[i] - expected))))
            frames.append(frame)
            times.append(record["t_s"])
    return np.asarray(times), np.asarray(frames), max_error


def slopes(t, values):
    return np.polyfit(t - t[0], values, 1)[0]


def describe(times, data, eligible, holds=HOLDS):
    # data: frame, world/N0, node, xyz. Compare means, never align to the end.
    t0, t1 = holds[:2], holds[-2:]
    first = (times >= t0[0]) & (times < t0[1])
    last = (times >= t1[0]) & (times < t1[1])
    result = {}
    for i, label in enumerate(("world", "N0")):
        points = data[:, i]
        a, b = points[first], points[last]
        result[label] = dict(
            return_metrics=qc.compare(a, b) if eligible else None,
            diagnostic_delta_y_mm=(b.mean(0) - a.mean(0))[:, 1].tolist(),
            diagnostic_end_y_rate_mm_s=slopes(times[last], b[:, :, 1]).tolist())
    result["world"]["shape"] = qc.shape_metrics(data[:, 0])
    for key, (a, b) in zip(("start", "middle", "end"), zip(holds[::2], holds[1::2])):
        result["world"][key] = qc.shape_metrics(data[(times >= a) & (times < b), 0])
    return result


def diagnostics(tasks, results, holds=HOLDS, seconds=qc.END):
    info = {name: dict(nodes=[], accepted=0, attempted=0) for name in METHODS}
    for (rows, start, _, _), (q, z, accepted) in zip(tasks, results):
        t = (rows[:, 3] - start) / 1e6
        verify = (t >= w.VERIFY[0]) & (t < w.VERIFY[1])
        demo = (t >= w.MOTION) & (t < seconds)
        end = (t >= holds[-2]) & (t < holds[-1])
        for i, name in enumerate(METHODS):
            yaw = w.to_euler(q[:, i])[:, 2]
            # Avoid Euler yaw at upright. Use only the two flat intervals.
            drift = abs((yaw[verify][-1] - yaw[verify][0] + 180) % 360 - 180)
            node = dict(verify_heading_drift_deg=float(drift),
                        end_yaw_rate_dps=float(slopes(t[end], yaw[end])))
            if name != "CF":
                col = (0, None, 1, 2)[i]
                node["end_mean_residual_bias_z_dps"] = float(z[end, col].mean())
                info[name]["accepted"] += int(accepted[demo, col].sum())
                info[name]["attempted"] += int(demo.sum())
            info[name]["nodes"].append(node)
    for v in info.values():
        v["verify_heading_ok"] = all(n["verify_heading_drift_deg"] <= 3 for n in v["nodes"])
        if not v["attempted"]:
            v["accepted"] = v["attempted"] = None
    return info


def analyze(folder, audit, rows, tasks, results):
    require_source(audit)
    distances = [mm / 1000 for mm in audit["layout"]["distances_mm"]]
    policy = audit.get("bias_policy", CONTINUOUS)
    times, data, error = aligned_curves(folder, rows, results, distances, policy)
    extended = audit.get("cue_profile") == w.LONG_PROFILE
    holds = w.LONG_HOLDS if extended else HOLDS
    stats = diagnostics(tasks, results, holds, w.LONG_SECONDS if extended else qc.END)
    if len(times) != audit["curve_coverage"]["frames"]:
        raise ValueError("Frame count mismatch")
    baseline = audit["gravity"]["phase_totals"]["demo_all"]
    recorded = stats[HOLD if policy == HOLD else "MEKF"]
    if (recorded["accepted"], recorded["attempted"]) != (baseline["accepted"], baseline["eligible"]):
        raise ValueError("Original gravity decisions not reproduced")
    for i, name in enumerate(METHODS):
        eligible = bool(audit["return_by_frame"]) and stats[name]["verify_heading_ok"]
        stats[name].update(describe(times, data[:, i], eligible, holds))
    return dict(folder=folder.name, holds_s=holds, recorded_bias_policy=policy, serial_sha256=audit["serial_sha256"],
                sample_origin=audit["sample_origin"], source_status=audit["status"],
                source_return_eligible=bool(audit["return_by_frame"]), raw_sha256=audit["raw_audit"]["raw_sha256"],
                source_derived_sha256=audit["derived_sha256"], workflow_sha256=audit["workflow_sha256"],
                frames=len(times), reproduced_max_abs_mm=error,
                stationary_nodes={k: sum(n["pass_gate"] and n["covers_hold"]
                                         for n in h["stillness"]["nodes"].values())
                                  for k, h in audit["static_holds"].items()},
                methods=stats)


def paired_summary(studies):
    """Only compare the same eligible trials across all methods."""
    if len({s["serial_sha256"] for s in studies}) != len(studies):
        raise ValueError("Trùng dữ liệu serial")
    if any(s["sample_origin"] != studies[0]["sample_origin"] for s in studies):
        raise ValueError("Không gộp dữ liệu có nguồn khác nhau")
    if len({tuple(s.get("holds_s", HOLDS)) for s in studies}) > 1:
        raise ValueError("Không gộp các lịch đo khác nhau")
    paired = [s for s in studies if all(
        s["methods"][m]["N0"]["return_metrics"] is not None for m in METHODS)]
    out = {"paired_folders": [s["folder"] for s in paired]}
    for name in METHODS:
        shifts = [s["methods"][name]["N0"]["return_metrics"]["N7_displacement_mm"] for s in paired]
        out[name] = dict(n=len(shifts),
                         N7_mean_mm=float(np.mean(shifts)) if shifts else None,
                         N7_sample_sd_mm=float(np.std(shifts, ddof=1)) if len(shifts) >= 2 else None)
    return out


def run(folders, confirm, same_setup, workers):
    studies, seen = [], set()
    setup = None
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for folder in folders:
            meta = qc.read_json(folder / "workflow.json")
            holds = w.LONG_HOLDS if w.demo_seconds(meta) == w.LONG_SECONDS else HOLDS
            if studies and studies[0]["holds_s"] != holds:
                raise ValueError("Tách phiên 190 và 240 s thành hai đợt phân tích")
            audit = qc.audit(folder, confirm=confirm, rigid=holds)
            require_source(audit)
            if audit["serial_sha256"] in seen:
                raise ValueError("Trùng dữ liệu serial")
            seen.add(audit["serial_sha256"])
            config = (audit["layout"], audit["cs_gpio"], audit["cue_profile"], audit["sample_origin"])
            if same_setup and setup is not None and config != setup:
                raise ValueError("Cấu hình giữa các lượt khác nhau")
            setup = config
            rows, tasks = inputs(folder)
            print(folder.name, "Đã kiểm dữ liệu gốc, đang chạy lại 8 node...", flush=True)
            results = list(pool.map(replay_node, tasks))
            study = analyze(folder, audit, rows, tasks, results)
            studies.append(study)
            for name, method in study["methods"].items():
                ret = method["N0"]["return_metrics"]
                value = f"{ret['N7_displacement_mm']:.3f} mm" if ret else "không chấm"
                print(f"  {name} | hồi vị N7 hệ N0 {value}", flush=True)
    return dict(schema="spi8.bias_study.v1", offline_only=True,
                note="Hồi vị tương đối trên cùng dữ liệu. Chưa có chuẩn ngoài, không chấm GUI.",
                confirmed_flat_return=confirm, confirmed_same_setup=same_setup,
                holds_s=studies[0]["holds_s"], sessions=studies,
                paired=paired_summary(studies) if same_setup and confirm else None)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folders", type=Path, nargs="+")
    parser.add_argument("--out", type=Path, required=True, help="Tệp JSON mới, ngoài thư mục đo")
    parser.add_argument("--workers", type=int, choices=range(1, 9), default=4)
    parser.add_argument("--return-flat", action="store_true", help="Xác nhận về cùng mốc và hướng cho mọi lượt")
    parser.add_argument("--same-setup", action="store_true", help="Xác nhận cùng gá và cách đo")
    a = parser.parse_args(argv)
    if a.out.exists() or any(a.out.resolve().is_relative_to(f.resolve()) for f in a.folders):
        parser.error("Chọn tệp mới ngoài các thư mục đo")
    try:
        result = run(a.folders, a.return_flat, a.same_setup, a.workers)
        payload = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)
        with a.out.open("x", encoding="utf-8") as stream:
            stream.write(payload + "\n")
        print("SAVED", a.out)
    except (ValueError, ArithmeticError, OSError, IndexError, KeyError, TypeError, np.linalg.LinAlgError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
