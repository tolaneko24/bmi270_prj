"""Interactive six-face calibration using 12 independent 30 s SPI8 captures."""
import argparse
import csv
import json
from pathlib import Path
import secrets
import time

from capture_spi_eight import BAUD, CS, CSV_FIELDS, capture
from spi8_accel_cal import (FACES, SixFace, WINDOW_START, WINDOW_END,
                            MANUAL_SCHEMA, RAW_FILES, face_stats,
                            manual_slot_label, manual_slot_prefix, manual_hash_keys,
                            calibration_from_workflow)
from spi8_workflow import sha, write_json, transport_gates, audit_source

SECONDS = 30  # Existing firmware minimum, no firmware change.
FACE_WINDOW = (WINDOW_START, WINDOW_END)  # Same 12 s window as timed method.


def read_face(path, report, slot):
    """Use only the predeclared hold window, retaining every captured raw row."""
    start = report["start_mcu_us"]
    counts = [0]*8
    rows = [[] for _ in CS]
    last = None
    with (path/"samples.csv").open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if tuple(reader.fieldnames)!=CSV_FIELDS:
            raise ValueError("CSV schema mismatch")
        for row in reader:
            n,cs,seq,us,tick,*axes = (int(row[k]) for k in CSV_FIELDS)
            if (not 0<=n<8 or cs!=CS[n] or seq!=counts[n]+1 or
                not start<=us<start+SECONDS*1_000_000 or (last is not None and us<last)):
                raise ValueError("Face CSV identity/sequence/clock mismatch")
            counts[n]+=1
            last=us
            t=(us-start)/1e6
            if FACE_WINDOW[0]<=t<FACE_WINDOW[1]:
                rows[n].append([t,*axes])
    if counts!=report["run_end"]["counts"]:
        raise ValueError("Face count mismatch")
    return rows, [face_stats(r,FACES[slot%6]) for r in rows]


def face_attempt(port, path, slot):
    import serial
    with serial.Serial(port,BAUD,timeout=.15,write_timeout=2) as ser:
        time.sleep(2)
        ser.reset_input_buffer()
        report=capture(ser,path,secrets.randbits(32),seconds=SECONDS,
                       serial_error=serial.SerialException)
    hashes={name:sha(path/name) for name in RAW_FILES}
    gates=transport_gates(report)
    record=dict(mode="harness",layout=None,status="PASS" if all(gates.values()) else "FAIL",
                gates=gates,raw_sha256=hashes,face=manual_slot_label(slot))
    write_json(path/"workflow.json",record)
    rows,stats=read_face(path,report,slot) if all(gates.values()) else (None,[])
    return rows, stats, gates, hashes, report.get("error")


def summary(cal, selected, attempts):
    result=cal.report()
    passed=len(selected)==12 and result["all_nodes_pass"]
    hashes={f"{name}/{f}":h for name in selected.values()
            for f,h in attempts[name]["raw_sha256"].items()}
    if len(selected)==12 and set(hashes)!=manual_hash_keys(selected):
        raise ValueError("Manual calibration provenance mismatch")
    if passed and len({h for k,h in hashes.items() if k.endswith("/serial.bin")})!=12:
        raise ValueError("Repeated raw capture")
    return dict(mode="accel-cal",acquisition=MANUAL_SCHEMA,status="PASS" if passed else "FAIL",
                gates=dict(raw_transport=len(selected)==12,accel_six_face_8=bool(passed),
                           all_selected_faces_pass=len(selected)==12),
                analysis=dict(accel_calibration=result),
                selected_attempts=selected,raw_sha256=hashes,attempts=attempts,
                hold_window_s=list(FACE_WINDOW),requested_seconds_per_face=SECONDS,
                note="Independent measured holds, engineering screening only; no certified fixture truth.")


def explain_failed(stats,gates):
    if not all(gates.values()):
        print("FAIL transport:", [k for k,v in gates.items() if not v],flush=True)
    for n,v in enumerate(stats):
        if v["pass_gate"]:continue
        mean=v.get("mean_g")
        print(f"N{n}: hướng={v.get('face_gate')}, tĩnh={v.get('static_gate')}, "
              f"mean g={None if mean is None else [round(x,3) for x in mean]}, "
              f"gyro std={v.get('gyro_std_dps')}, {v.get('reason','')}",flush=True)


