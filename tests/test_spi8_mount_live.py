"""Host-only tests for the live fixture aid (no physical accuracy claim)."""
import csv
import io
import math
from pathlib import Path
import struct
import tempfile
import unittest
import zlib

import numpy as np

from capture_spi_eight import capture, HEADER, START, BATCH, RECORD, END, CS
from protocol8 import cobs_encode
from spi8_mount_live import (LiveMount, DIRECTIONS, FIELDS, assess_node,
                            common_gravity, render, write_snapshot)
from spi8_workflow import RecordedPort, COUNTS_PER_G, COUNTS_PER_DPS


def reading(roll=0., pitch=0., direction="+Y", offset=(0., 0., 0.), gyro=(0., 0., 0.)):
    r, p = map(math.radians, (roll, pitch))
    common = np.array([-math.sin(p), math.sin(r)*math.cos(p), math.cos(r)*math.cos(p)])
    sensor = np.array(DIRECTIONS[direction]).T @ common + np.asarray(offset)
    return tuple(round(x * COUNTS_PER_G) for x in sensor) + tuple(round(x * COUNTS_PER_DPS) for x in gyro)


def series(roll=0., pitch=0., direction="+Y", offset=(0., 0., 0.), motion=False, count=150):
    return [(k*10_000, *reading(roll, pitch, direction, offset,
                                gyro=(2. if k%2 else -2., 0., 0.) if motion else (0., 0., 0.)))
            for k in range(count)]


def group_rows(angles, start=1_000_000, n=150, nodes=range(8)):
    return [(i, CS[i], k+1, start+k*10_000+i*300, k*256, *reading(roll=angles[i]))
            for k in range(n) for i in nodes]


class MountLiveTests(unittest.TestCase):
    def test_all_declared_tangent_mappings_and_signed_angles(self):
        for direction in DIRECTIONS:
            for roll, pitch in ((-12, 0), (0, 7), (3, -5)):
                with self.subTest(direction=direction, roll=roll, pitch=pitch):
                    item=assess_node(0, series(roll, pitch, direction), direction,
                                     np.zeros(3), 1.5, 1.)
                    self.assertTrue(item["stable"])
                    self.assertAlmostEqual(item["roll_x_deg"],roll,delta=.01)
                    self.assertAlmostEqual(item["pitch_y_deg"],pitch,delta=.01)

    def test_offset_and_no_start_zero(self):
        offset=np.array([.013,-.009,.004])
        item=assess_node(6, series(-3.8,0,offset=offset), "+Y", offset, 1.5, 1.)
        self.assertEqual(item["status"],"ADJUST")
        self.assertAlmostEqual(item["roll_x_deg"],-3.8,delta=.01)
        self.assertAlmostEqual(item["tilt_deg"],3.8,delta=.01)
        self.assertIsNone(item["relative_to_n0_deg"])

    def test_display_relative_alignment_and_target(self):
        m=LiveMount(["+Y"]*8,np.zeros((8,3)))
        self.assertTrue(all(x["status"]=="WAIT" for x in m.snapshot(1.)["nodes"]))
        m.started(1_000_000)
        m.batch(group_rows([0.,0.,0.,0.,0.,0.,3.8,-2.]),arrival=1.)
        s=m.snapshot(1.1)
        self.assertTrue(s["all_stable"])
        self.assertEqual(s["nodes"][0]["status"],"LEVEL")
        self.assertEqual(s["nodes"][6]["status"],"ADJUST")
        self.assertAlmostEqual(s["nodes"][6]["relative_to_n0_deg"],3.8,delta=.01)
        self.assertAlmostEqual(s["max_pair_tilt_deg"],5.8,delta=.02)
        self.assertIn("ADJUST",render(s,600,1.))
        f=io.StringIO(); writer=csv.DictWriter(f,fieldnames=FIELDS); writer.writeheader()
        write_snapshot(writer,s,2.)
        self.assertEqual(len(list(csv.DictReader(io.StringIO(f.getvalue())))),8)

    def test_stale_missing_and_no_false_relative(self):
        m=LiveMount(["+Y"]*8,np.zeros((8,3)))
        m.started(1_000_000)
        m.batch(group_rows([0.]*8,nodes=range(1,8)),arrival=1.)
        s=m.snapshot(1.1)
        self.assertEqual(s["nodes"][0]["status"],"MISSING")
        self.assertFalse(s["all_stable"])
        self.assertIsNone(s["max_pair_tilt_deg"])
        self.assertTrue(all(v["relative_to_n0_deg"] is None for v in s["nodes"]))
        s=m.snapshot(1.6)
        self.assertTrue(all(v["status"]=="STALE" for v in s["nodes"][1:]))
        self.assertTrue(all(v["tilt_deg"] is None for v in s["nodes"]))

    def test_moving_and_saturation_not_level(self):
        a=assess_node(0,series(motion=True),"+Y",np.zeros(3),1.5,1.)
        self.assertEqual(a["status"],"MOVE")
        self.assertFalse(a["stable"])
        rows=series(); rows[5]=(rows[5][0],32767,*rows[5][2:])
        self.assertEqual(assess_node(0,rows,"+Y",np.zeros(3),1.5,1.)["status"],"BAD")

    def test_gaps_and_small_window_rejected(self):
        rows=series()
        self.assertEqual(assess_node(0,rows[:40],"+Y",np.zeros(3),1.5,1.)["status"],"WAIT")
        rows=rows[:60]+rows[70:]
        self.assertEqual(assess_node(0,rows,"+Y",np.zeros(3),1.5,1.)["status"],"GAP")
        m=LiveMount(["+Y"]*8,np.zeros((8,3)))
        m.started(1_000_000)
        m.batch(group_rows([0.]*8),arrival=1.)
        m.batch(group_rows([0.]*8,start=2_500_000,n=20,nodes=range(1,8)),arrival=1.1)
        self.assertEqual(m.snapshot(1.2)["nodes"][0]["status"],"STALE")

    def test_real_decoder_callbacks_synthetic_only(self):
        start=1_000_000; nonce=0x12345678; packets=[]
        def packet(kind,payload):
            body=HEADER.pack(b"S8",1,kind,nonce,len(packets))+payload
            packets.append(cobs_encode(body+struct.pack("<I",zlib.crc32(body)))+b"\0")
        packet(1,START.pack(start,30_000_000,*CS))
        for k in range(3000):
            records=b"".join(RECORD.pack(i,k+1,i*300,((k*256+i*8)&0xffffff).to_bytes(3,"little"),
                                         *reading(roll=3.8 if i==6 else 0.)) for i in range(8))
            packet(2,BATCH.pack(start+k*10_000,8)+records)
        packet(3,END.pack(30_000_000,0,255,*([3000]*8)))
        wire=b"\0"+b"".join(packets)
        m=LiveMount(["+Y"]*8,np.zeros((8,3)))
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/"source"; port=RecordedPort(io.BytesIO(wire))
            report=capture(port,dest,nonce,clock=port.clock,notify=lambda _:None,seconds=30,
                           on_start=m.started,on_batch=lambda rows:m.batch(rows,arrival=port.clock()))
            self.assertEqual(report["status"],"complete",report)
            self.assertEqual((dest/"serial.bin").read_bytes(),wire)
            s=m.snapshot(port.clock())
            self.assertTrue(s["all_stable"])
            self.assertAlmostEqual(s["nodes"][6]["roll_x_deg"],3.8,delta=.01)
            self.assertEqual(s["nodes"][6]["status"],"ADJUST")
            self.assertLessEqual(max(map(len,m.rows)),math.ceil(m.window_s*150)+16)


if __name__=="__main__":
    unittest.main()
