"""Quick per-box mounting screening; SPI8 session firmware, 30 s, one selected CS.

The gravity-based tilt is apparent tilt, not calibrated mechanical angle. An
independent level surface and visual axis/retention checks remain necessary.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import secrets
import statistics
import time

from capture_spi_eight import BAUD, CS, capture, add_cs_option, selected_cs_map

# Cues use MCU read time, with explicit transition/motion exclusion.
WINDOWS = {"before": (5, 12), "loaded": (16, 20), "after": (24, 30)}
TILT_TARGET_DEG = 2.
HIGH_TILT_REVIEW_DEG = 5.
SHIFT_TARGET_DEG = .5


def magnitude(v):
    return math.sqrt(sum(x*x for x in v))


def vector_mean(series):
    return [statistics.fmean(c) for c in zip(*series)]


def direction_change(a,b):
    cross = (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
    return math.degrees(math.atan2(magnitude(cross),sum(x*y for x,y in zip(a,b))))


def cue(t):
    if t < 5:
        return "ĐẶT ĐÁY HỘP YÊN TRÊN MẶT PHẲNG, KHÔNG CHẠM PCB."
    if t < 12:
        return "ĐO TRƯỚC — không chạm dây."
    if t < 16:
        return "GIỮ ĐÁY HỘP CỐ ĐỊNH; nhẹ nhàng đưa dây ra tư thế có lực kéo nhỏ, không giật."
    if t < 20:
        return "GIỮ TƯ THẾ DÂY, giữ đáy hộp yên; không kéo mạnh thêm."
    if t < 24:
        return "THẢ DÂY NHẸ NHÀNG, vẫn giữ đáy hộp cố định."
    return "ĐO SAU — để yên đến SAVED."


def window_stats(rows, start, interval):
    lo,hi=interval
    chosen=[r for r in rows if lo <= (r[3]-start)/1e6 < hi]
    n=len(chosen)
    span=(chosen[-1][3]-chosen[0][3])/1e6 if n>=2 else 0.
    if n<math.ceil(.90*100*(hi-lo)) or span<hi-lo-.25:
        return dict(count=n,span_s=span,stillness_gate=False,error="Insufficient window samples/span")
    acc=[[x/8192. for x in r[5:8]] for r in chosen]
    gyro=[[x/65.536 for x in r[8:11]] for r in chosen]
    mean=vector_mean(acc)
    gyro_mean=vector_mean(gyro)
    norms=[magnitude(a) for a in acc]
    mean_norm=statistics.fmean(norms)
    norm_std=statistics.pstdev(norms)
    acc_std=[statistics.pstdev(c) for c in zip(*acc)]
    gyro_std=[statistics.pstdev(c) for c in zip(*gyro)]
    acc_peak=max(magnitude([v-m for v,m in zip(a,mean)]) for a in acc)
    gyro_peak=max(magnitude([v-m for v,m in zip(g,gyro_mean)]) for g in gyro)
    if magnitude(mean)<1e-9:
        return dict(count=n,span_s=span,stillness_gate=False,error="Zero mean acceleration")
    ax,ay,az=mean
    still=(.95<=mean_norm<=1.05 and norm_std<=.01 and
           max(acc_std)<=.01 and acc_peak<=.05 and max(gyro_std)<=.15 and gyro_peak<=2.)
    return dict(count=n,span_s=span,mean_acc_g=mean,acc_norm_mean_g=mean_norm,
                acc_norm_std_g=norm_std,acc_std_g=acc_std,acc_peak_deviation_g=acc_peak,
                gyro_mean_dps=gyro_mean,gyro_std_dps=gyro_std,gyro_peak_deviation_dps=gyro_peak,
                apparent_roll_deg=math.degrees(math.atan2(ay,az)),
                apparent_pitch_deg=math.degrees(math.atan2(-ax,math.hypot(ay,az))),
                apparent_tilt_deg=math.degrees(math.atan2(math.hypot(ax,ay),az)),
                stillness_gate=still)


def transport_gates(rows, raw, node, cs_map=CS):
    n=raw.get("nodes",{}).get(f"N{node}",{})
    return dict(raw_complete=raw.get("status")=="complete" and raw.get("mount_node")==node,
        rate_95_to_105=95<=(n.get("observed_read_hz") or 0)<=105,
        p95_gap_le_15ms=n.get("p95_read_gap_ms") is not None and n["p95_read_gap_ms"]<=15,
        max_gap_le_25ms=n.get("max_read_gap_ms") is not None and n["max_read_gap_ms"]<=25,
        counter_no_repeat=n.get("zero_sensor_counter_deltas")==0,
        no_rails=n.get("saturated_rows")==0,
        rows_match=len(rows)==n.get("records") and all(r[0]==node and r[1]==cs_map[node] for r in rows))



def electrical_cue(t):
    if t<5: return "Đặt module mặt +Z hướng lên, giữ yên."
    if t<12: return "Đo tĩnh — không chạm module."
    if t<16: return "Nghiêng gần 45–90° quanh X, nhẹ nhàng, không giật dây."
    if t<20: return "Nghiêng gần 45–90° quanh Y."
    if t<25: return "Quay chậm quanh Z rồi đặt module nằm yên."
    return "Giữ yên tới khi lưu xong."


def evaluate_electrical(rows, raw, node, cs_map=CS):
    """Screen communication, static behavior and six-axis response after soldering."""
    gates=transport_gates(rows,raw,node,cs_map)
    result=dict(schema="tung.spi8.post_solder_screen.v1",node=node,cs_gpio=cs_map[node],
                transport_gates=gates,
                interpretation="Functional screening on one node. No calibrated angle, bias or mounting acceptance.")
    if not all(gates.values()):
        result.update(status="FAIL_TRANSPORT",action="Kiểm lại nguồn, mối hàn, chạm chân, dây và CS.",
                      raw_error=raw.get("error"),run_end=raw.get("run_end"))
        return result
    start=raw["start_mcu_us"]
    # Independent static windows before/after moving all three axes.
    static={"before":window_stats(rows,start,(5,12)),"after":window_stats(rows,start,(26,30))}
    result["windows"]=static
    if not all(v["stillness_gate"] for v in static.values()):
        result.update(status="RETEST_STATIC",action="Kiểm hai đoạn giữ yên; nếu đã giữ yên thật mà vẫn lỗi, kiểm lại cảm biến.")
        return result
    motion=[row for row in rows if 12<=(row[3]-start)/1e6<25]
    if len(motion)<1100:
        result.update(status="RETEST_MOTION",action="Thiếu mẫu trong pha chuyển động; thực hiện lại.")
        return result
    acc_span=[(max(row[5+i] for row in motion)-min(row[5+i] for row in motion))/8192. for i in range(3)]
    bias=static["before"]["gyro_mean_dps"]
    gyro_peak=[max(abs(row[8+i]/65.536-bias[i]) for row in motion) for i in range(3)]
    gyro_active=[sum(abs(row[8+i]/65.536-bias[i])>5 for row in motion) for i in range(3)]
    response=dict(accel_span_g=acc_span,gyro_peak_dps=gyro_peak,gyro_active_samples=gyro_active,
                  accel_axes_responded=[v>=.1 for v in acc_span],
                  gyro_axes_responded=[p>=10 and n>=20 for p,n in zip(gyro_peak,gyro_active)])
    result["motion_response"]=response
    result["motion_thresholds"]=dict(accel_span_g=.1,gyro_peak_dps=10,gyro_active_above_dps=5,gyro_active_min_samples=20)
    if not all(response["accel_axes_responded"]+response["gyro_axes_responded"]):
        result.update(status="RETEST_MOTION",action="Chưa đủ đáp ứng cả sáu trục. Xoay/nghiêng đủ X, Y, Z rồi thử lại; chưa kết luận hỏng.")
    else:
        result.update(status="PASS",action="Đọc SPI/tĩnh/đáp ứng sáu trục đạt sàng lọc sau hàn. Có thể làm gá node.")
    return result


def evaluate(rows, raw, node, level_confirmed, base_fixed, axis_aligned, cs_map=CS):
    """Use raw-approved windows, with different decisions for electrical vs mechanical issues."""
    result=dict(schema="tung.spi8.mount_screen.v1",node=node,cs_gpio=cs_map[node],
                reference_level_confirmed=level_confirmed,base_fixed_confirmed=base_fixed,
                axis_aligned_and_retained_confirmed=axis_aligned,
                thresholds=dict(apparent_tilt_target_deg=TILT_TARGET_DEG,
                    high_tilt_review_deg=HIGH_TILT_REVIEW_DEG,
                    gravity_direction_change_target_deg=SHIFT_TARGET_DEG),
                interpretation=("Functional mounting screening; gravity tilt includes accelerometer offset "
                    "and reference slope. Static yaw cannot be measured. Hand cable load not quantified. "
                    "No mechanical angle calibration or eight-node acceptance."))
    transport=transport_gates(rows,raw,node,cs_map)
    result["transport_gates"]=transport
    if not all(transport.values()):
        result.update(status="FAIL_TRANSPORT",action="Kiểm nguồn/CS/dây/COM và firmware; chưa kết luận hộp cần làm lại.",
                      raw_error=raw.get("error"),run_end=raw.get("run_end"))
        return result
    phases={name:window_stats(rows,raw["start_mcu_us"],interval) for name,interval in WINDOWS.items()}
    result["windows"]=phases
    if not base_fixed or not all(v["stillness_gate"] for v in phases.values()):
        result.update(status="RETEST",action="Đáy hộp di chuyển hoặc cửa sổ chưa đủ tĩnh. Đặt/cố định đúng và đo lại.")
        return result
    before,loaded,after=(phases[k] for k in ("before","loaded","after"))
    during=direction_change(before["mean_acc_g"],loaded["mean_acc_g"])
    residual=direction_change(before["mean_acc_g"],after["mean_acc_g"])
    max_tilt=max(v["apparent_tilt_deg"] for v in phases.values())
    result.update(loaded_direction_change_deg=during,after_direction_change_deg=residual,
                  max_apparent_tilt_deg=max_tilt,
                  gates=dict(load_stable=during<=SHIFT_TARGET_DEG,returns_stable=residual<=SHIFT_TARGET_DEG,
                             apparent_tilt_within_target=max_tilt<=TILT_TARGET_DEG,
                             flat_reference_confirmed=level_confirmed,axis_aligned_and_retained=axis_aligned))
    if axis_aligned is False:
        result.update(status="ADJUST_MOUNT",action="Chỉnh trục/miếng chặn hoặc phần giữ PCB thấy chưa chắc. Không phải thay cả hộp.")
    elif during>SHIFT_TARGET_DEG or residual>SHIFT_TARGET_DEG:
        result.update(status="ADJUST_MOUNT",action="Hướng gravity thay đổi khi giữ/thả dây; kiểm neo dây, độ cứng gá và đế. Chỉnh rồi đo lại.")
    elif axis_aligned is not True:
        result.update(status="CHECK_VISUAL",action="Chưa xác nhận hướng trục và phần giữ PCB; lật/nâng kiểm bằng mắt khi tắt nguồn.")
    elif not level_confirmed:
        result.update(status="CHECK_REFERENCE",action="Độ ổn định đạt, nhưng chưa xác nhận mặt phẳng ngang. Kiểm mốc trước khi kết luận nghiêng.")
    elif max_tilt>HIGH_TILT_REVIEW_DEG:
        result.update(status="CHECK_TILT_HIGH",action="Nghiêng biểu kiến >5°. Kiểm mặt chuẩn, độ lệch accel và độ nghiêng PCB bằng thước; nếu xác nhận gá lệch, chỉnh gá rồi đo lại.")
    elif max_tilt>TILT_TARGET_DEG:
        result.update(status="CHECK_TILT",action="Nghiêng biểu kiến >2°. Xem PCB có song song đáy hộp không; chỉ chỉnh khi xác nhận lỗi gá, không tự quy kết cảm biến.")
    else:
        result.update(status="PASS",action="Đạt sàng lọc gá và dây ở điều kiện thử; có thể giữ hộp và chuyển node kế.")
    return result


def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(65536),b""):h.update(chunk)
    return h.hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port",required=True)
    p.add_argument("--node",type=int,choices=range(8),required=True)
    p.add_argument("--out",required=True,type=Path)
    p.add_argument("--height-mm",type=float,help="Optional measured base contact plane to PCB upper face")
    p.add_argument("--electrical-only",action="store_true",help="30 s post-solder electrical and six-axis response check")
    add_cs_option(p)
    a=p.parse_args()
    cs_map=selected_cs_map(a)
    if a.out.exists():p.error("Thư mục đã tồn tại; dùng _02, _03... để giữ raw")
    if a.height_mm is not None and (not math.isfinite(a.height_mm) or a.height_mm<=0):p.error("Chiều cao thực đo phải dương và hữu hạn")
    print(f"N{a.node} — GPIO{cs_map[a.node]}; MISO10/MOSI11/SCK12. Đặt mặt +Z sensor lên trên.")
    describe=electrical_cue if a.electrical_only else cue
    level=False
    try:
        if not a.electrical_only:
            print("Kiểm mặt phẳng ngang độc lập (thước thủy/công cụ level đã kiểm); không dùng chính IMU làm chuẩn.")
            level=input("Đã kiểm bề mặt ngang? Gõ YES nếu có, ENTER nếu chưa: ").strip().upper()=="YES"
        input("Sẵn sàng? Đặt module và dây yên. Enter để bắt đầu 30 s.")
    except (KeyboardInterrupt,EOFError):
        return 1
    rows=[]
    start=None
    last_cue=None
    def on_start(us):
        nonlocal start
        start=us
        print(describe(0),flush=True)
    def on_batch(batch):
        nonlocal last_cue
        rows.extend(batch)
        t=(batch[-1][3]-start)/1e6
        message=describe(t)
        if message!=last_cue:
            print(f"[{t:5.1f} s] {message}",flush=True)
            last_cue=message
    try:
        import serial
        with serial.Serial(a.port,BAUD,timeout=.15,write_timeout=2) as port:
            time.sleep(2)
            port.reset_input_buffer()
            raw=capture(port,a.out,secrets.randbits(32),serial_error=serial.SerialException,
                        mount_node=a.node,on_start=on_start,on_batch=on_batch,cs_map=cs_map)
    except (OSError,ValueError,ImportError) as exc:
        p.exit(1,f"FAIL: {exc}\n")
    print("ĐÃ LƯU RAW; đã đóng COM.")
    base_fixed=False
    axis_aligned=None
    if raw["status"]=="complete" and not a.electrical_only:
        try:
            base_fixed=input("Bạn đã giữ đáy hộp yên và thực hiện đủ các pha kéo/thả nhẹ? YES nếu đúng: ").strip().upper()=="YES"
            answer=input("Kiểm bằng mắt: PCB chắc, trục dọc đúng dấu, nắp/đáy không chạm đầu cắm? YES/NO, ENTER nếu chưa kiểm: ").strip().upper()
            axis_aligned=True if answer=="YES" else False if answer=="NO" else None
        except (KeyboardInterrupt,EOFError):
            pass
    if a.electrical_only:
        result=evaluate_electrical(rows,raw,a.node,cs_map)
        filename="electrical_report.json"
    else:
        result=evaluate(rows,raw,a.node,level,base_fixed,axis_aligned,cs_map)
        result["pcb_height_mm_user_measured"]=a.height_mm
        filename="mount_report.json"
    result["raw_sha256"]={name:digest(a.out/name) for name in ("serial.bin","samples.csv","report.json")}
    (a.out/filename).write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
    for name,phase in result.get("windows",{}).items():
        if "apparent_tilt_deg" in phase:
            print(f"{name}: nghiêng biểu kiến {phase['apparent_tilt_deg']:.2f}°; tĩnh {'PASS' if phase['stillness_gate'] else 'FAIL'}")
    if "loaded_direction_change_deg" in result:
        print(f"Lệch khi giữ dây: {result['loaded_direction_change_deg']:.2f}°; sau thả: {result['after_direction_change_deg']:.2f}°")
    if "motion_response" in result:
        r=result["motion_response"]
        print("ACC X/Y/Z:",r["accel_axes_responded"],"| GYRO X/Y/Z:",r["gyro_axes_responded"])
    print("\nKẾT QUẢ:",result["status"],"—",result["action"])
    print("SAVED:",a.out/filename)
    return int(result["status"]!="PASS")


if __name__=="__main__":
    raise SystemExit(main())