def collect(port,out):
    out.mkdir(parents=True,exist_ok=False)
    cal=SixFace()
    selected,attempts={},{}

    def save():
        result=summary(cal,selected,attempts)
        write_json(out/"workflow.json",result)
        return result

    def acquire(slot):
        label=manual_slot_label(slot)
        prefix=manual_slot_prefix(slot)
        while True:
            print(f"\n{label} — Kê dải thật thẳng và chắc, trục SENSOR {FACES[slot%6]} hướng lên.",flush=True)
            print("Không giới hạn thời gian đổi tư thế. Bỏ tay; giữ nguyên tới SAVED.",flush=True)
            choice=input("Sẵn sàng? ENTER để đo 30 s, Q để dừng: ").strip().lower()
            if choice=="q":return False
            if choice:continue
            i=1
            while (out/f"{prefix}{i:03d}").exists():i+=1
            name=f"{prefix}{i:03d}"
            rows,stats,gates,hashes,error=face_attempt(port,out/name,slot)
            passed=all(gates.values()) and len(stats)==8 and all(v["pass_gate"] for v in stats)
            attempts[name]=dict(slot=label,pass_gate=bool(passed),transport_gates=gates,
                                faces=stats,raw_sha256=hashes,error=error)
            if passed:
                cal.rows[slot]=rows
                selected[label]=name
                save()
                print(f"SAVED {label}: PASS 8/8. Được phép chuyển tư thế.",flush=True)
                return True
            save()
            print(f"SAVED {label}: FAIL — dữ liệu giữ nguyên, thử lại mặt này.",flush=True)
            explain_failed(stats,gates)
            if error=="cancelled by operator":return False

    try:
        for slot in range(12):
            if not acquire(slot):return 1
        while True:
            r=save()
            if r["status"]=="PASS":
                print("SAVED:",out/"workflow.json","PASS — dùng với --accel-cal",flush=True)
                return 0
            print("12 mặt đã đạt tĩnh/hướng, nhưng kiểm offset/VERIFY độc lập FAIL.",flush=True)
            for n,d in r["analysis"]["accel_calibration"]["nodes"].items():
                if not d["pass_gate"]:
                    print(n,"offset",d["offset_g"],"max residual g",d.get("max_abs_error_after_g"),
                          "verify lỗi:",[f for f,v in d["verify"].items() if
                            v.get("norm_error_after_g",0)>.05 or
                            max(map(abs,v.get("after_error_g",[0])))>.10],flush=True)
            choice=input("Nhập mặt muốn đo lại (ví dụ VERIFY +X hoặc FIT -Z), Q để lưu FAIL: ").strip().upper()
            if choice=="Q":return 1
            labels=[manual_slot_label(i) for i in range(12)]
            if choice in labels:
                if not acquire(labels.index(choice)):return 1
    except (KeyboardInterrupt,EOFError):
        print("\nDừng. Các mặt đã đo và file gốc được giữ.",flush=True)
        return 1
    finally:
        save()


def replay(source,out):
    original=json.loads((source/"workflow.json").read_text(encoding="utf-8"))
    if original.get("acquisition")!=MANUAL_SCHEMA:
        raise ValueError("Need manual calibration folder")
    selected=original["selected_attempts"]
    attempts=original["attempts"]
    cal=SixFace()
    for slot in range(12):
        label=manual_slot_label(slot)
        if label not in selected:continue
        name=selected[label]
        if not name.startswith(manual_slot_prefix(slot)) or not name[len(manual_slot_prefix(slot)):].isdigit():
            raise ValueError("Invalid face path")
        path=source/name
        if not attempts[name]["pass_gate"] or attempts[name]["slot"]!=label:
            raise ValueError("Selected face was not passed")
        for f,h in attempts[name]["raw_sha256"].items():
            if f not in RAW_FILES or sha(path/f)!=h or original["raw_sha256"].get(name+"/"+f)!=h:
                raise ValueError("Changed raw face: "+name)
        report=audit_source(path,"harness",None)
        if not all(transport_gates(report).values()):
            raise ValueError("Transport fail in selected face")
        rows,stats=read_face(path,report,slot)
        if not all(v["pass_gate"] for v in stats):
            raise ValueError("Selected face fails on replay")
        cal.rows[slot]=rows
    result=summary(cal,selected,attempts)
    if result["status"]=="PASS":
        calibration_from_workflow(result,"0"*64)
    if result["status"]!=original["status"] or result["raw_sha256"]!=original["raw_sha256"]:
        raise ValueError("Manual calibration verdict or provenance changed")
    out.mkdir(parents=True,exist_ok=False)
    result["source"]=str(source)
    if original.get("sample_origin")=="SYNTHETIC_ONLY":
        result["sample_origin"]="SYNTHETIC_ONLY"
    write_json(out/"workflow.json",result)
    print("SAVED:",out/"workflow.json",result["status"])
    return int(result["status"]!="PASS")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port",default="COM5")
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--replay",type=Path,help="Offline audit of a completed manual calibration folder")
    a=p.parse_args()
    try:
        return replay(a.replay,a.out) if a.replay else collect(a.port,a.out)
    except (ValueError,OSError,KeyError) as exc:
        p.exit(1,f"FAIL: {exc}\n")


if __name__=="__main__":
    raise SystemExit(main())
