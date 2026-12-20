"""SYNTHETIC ONLY full 190 s fixture replay; never connects to hardware."""
import argparse,sys,time,struct,zlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import spi8_workflow as w
from capture_spi_eight import HEADER,START,BATCH,RECORD,END,capture
from protocol8 import cobs_encode
D=190;start=1000000;nonce=1234
args=argparse.ArgumentParser(description=__doc__)
args.add_argument("--out",required=True,type=Path)
out=args.parse_args().out
out.mkdir(exist_ok=False)
packets=[]
def pkt(kind,payload):
    body=HEADER.pack(b"S8",1,kind,nonce,len(packets))+payload
    packets.append(cobs_encode(body+struct.pack("<I",zlib.crc32(body)))+b"\0")
pkt(1,START.pack(start,D*1_000_000,*w.CS))
for k in range(D*100):
    base=start+k*10000
    rows=b"".join(RECORD.pack(i,k+1,i*300,((k*256+i*8)&0xffffff).to_bytes(3,"little"),0,0,8192,1+i,-2,3) for i in range(8))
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
w.write_json(rawdir/"workflow.json",dict(mode="demo",status="PENDING_REPLAY",layout=layout,
    raw_sha256={f:w.sha(rawdir/f) for f in ("serial.bin","samples.csv","report.json")}))
w.write_json(out/"layout.json",layout)
result=out/"derived";result.mkdir()
a=w.Analyzer("demo",layout,result);a.open()
t0=time.monotonic()
try:r=w.replay_rows(rawdir,a)
finally:a.close()
summary=w.finalize("demo",result,r,a,dict(layout=layout,expected_rows=sum(raw["run_end"]["counts"]),live=False))
print("EMULATED FULL WORKFLOW", summary["status"], "elapsed",time.monotonic()-t0)
assert summary["status"]=="PASS",summary["gates"]
w.view_html(result,out/"view.html")
assert (out/"view.html").stat().st_size>10000
# Mutated CSV must be refused before new filter execution.
import shutil
corrupt=out/"corrupt_fixture"
shutil.copytree(rawdir,corrupt)
with (corrupt/"samples.csv").open("a") as f:f.write("corrupt\n")
try:w.audit_source(corrupt,"demo",layout)
except ValueError as e:print("Corruption rejected:",e)
else:raise AssertionError("corruption accepted")
