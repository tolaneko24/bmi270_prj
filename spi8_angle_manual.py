"""Manual, independently referenced static tilt pilot; existing RUN8 firmware.

Record only while operating the fixture. Replay preserves all transitions for
MEKF/CF, but scores only operator-marked, independently measured stable windows.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import queue
import secrets
import threading
import time

import spi8_workflow as w
import numpy as np
from capture_spi_eight import BAUD, CS, CS_N0_GPIO9, capture
from spi8_accel_cal import calibration_from_workflow

SCHEMA = "tung.spi8.manual-angle.v1"
RAW = ("serial.bin", "samples.csv", "report.json")
ROOT = Path(__file__).resolve().parent
DEFAULT_LAYOUT = ROOT / "manual_angle_config" / "layout.json"
DEFAULT_CAL = ROOT / "manual_angle_config" / "accel_calibration_workflow.json"
DEFAULT_SNAPSHOT = ROOT / "manual_angle_config" / "accel_offset_snapshot.json"
SNAPSHOT_SCHEMA = "tung.spi8.manual-angle-calibration-snapshot.v1"
SETTLE, SCORE_END, HOLD = 2., 8., 10.

def load_calibration(path=None):
    # Explicit user file (or exact original in the standalone ZIP) always wins.
    if path is not None or DEFAULT_CAL.is_file():
        chosen=path if path is not None else DEFAULT_CAL
        return calibration_from_workflow(json.loads(chosen.read_text(encoding="utf-8")),w.sha(chosen))
    # Git carries only operational offset/provenance, not the original measurement file.
    snapshot=json.loads(DEFAULT_SNAPSHOT.read_text(encoding="utf-8"))
    digest=snapshot["source_workflow_sha256"]
    if snapshot.get("schema")!=SNAPSHOT_SCHEMA or not isinstance(digest,str) or len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest):
        raise ValueError("Invalid stored offset snapshot")
    cal=calibration_from_workflow(snapshot["workflow_summary"],digest)
    cal["offset_snapshot_sha256"]=w.sha(DEFAULT_SNAPSHOT)
    cal["offset_snapshot_schema"]=SNAPSHOT_SCHEMA
    return cal

def axis_sign_hint(axis):
    if axis=="x":
        return "Nhìn từ N0 về N7: nâng cạnh TRÁI = góc +X; nâng cạnh PHẢI = góc -X."
    if axis=="y":
        return "Nâng đầu N0 = góc +Y; nâng đầu N7 = góc -Y."
    raise ValueError("Unknown manual angle axis")

def number(value):
    result = float(value.strip().replace(",", "."))
    if not math.isfinite(result) or abs(result) > 80:
        raise ValueError("Góc phải hữu hạn trong [-80,80] độ; dùng dấu +/-.")
    return result

def window(mark, angle):
    return dict(mark_s=mark, start_s=mark+SETTLE, end_s=mark+SCORE_END,
                hold_until_s=mark+HOLD, reference_deg=angle)

def validate_windows(windows, seconds):
    if type(seconds) is not int or not 180 <= seconds <= 600 or not isinstance(windows, list):
        raise ValueError("Invalid manual duration/windows")
    previous = w.MOTION
    for i, p in enumerate(windows):
        if not isinstance(p, dict) or set(p) != set(window(0., 0.)):
            raise ValueError("Invalid marker schema")
        if any(type(v) not in (int,float) or not math.isfinite(v) for v in p.values()):
            raise ValueError("Invalid marker values")
        angle, t = p["reference_deg"], p["mark_s"]
        if abs(angle)>80 or (i==0 and abs(angle)>3):
            raise ValueError("First reference must be near flat (within 3°); angles within ±80°")
        if t<previous or p["hold_until_s"]>seconds-1 or p!=window(t,angle):
            raise ValueError("Overlapping, truncated or altered manual window")
        previous=p["hold_until_s"]
    return windows

class CaptureClock:
    def __init__(self):
        self.start=None
        self.t=0.
        self.done=threading.Event()
        self.stop=threading.Event()
        self.lock=threading.Lock()

    def started(self, start):
        with self.lock:
            self.start=start

    def batch(self, rows):
        with self.lock:
            self.t=(rows[-1][3]-self.start)/1e6

    def now(self):
        with self.lock:
            return self.t

    def wait_until(self, target):
        while not self.done.is_set():
            if self.now()>=target:
                return True
            self.done.wait(.15)
        return self.now()>=target

    def prompt(self, message):
        answers=queue.Queue(maxsize=1)
        def read():
            try:
                answers.put(input(message))
            except (EOFError, KeyboardInterrupt):
                answers.put("done")
        threading.Thread(target=read,daemon=True).start()
        while not self.done.is_set():
            try:
                return answers.get(timeout=.15)
            except queue.Empty:
                pass
        return None

def capture_manual(a):
    import serial
    if not 180<=a.seconds<=600:
        raise ValueError("--seconds must be 180..600")
    if a.out.exists():
        raise FileExistsError(a.out)
    layout=w.read_layout(a.layout)
    cal=load_calibration(a.accel_cal)
    print("ACC offset calibration source:",cal["workflow_sha256"],flush=True)
    cs=CS_N0_GPIO9 if a.n0_cs9 else CS
    if a.n0_cs9 and not a.same_physical_nodes:
        raise ValueError("Alternate CS9 needs --same-physical-nodes and confirmed unchanged modules/mounting")
    if a.uncertainty_deg is not None and (not math.isfinite(a.uncertainty_deg) or a.uncertainty_deg<0):
        raise ValueError("Reference uncertainty must be finite and nonnegative")
    clock=CaptureClock()
    shared={}
    marked=[]
    def receive():
        try:
            with serial.Serial(a.port,BAUD,timeout=.15,write_timeout=2) as port:
                time.sleep(2)
                port.reset_input_buffer()
                shared["raw"]=capture(port,a.out,secrets.randbits(32),seconds=a.seconds,
                    on_start=clock.started,on_batch=clock.batch,stop_event=clock.stop,
                    serial_error=serial.SerialException,cs_map=cs)
        except Exception as exc:
            shared["error"]=str(exc)
        finally:
            clock.done.set()
    print(f"Trục {a.axis.upper()}, tổng {a.seconds}s. Tất cả 8 node thẳng, +Z lên, nằm phẳng. Không chạm 130s đầu.",flush=True)
    print(axis_sign_hint(a.axis),flush=True)
    worker=threading.Thread(target=receive,daemon=True)
    worker.start()
    try:
        last=-1
        while not clock.done.is_set() and clock.now()<w.MOTION:
            t=clock.now()
            stage=int(t//10)
            if stage!=last:
                print(f"[{t:5.1f}/130s] GIỮ YÊN — FIT (5–65s), VERIFY (65–125s).",flush=True)
                last=stage
            clock.done.wait(.2)
        while not clock.done.is_set():
            remaining=a.seconds-clock.now()
            if remaining<HOLD+2:
                print("Hết thời gian cho mốc mới; giữ yên đến SAVED.",flush=True)
                break
            message=(f"\nMốc {len(marked)+1} | còn ~{remaining:.0f}s. "
                     + ("GIỮ PHẲNG và đọc góc thực của thước. " if not marked else
                        "Kê vật tùy ý, đo góc thực, đặt thước không làm rung gá. "+axis_sign_hint(a.axis)+" ")
                     + "Nhập góc có dấu (vd -12.5), hoặc done: ")
            value=clock.prompt(message)
            if value is None or value.strip().lower() in ("done","xong","q"):
                break
            try:
                angle=number(value)
                if not marked and abs(angle)>3:
                    raise ValueError("Mốc đầu cần gần phẳng (±3°). Đọc thước lại, không tự gán 0.")
                # Mark against MCU time, never host wall clock. Allow a buffer for
                # in-flight serial data before scoring.
                mark=max(clock.now()+.25,marked[-1]["hold_until_s"] if marked else w.MOTION)
                p=window(mark,angle)
                validate_windows(marked+[p],a.seconds)
            except ValueError as e:
                print("Chưa ghi mốc:",e,flush=True)
                continue
            print(f"ĐÃ NHẬN {angle:+g}°. GIỮ YÊN 10 giây, không chạm gá.",flush=True)
            if not clock.wait_until(p["hold_until_s"]):
                print("Mốc chưa hoàn thành, không tính.",flush=True)
                break
            marked.append(p)
            print(f"ĐÃ LƯU MỐC {len(marked)} — có thể kê vật khác.",flush=True)
        if not clock.done.is_set():
            print("Hoàn tất nhập mốc. Đợi tự kết thúc theo thời lượng firmware; giữ yên.",flush=True)
            while not clock.done.wait(1):
                pass
    except KeyboardInterrupt:
        clock.stop.set()
    finally:
        worker.join()
    if not a.out.is_dir():
        raise RuntimeError(shared.get("error","No raw folder created"))
    raw=shared.get("raw",{})
    validate_windows(marked,a.seconds)
    manifest=dict(schema=SCHEMA,axis=a.axis,reference_method="independent protractor, operator-entered signed readings",
        uncertainty_deg=a.uncertainty_deg,requested_seconds=a.seconds,windows=marked)
    w.write_json(a.out/"manual_angles.json",manifest)
    raw_hashes={f:w.sha(a.out/f) for f in RAW if (a.out/f).is_file()}
    meta=dict(mode="angle-"+a.axis,manual_angle_schema=SCHEMA,requested_seconds=a.seconds,
        layout=layout,applied_accel_calibration=cal,cs_gpio=list(cs),
        same_physical_nodes_confirmed=a.same_physical_nodes,
        raw_sha256=raw_hashes,manual_angles_sha256=w.sha(a.out/"manual_angles.json"),
        status="PENDING_REPLAY" if raw.get("status")=="complete" and marked else "FAIL",
        error=shared.get("error",raw.get("error")),
        note="Reference readings retained; raw transport only, no angle accuracy or stillness acceptance until replay.")
    w.write_json(a.out/"workflow.json",meta)
    print(f"SAVED: {a.out} | {meta['status']} | {len(marked)} mốc hoàn chỉnh. Gửi cả thư mục (ZIP).",flush=True)
    return int(meta["status"]!="PENDING_REPLAY")

def signed_difference(a,b):
    return (a-b+180)%360-180

def stillness(rows,bias,offset):
    a=np.asarray(rows,dtype=float)
    if a.ndim!=2 or len(a)<570 or a[-1,0]-a[0,0]<5.8 or np.max(np.diff(a[:,0]))>.025 or np.min(np.diff(a[:,0]))<=0:
        return dict(pass_gate=False,count=len(rows),reason="insufficient samples/span or gap >25 ms")
    acc=a[:,1:4]/w.COUNTS_PER_G-offset
    gyro=a[:,4:7]/w.COUNTS_PER_DPS-bias
    norm=np.linalg.norm(acc,axis=1)
    mean=gyro.mean(axis=0)
    ok=(abs(float(norm.mean())-1)<=.05 and norm.std()<=.01
        and np.max(gyro.std(axis=0))<=.15 and np.max(np.abs(mean))<=.30
        and np.max(np.linalg.norm(gyro-mean,axis=1))<=2.
        and np.max(np.linalg.norm(acc-acc.mean(axis=0),axis=1))<=.05)
    return dict(pass_gate=bool(ok),count=len(a),acc_norm_mean_g=float(norm.mean()),
                acc_norm_std_g=float(norm.std()),gyro_mean_corrected_dps=mean.tolist(),
                gyro_std_dps=gyro.std(axis=0).tolist())

def score_manual(source, raw, analyzer, windows, manifest, result):
    rows=[[[] for _ in range(8)] for _ in windows]
    with (source/"samples.csv").open(newline="",encoding="utf-8") as f:
        for row in csv.reader(f):
            if row[0]=="node":
                continue
            node,_,_,us,_,*axes=map(int,row)
            t=(us-raw["start_mcu_us"])/1e6
            for i,p in enumerate(windows):
                if p["start_s"]<=t<p["end_s"]:
                    rows[i][node].append([t,*axes])
                    break
    axis=0 if manifest["axis"]=="x" else 1
    poses=[]
    for i,p in enumerate(windows):
        values=result["analysis"]["poses"].get(str(i))
        qc=[stillness(series,np.asarray(analyzer.fit_report[j]["gyro_mean_dps"]),analyzer.accel_offsets[j])
            for j,series in enumerate(rows[i])] if analyzer.fit_report else []
        eligible=(result["status"]=="PASS" and len(qc)==8 and all(q["pass_gate"] for q in qc)
                  and bool(values) and values["count"]>=100)
        entry=dict(**p,pose=i,eligible=eligible,stillness=qc,aligned_frame_count=values["count"] if values else 0)
        if values:
            for label in ("ekf","baseline"):
                v=[a[axis] for a in values[label+"_angles"]]
                entry[label+"_angles_deg"]=v
                entry[label+"_errors_deg"]=[signed_difference(angle,p["reference_deg"]) for angle in v]
        poses.append(entry)
    good=[p for p in poses if p["eligible"]]
    metrics={}
    if good:
        for label in ("ekf","baseline"):
            e=np.array([p[label+"_errors_deg"] for p in good])
            metrics[label]=dict(rmse_deg=float(np.sqrt(np.mean(e**2))),max_abs_deg=float(np.max(np.abs(e))))
    # Partial/cross-check only: no formal S09 PASS based on arbitrary pose count or unknown gauge accuracy.
    reference_u=manifest["uncertainty_deg"]
    return dict(status="PILOT_COMPARISON" if good else "NO_VALID_POSES",
        mode="angle-"+manifest["axis"],manual_angle_schema=SCHEMA,reference_uncertainty_deg=reference_u,
        valid_poses=len(good), total_poses=len(poses),metrics=metrics,poses=poses,
        note="Static pilot only: absolute angles vs independently entered protractor; no fixed-angle S09 gate. "
             "Unknown reference uncertainty must remain unknown. Dynamic transitions retained but not scored.",
        source_hashes={name:w.sha(source/name) for name in (*RAW,"manual_angles.json","workflow.json")})

def replay_manual(a):
    source=a.source
    meta=json.loads((source/"workflow.json").read_text(encoding="utf-8"))
    manifest=json.loads((source/"manual_angles.json").read_text(encoding="utf-8"))
    if (meta.get("manual_angle_schema")!=SCHEMA or manifest.get("schema")!=SCHEMA
        or meta.get("manual_angles_sha256")!=w.sha(source/"manual_angles.json")
        or manifest.get("axis") not in ("x","y") or meta.get("mode")!="angle-"+manifest["axis"]
        or meta.get("requested_seconds")!=manifest.get("requested_seconds")):
        raise ValueError("Manual session/marker provenance mismatch")
    u=manifest["uncertainty_deg"]
    if u is not None and (type(u) not in (float,int) or not math.isfinite(u) or u<0):
        raise ValueError("Invalid reference uncertainty")
    windows=validate_windows(manifest["windows"],manifest["requested_seconds"])
    if not windows:
        raise ValueError("No complete marked window")
    layout=meta["layout"]
    # Validate persisted layout via same core validator before creating output.
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"layout.json"; w.write_json(p,layout); w.read_layout(p)
    cal=meta["applied_accel_calibration"]
    if tuple(meta.get("cs_gpio",CS))==CS_N0_GPIO9 and not meta.get("same_physical_nodes_confirmed"):
        raise ValueError("Same physical nodes must be confirmed for CS9")
    a.out.mkdir(parents=True,exist_ok=False)
    analyzer=w.Analyzer(meta["mode"],layout,a.out,accel_cal=cal,align_time=True,
        manual_windows=windows,duration_override=manifest["requested_seconds"])
    analyzer.open()
    try:
        raw=w.replay_rows(source,analyzer)
    finally:
        analyzer.close()
    result=w.finalize(meta["mode"],a.out,raw,analyzer,dict(source=str(source),
        expected_rows=sum(raw["run_end"]["counts"]),source_sha256={f:w.sha(source/f) for f in RAW},
        layout=layout,live=False,applied_accel_calibration=cal,manual_angle_schema=SCHEMA,
        manual_angles_sha256=w.sha(source/"manual_angles.json"),cs_gpio=meta["cs_gpio"],
        same_physical_nodes_confirmed=meta.get("same_physical_nodes_confirmed",False),
        **({"sample_origin":meta["sample_origin"]} if "sample_origin" in meta else {})))
    scored=score_manual(source,raw,analyzer,windows,manifest,result)
    if meta.get("sample_origin")=="SYNTHETIC_ONLY":
        scored["sample_origin"]="SYNTHETIC_ONLY"
    w.write_json(a.out/"angle_comparison.json",scored)
    with (a.out/"angle_comparison.csv").open("x",newline="",encoding="utf-8") as f:
        writer=csv.writer(f)
        writer.writerow(["pose","reference_deg","node","static_eligible","MEKF_deg","MEKF_error_deg","CF_deg","CF_error_deg"])
        for p in scored["poses"]:
            for n in range(8):
                writer.writerow([p["pose"]+1,p["reference_deg"],f"N{n}",p["eligible"],
                    *[p.get(k,[None]*8)[n] for k in ("ekf_angles_deg","ekf_errors_deg","baseline_angles_deg","baseline_errors_deg")]])
    print(f"SAVED comparison: {scored['valid_poses']}/{scored['total_poses']} static windows eligible.")
    return int(scored["status"]=="NO_VALID_POSES")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    r=sub.add_parser("run")
    r.add_argument("--axis",choices=("x","y"),required=True)
    r.add_argument("--port",default="COM5")
    r.add_argument("--seconds",type=int,default=420)
    r.add_argument("--out",type=Path,required=True)
    r.add_argument("--layout",type=Path,default=DEFAULT_LAYOUT)
    r.add_argument("--accel-cal",type=Path,help="Original PASS calibration workflow; default uses bundled verified offset configuration")
    r.add_argument("--uncertainty-deg",type=float)
    r.add_argument("--n0-cs9",action="store_true")
    r.add_argument("--same-physical-nodes",action="store_true")
    r=sub.add_parser("replay")
    r.add_argument("--source",type=Path,required=True)
    r.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    try:
        return capture_manual(a) if a.cmd=="run" else replay_manual(a)
    except (ValueError,OSError,RuntimeError,KeyError) as exc:
        p.exit(1,f"FAIL: {exc}\n")

if __name__=="__main__":
    raise SystemExit(main())
