"""Six-face, offset-only acceleration calibration for eight mounted BMI270s.

Fit and verification use different physical holds. All face directions refer
to the sensor frame. No scale, cross-axis or thermal compensation is fitted.
"""
import re

import numpy as np

FACES = ("+X", "-X", "+Y", "-Y", "+Z", "-Z")
START_S = 5
SLOT_S = 30
HOLD_START = 15
WINDOW_START = 17
WINDOW_END = 29
SECONDS = START_S + 2*len(FACES)*SLOT_S
SCHEMA = "tung.spi8.accel_offset.v1"
CS = (4, 8, 6, 7, 15, 16, 17, 18)
MANUAL_SCHEMA = "manual-six-face-v1"
RAW_FILES = ("serial.bin", "samples.csv", "report.json")


def manual_slot_label(slot):
    return ("FIT" if slot < 6 else "VERIFY") + " " + FACES[slot%6]


def manual_slot_prefix(slot):
    face = FACES[slot%6]
    return f"{'fit' if slot < 6 else 'verify'}_{slot%6+1:02d}_{'pos' if face[0]=='+' else 'neg'}{face[1].lower()}_a"


def manual_hash_keys(selected):
    """All 12 independently acquired, explicitly labelled face attempts."""
    if set(selected) != {manual_slot_label(i) for i in range(12)}:
        raise ValueError("Manual calibration needs all 12 selected faces")
    keys = set()
    for i in range(12):
        directory = selected[manual_slot_label(i)]
        if not isinstance(directory,str) or not re.fullmatch(manual_slot_prefix(i)+r"[0-9]{3,}",directory):
            raise ValueError("Manual calibration face/attempt mismatch")
        keys.update(directory+"/"+name for name in RAW_FILES)
    return keys


