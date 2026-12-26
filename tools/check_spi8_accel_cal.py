"""SYNTHETIC ONLY: exercise complete CRC capture, six-face replay and offset load."""
import argparse
import math
import struct
import sys
import zlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import spi8_workflow as w
from capture_spi_eight import HEADER, START, BATCH, RECORD, END, capture
from protocol8 import cobs_encode
from spi8_accel_cal import SECONDS,FACES,slot_at,calibration_from_workflow,validated_offsets

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    out=p.parse_args().out
    out.mkdir(exist_ok=False)
    wire=out/"SYNTHETIC_ONLY.bin"
    start=1000000;nonce=12345;seq=0
    with wire.open("wb") as f:
        f.write(b"\0")
        def pkt(kind,payload):
            nonlocal seq
            body=HEADER.pack(b"S8",1,kind,nonce,seq)+payload
            f.write(cobs_encode(body+struct.pack("<I",zlib.crc32(body)))+b"\0")
            seq+=1
        pkt(1,START.pack(start,SECONDS*1_000_000,*w.CS))
        for k in range(SECONDS*100):
            base=start+k*10000
            slot=slot_at(k/100)
            face=FACES[slot%6] if slot is not None else "+Z"
            g=[0.,0.,0.];g["XYZ".index(face[1])]=1. if face[0]=="+" else -1.
            data=[]
            for i in range(8):
                b=[.02+i*.002,-.03+i*.001,.01-i*.001]
                axes=[round((v+d)*8192) for v,d in zip(g,b)]
                data.append(RECORD.pack(i,k+1,i*300,((k*256+i*8)&0xffffff).to_bytes(3,"little"),*axes,0,0,0))
            pkt(2,BATCH.pack(base,8)+b"".join(data))
        pkt(3,END.pack(SECONDS*1_000_000,0,255,*[SECONDS*100]*8))
    rawdir=out/"synthetic_raw"
    with wire.open("rb") as f:
        port=w.RecordedPort(f)
        raw=capture(port,rawdir,nonce,clock=port.clock,notify=lambda x:None,seconds=SECONDS)
    assert raw["status"]=="complete"
    hashes={f:w.sha(rawdir/f) for f in ("serial.bin","samples.csv","report.json")}
    w.write_json(rawdir/"workflow.json",dict(mode="accel-cal",status="PENDING_REPLAY",layout=None,raw_sha256=hashes,sample_origin="SYNTHETIC_ONLY"))
    result=out/"synthetic_derived"; result.mkdir()
    a=w.Analyzer("accel-cal",None,result)
    try:r=w.replay_rows(rawdir,a)
    finally:a.close()
    summary=w.finalize("accel-cal",result,r,a,dict(layout=None,expected_rows=sum(raw["run_end"]["counts"]),live=False,source=str(rawdir),source_sha256=hashes,sample_origin="SYNTHETIC_ONLY"))
    assert summary["status"]=="PASS",summary["gates"]
    offsets=validated_offsets(summary["analysis"]["accel_calibration"])
    try:
        calibration_from_workflow(summary,w.sha(result/"workflow.json"))
    except ValueError as exc:
        assert "Synthetic" in str(exc)
    else:
        raise AssertionError("Synthetic calibration accepted for physical use")
    for i,(x,y,z) in enumerate(offsets):
        assert math.dist((x,y,z),(.02+i*.002,-.03+i*.001,.01-i*.001))<.0002
    assert summary["analysis"]["read_timing"]["complete_group_read_span_us"]["max_us"]==2100
    print("SYNTHETIC ONLY: all 8 offsets verified; full wire/CSV/report audit and read-time groups PASS.")

if __name__=="__main__":
    main()
