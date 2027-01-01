"""SYNTHETIC ONLY full 190 s fixture replay; never connects to hardware."""
import argparse,sys,time,struct,zlib,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import spi8_workflow as w
from capture_spi_eight import HEADER,START,BATCH,RECORD,END,capture
from protocol8 import cobs_encode
start=1000000;nonce=1234
args=argparse.ArgumentParser(description=__doc__)
args.add_argument("--out",required=True,type=Path)
args.add_argument("--mode",choices=("demo","yaw-demo"),default="demo")
args.add_argument("--align-time",action="store_true")
args.add_argument("--rigid", action="store_true", help="Synthetic slow 0 to 85 degrees and back, demo only")
opt=args.parse_args()
if opt.rigid and opt.mode != "demo":
    args.error("--rigid requires demo")

def axes_at(t, i):
    # Independent analytic fixture. Rotation around -Y, +X tangent, no translation.
    theta = speed = 0.
    if opt.rigid:
        if 140 <= t < 150:
            u = math.pi*(t-140)/10
            theta, speed = 42.5*(1-math.cos(u)), 42.5*math.pi/10*math.sin(u)
        elif 150 <= t < 165:
            theta = 85.
        elif 165 <= t < 180:
            u = math.pi*(t-165)/15
            theta, speed = 42.5*(1+math.cos(u)), -42.5*math.pi/15*math.sin(u)
    r = math.radians(theta)
    return round(8192*math.sin(r)), 0, round(8192*math.cos(r)), 1+i, -2-round(speed*65.536), 3

out=opt.out
mode=opt.mode;D=w.DURATIONS[mode]
out.mkdir(exist_ok=False)
packets=[]
def pkt(kind,payload):
    body=HEADER.pack(b"S8",1,kind,nonce,len(packets))+payload
    packets.append(cobs_encode(body+struct.pack("<I",zlib.crc32(body)))+b"\0")
pkt(1,START.pack(start,D*1_000_000,*w.CS))
for k in range(D*100):
    base=start+k*10000
    rows=b"".join(RECORD.pack(i,k+1,i*(1250 if opt.align_time else 300),((k*256+i*8)&0xffffff).to_bytes(3,"little"),*axes_at(k/100+i*(.00125 if opt.align_time else .0003),i)) for i in range(8))
    pkt(2,BATCH.pack(base,8)+rows)
pkt(3,END.pack(D*1_000_000,0,255,*[D*100]*8))
wire=out/"emulated.bin";wire.write_bytes(b"\0"+b"".join(packets))
rawdir=out/"raw"
with wire.open("rb") as f:
    port=w.RecordedPort(f)
    raw=capture(port,rawdir,nonce,clock=port.clock,notify=lambda x:None,seconds=D)
assert raw["status"]=="complete",raw
layout=dict(schema="tung.spi8.layout.v1",distances_mm=[65]*7,tangent_sensor_axes=["+X"]*8,
            flat_alignment_confirmed=True,ruler_resolution_mm=1)
hashes={f:w.sha(rawdir/f) for f in ("serial.bin","samples.csv","report.json")}
w.write_json(rawdir/"workflow.json",dict(mode=mode,status="PENDING_REPLAY",layout=layout,
    raw_sha256=hashes, sample_origin="SYNTHETIC_ONLY"))
w.write_json(out/"layout.json",layout)
result=out/"derived";result.mkdir()
a=w.Analyzer(mode,layout,result,neutral_returns=(1,2,3) if mode=="yaw-demo" else (),align_time=opt.align_time);a.open()
t0=time.monotonic()
try:r=w.replay_rows(rawdir,a)
finally:a.close()
summary=w.finalize(mode,result,r,a,dict(layout=layout,expected_rows=sum(raw["run_end"]["counts"]),live=False,
    source=str(rawdir),source_sha256=hashes,sample_origin="SYNTHETIC_ONLY"))
print("EMULATED FULL WORKFLOW", summary["status"], "elapsed",time.monotonic()-t0)
assert summary["status"]=="PASS",summary["gates"]
if opt.align_time:
    assert not summary["analysis"]["time_alignment"]["raw_group_5ms_met"]
if mode=="yaw-demo":
    assert all(a.yaw.report()["slots"][str(i)]["status"]=="APPLIED" for i in (1,2,3))
w.view_html(result,out/"view.html")
assert (out/"view.html").stat().st_size>10000
# Mutated CSV must be refused before new filter execution.
import shutil
corrupt=out/"corrupt_fixture"
shutil.copytree(rawdir,corrupt)
with (corrupt/"samples.csv").open("a") as f:f.write("corrupt\n")
try:w.audit_source(corrupt,mode,layout)
except ValueError as e:print("Corruption rejected:",e)
else:raise AssertionError("corruption accepted")

if opt.rigid:
    import kiem_tra_demo_bmi270 as qc
    ref = dict(hold="upright", serial_sha256=hashes["serial.bin"], independent_reference_confirmed=True,
               description="SYNTHETIC analytical fixture, not a physical reference", frame="world",
               axes="XZ", unit="mm", source_type="external_coordinates", uncertainty_mm=0,
               points_mm=[[65*i*math.cos(math.radians(85)), 65*i*math.sin(math.radians(85))] for i in range(8)])
    stats=qc.audit(result,True,rigid=[132,138,153,162,183,189],motion=[(140,150),(165,180)],
                   reference=ref,n0_deg=1)
    w.write_json(out/"synthetic_qc.json", stats)
    assert stats["sample_origin"]=="SYNTHETIC_ONLY"
    assert stats["rigid"]["three_stationary_holds"] and stats["return_by_frame"]
    for filt in ("CF", "MEKF"):
        changes=stats["rigid"]["changes"]
        assert abs(changes[filt+"_world"]["chord_elevation_deg_median"][0]-85)<.2
        assert abs(changes[filt+"_N0"]["chord_elevation_deg_median"][0])<.2
        assert abs(changes[filt+"_world"]["max_perpendicular_mm"][0])<.2
        assert stats["reference_comparison"]["mean_pose_errors"][filt+"_world"]["rmse_mm"]<1
    print("SYNTHETIC ONLY: rigid transition, return windows, paired projected reference PASS.")