def slot_at(t):
    i = int((t-START_S)//SLOT_S)
    return i if t >= START_S and 0 <= i < 12 else None


def sample_slot(t):
    i = slot_at(t)
    if i is not None and WINDOW_START <= (t-START_S)%SLOT_S < WINDOW_END:
        return i
    return None


def cue(t):
    i = slot_at(t)
    if i is None:
        return "Chuẩn bị gá cứng, giữ yên — sắp bắt đầu +X."
    phase = "FIT" if i < 6 else "VERIFY"
    face = FACES[i%6]
    action = "XOAY VÀ KÊ" if (t-START_S)%SLOT_S < HOLD_START else "GIỮ YÊN, KHÔNG CHẠM"
    return f"{phase} {i%6+1}/6: {action} mặt {face} hướng lên (trục SENSOR)."


def face_stats(rows, face):
    """Rows: time s, ax..az raw, gx..gz raw; nominal +/-4g and +/-500dps."""
    a = np.asarray(rows, dtype=float)
    n = len(a)
    if a.shape != (n, 7) or n < 1140 or not np.isfinite(a).all():
        return dict(count=n, pass_gate=False, reason="insufficient/nonfinite data")
    dt = np.diff(a[:,0])
    span = a[-1,0]-a[0,0]
    if span < 11.5 or np.any(dt <= 0) or np.max(dt) > .05:
        return dict(count=n, span_s=float(span), pass_gate=False, reason="time coverage")
    if np.any((a[:,1:]==32767)|(a[:,1:]==-32768)):
        return dict(count=n, pass_gate=False, reason="raw saturation")
    acc, gyro = a[:,1:4]/8192., a[:,4:7]/65.536
    mean, gmean = acc.mean(axis=0), gyro.mean(axis=0)
    axis, sign = "XYZ".index(face[1]), (1 if face[0]=="+" else -1)
    truth = np.zeros(3); truth[axis] = sign
    cross = np.delete(mean,axis)
    static = (np.max(acc.std(axis=0)) <= .015 and
              np.max(np.linalg.norm(acc-mean,axis=1)) <= .06 and
              np.max(gyro.std(axis=0)) <= .15 and
              np.max(np.linalg.norm(gyro-gmean,axis=1)) <= 2. and
              np.linalg.norm(gmean) <= 3.)
    orientation = (.85 <= sign*mean[axis] <= 1.15 and
                   np.max(np.abs(cross)) <= .15 and .85 <= np.linalg.norm(mean) <= 1.15)
    return dict(count=n, span_s=float(span), mean_g=mean.tolist(),
                accel_std_g=acc.std(axis=0).tolist(), gyro_mean_dps=gmean.tolist(),
                gyro_std_dps=gyro.std(axis=0).tolist(), expected_g=truth.tolist(),
                static_gate=bool(static), face_gate=bool(orientation),
                pass_gate=bool(static and orientation))


class SixFace:
    def __init__(self):
        self.rows = [[[] for _ in CS] for _ in range(12)]

    def add(self, t, node, axes):
        slot = sample_slot(t)
        if slot is not None:
            self.rows[slot][node].append([t, *axes])

    def report(self):
        nodes = {}
        for node in range(8):
            fit = {f:face_stats(self.rows[j][node],f) for j,f in enumerate(FACES)}
            verify = {f:face_stats(self.rows[j+6][node],f) for j,f in enumerate(FACES)}
            result = dict(fit=fit, verify=verify, offset_g=None, pass_gate=False)
            nodes[f"N{node}"] = result
            if not all(r["pass_gate"] for r in [*fit.values(),*verify.values()]):
                continue
            b = np.array([(fit["+"+ax]["mean_g"][i]+fit["-"+ax]["mean_g"][i])/2
                          for i,ax in enumerate("XYZ")])
            # Report gain clues without applying a gain correction.
            span = [(fit["+"+ax]["mean_g"][i]-fit["-"+ax]["mean_g"][i])/2
                    for i,ax in enumerate("XYZ")]
            errors = []
            for f,r in verify.items():
                before = np.asarray(r["mean_g"])-np.asarray(r["expected_g"])
                corrected = np.asarray(r["mean_g"])-b
                after = corrected-np.asarray(r["expected_g"])
                r.update(before_error_g=before.tolist(), corrected_mean_g=corrected.tolist(),
                         after_error_g=after.tolist(),
                         norm_error_after_g=float(abs(np.linalg.norm(corrected)-1)))
                errors.append((before,after))
            before,after = np.asarray(errors).transpose(1,0,2)
            result.update(offset_g=b.tolist(), half_span_g=span,
                          before_rmse_g=float(np.sqrt(np.mean(before**2))),
                          after_rmse_g=float(np.sqrt(np.mean(after**2))),
                          max_abs_error_after_g=float(np.max(np.abs(after))),
                          pass_gate=bool(np.max(np.abs(b)) <= .15 and
                                         np.max(np.abs(after)) <= .10 and
                                         all(r["norm_error_after_g"]<=.05 for r in verify.values())))
        return dict(schema=SCHEMA, cs_gpio=list(CS), accel_range_g=4,
                    method="six-face offset only, separate verification holds",
                    nodes=nodes, all_nodes_pass=all(n["pass_gate"] for n in nodes.values()),
                    note="Physical axis/fixture accuracy is user confirmed; gates are engineering screening, not certified calibration.")


def validated_offsets(calibration):
    """Validate stored calibration object for use by both attitude filters."""
    if (calibration.get("schema")!=SCHEMA or calibration.get("cs_gpio")!=list(CS) or
        calibration.get("accel_range_g")!=4 or calibration.get("all_nodes_pass") is not True):
        raise ValueError("Need passed eight-node ±4g accel calibration with matching CS")
    nodes = calibration["nodes"]
    if set(nodes)!={f"N{i}" for i in range(8)}:
        raise ValueError("Calibration requires N0..N7")
    offsets=[]
    for i in range(8):
        n=nodes[f"N{i}"]
        offset=np.asarray(n["offset_g"],dtype=float)
        if (n["pass_gate"] is not True or offset.shape!=(3,) or
            not np.isfinite(offset).all() or np.max(np.abs(offset))>.15):
            raise ValueError(f"N{i}: invalid calibration offset")
        offsets.append(offset)
    return np.asarray(offsets)


def calibration_from_workflow(workflow, digest):
    if workflow.get("sample_origin")=="SYNTHETIC_ONLY":
        raise ValueError("Synthetic calibration cannot be applied to real sensors")
    if workflow.get("mode")!="accel-cal" or workflow.get("status")!="PASS":
        raise ValueError("Need PASS accel-cal workflow.json")
    if not workflow.get("gates") or not all(workflow["gates"].values()):
        raise ValueError("Failed calibration gates")
    hashes=workflow.get("raw_sha256",workflow.get("source_sha256",{}))
    selected=workflow.get("selected_attempts")
    manual=workflow.get("acquisition")==MANUAL_SCHEMA
    expected=manual_hash_keys(selected or {}) if manual else set(RAW_FILES)
    if set(hashes)!=expected or not all(
        isinstance(h,str) and re.fullmatch("[0-9a-f]{64}",h) for h in hashes.values()):
        raise ValueError("Calibration missing raw provenance")
    if manual and len({hashes[k] for k in expected if k.endswith("/serial.bin")})!=12:
        raise ValueError("Manual calibration must use 12 distinct raw captures")
    cal=workflow["analysis"]["accel_calibration"]
    validated_offsets(cal)
    result=dict(workflow_sha256=digest, raw_sha256=hashes, calibration=cal)
    if manual:
        result.update(acquisition=MANUAL_SCHEMA,selected_attempts=selected)
    return result
