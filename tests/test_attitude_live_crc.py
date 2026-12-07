"""Live tracker/view tests use analytic vectors and host C++ mocks, no live board."""
import contextlib
import csv
from dataclasses import replace
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
import types

import numpy as np

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from attitude_core import estimate
from attitude_live import AttitudeTracker
from capture_crc import capture
from live_attitude_crc import Dashboard,Mailbox,Recorder,check_paths,motion_cue,run_worker
from packet_stream import Event,decode_packet
from protocol8 import Frame,Node,cobs_decode,cobs_encode

CONFIG=dict(accel_counts_per_g=8192,gyro_counts_per_dps=65.536)


def example_frame(seq,ts,axes=(0,0,8192,0,0,5898)):
    nodes=(Node(0,0,0,seq+1,ts,(seq*256)&0xffffff,axes),)+tuple(
        Node(i,3,0,0,ts,0,(0,)*6) for i in range(1,8))
    return Frame(seq,123,ts,False,nodes)


class TrackerTests(unittest.TestCase):
    def test_stream_matches_batch_quaternion_and_unwrapped_euler(self):
        frames=[example_frame(i,1000000+i*10000) for i in range(501)]
        tracker=AttitudeTracker(CONFIG,[.01,-.02,.03],123)
        states=[tracker.update(f) for f in frames]
        t=np.arange(len(frames))*.01;raw=np.asarray([f.nodes[0].axes for f in frames])
        result=estimate(t,raw[:,:3]/8192,raw[:,3:]/65.536-np.array([.01,-.02,.03]))
        np.testing.assert_allclose([s['q'] for s in states],result['q'],atol=1e-11,rtol=1e-11)
        np.testing.assert_allclose([s['euler'] for s in states],result['euler'],atol=1e-8,rtol=1e-10)
        np.testing.assert_allclose([s['euler_gyro'] for s in states],result['euler_gyro'],atol=1e-8,rtol=1e-10)
        self.assertGreater(states[-1]['euler'][2],400)

    def test_tracker_rejects_gaps_boot_invalid_and_zero_vector(self):
        first=example_frame(0,1000000)
        for mutation in ('sequence','time','boot','invalid','zero'):
            tracker=AttitudeTracker(CONFIG,[0,0,0],123);tracker.update(first)
            frame=example_frame(1,1010000)
            if mutation=='boot':frame=replace(frame,boot_id=124)
            else:
                node=frame.nodes[0]
                if mutation=='sequence':node=replace(node,read_seq=9)
                if mutation=='time':node=replace(node,t_read_us=1060000)
                if mutation=='invalid':node=replace(node,status=2)
                if mutation=='zero':node=replace(node,axes=(0,)*6)
                frame=replace(frame,nodes=(node,)+frame.nodes[1:])
            with self.assertRaises(ValueError):tracker.update(frame)

    def test_cues_and_headless_dashboard_stale_freeze(self):
        import matplotlib
        matplotlib.use('Agg',force=True)
        import matplotlib.pyplot as plt
        mailbox=Mailbox();stop=threading.Event();app=Dashboard(mailbox,stop,60)
        mailbox.state(dict(phase='bias'));app.render()
        self.assertIn('LẤY BIAS',app.status.get_text())
        mailbox.state(dict(phase='verify'));app.render()
        self.assertIn('KIỂM CHỨNG',app.status.get_text())
        tracker=AttitudeTracker(CONFIG,[0,0,0],123);state=tracker.update(example_frame(0,1000000))
        mailbox.state(dict(phase='recording'));mailbox.sample(state)
        q=state['q'].copy();snap=mailbox.snapshot(mailbox.arrival+2);app.render(snap)
        self.assertTrue(snap['stale']);self.assertIn('MẤT DỮ LIỆU',app.status.get_text())
        np.testing.assert_array_equal(mailbox.latest['q'],q)
        with tempfile.TemporaryDirectory() as temp:
            app.fig.suptitle('HOST MOCK GUI TEST — NOT PHYSICAL DATA')
            app.fig.savefig(Path(temp)/'headless.png')
            self.assertGreater((Path(temp)/'headless.png').stat().st_size,10000)
        self.assertIn('QUANH X',motion_cue(10,60));self.assertIn('QUANH Y',motion_cue(30,60))
        self.assertIn('GIỮ YÊN',motion_cue(50,60));app.on_close();plt.close(app.fig)
        self.assertTrue(stop.is_set())

    def test_six_output_paths_are_protected(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'run.csv';p.with_suffix('.live.json').write_text('{}')
            with self.assertRaises(FileExistsError):check_paths(p)


class FakeSerial:
    def __init__(self,wire):self.wire=wire;self.offset=0;self.time=0.;self.commands=[]
    def read(self,n):
        result=self.wire[self.offset:self.offset+n];self.offset+=len(result)
        self.time+=len(result)/46080 if result else .1
        return result
    def write(self,b):self.commands.append(b);return len(b)
    def clock(self):return self.time
    def close(self):self.closed=True


@unittest.skipUnless(shutil.which('g++'),'optional host C++ compiler unavailable')
class LiveCaptureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory();cls.binary=Path(cls.temp.name)/'firmware_host'
        subprocess.run(['g++','-std=c++11','-Wall','-Wextra','-Werror',
                        '-I',str(ROOT/'tests/stubs'),'-I',str(ROOT/'include'),
                        '-I',str(ROOT/'lib/BoschBMI270SensorAPI/src'),
                        str(ROOT/'tests/firmware_host.cpp'),'-o',str(cls.binary)],check=True,capture_output=True)
        cls.normal=cls.trace('normal')
    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()
    @classmethod
    def trace(cls,mode):return subprocess.run([str(cls.binary),mode],check=True,capture_output=True).stdout

    def run_live(self,wire=None,seconds=2,stop_after=None,stop_phase=None):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        out=Path(temp.name)/'run.csv';box=Mailbox();stop=threading.Event();rec=Recorder(out,box)
        serial=FakeSerial(self.normal if wire is None else wire)
        phases=[]
        def on_state(state):
            phases.append(state['phase']);rec.on_state(state)
            if state['phase']==stop_phase:stop.set()
        def on_frame(frame,received):
            self.assertIn('recording',phases);rec.on_frame(frame,received)
            if stop_after is not None and rec.count>=stop_after:stop.set()
        with contextlib.redirect_stdout(io.StringIO()):
            meta=capture(serial,out,seconds,'HOST MOCK ONLY',session='0123456789abcdef0123456789abcdef',clock=serial.clock,
                         on_state=on_state,on_frame=on_frame,stop_event=stop)
        summary=rec.finish(meta)
        return out,meta,summary,box,serial,phases

    def test_callbacks_after_validation_counts_and_raw_unchanged(self):
        out,meta,summary,box,_,phases=self.run_live()
        self.assertEqual(meta['status'],'complete');self.assertEqual(summary['status'],'complete')
        self.assertEqual(summary['processed_rows'],200);self.assertTrue(summary['processed_equals_saved_raw_frames'])
        self.assertEqual(out.with_suffix('.serial.bin').read_bytes(),self.normal)
        self.assertEqual([p for p in phases if p!='progress'],['opening','bias','verify','recording'])
        self.assertTrue(box.done)

    def test_cooperative_stop_in_bias_and_recording_is_cancelled(self):
        for phase,count in [('bias',None),(None,5)]:
            out,meta,summary,_,serial,_=self.run_live(stop_phase=phase,stop_after=count)
            self.assertEqual(meta['status'],'cancelled');self.assertEqual(meta['error'],'operator_stop')
            self.assertEqual(summary['status'],'cancelled');self.assertFalse(summary['transport_pass'])
            self.assertEqual(summary['processed_rows'],0 if phase else 5)
            self.assertEqual(summary['processed_rows'],summary['raw_frames'])
            self.assertEqual(serial.commands[-1],b'STOP\n')
            for suffix in ('.csv','.serial.bin','.events.jsonl','.metadata.json','.attitude.csv','.live.json'):
                self.assertTrue(out.with_suffix(suffix).exists())

    def test_crc_reset_and_stale_fail_without_false_complete(self):
        blocks=self.normal.split(b'\0')
        for i,b in enumerate(blocks):
            if b and isinstance(decode_packet(b),Frame):
                body=bytearray(cobs_decode(b));body[50]^=1;blocks[i]=cobs_encode(body);break
        corrupted=b'\0'.join(blocks)
        cut=[];frames=0
        for b in self.normal.split(b'\0'):
            if not b:continue
            cut.append(b+b'\0')
            if isinstance(decode_packet(b),Frame):frames+=1
            if frames==30:break
        for wire,error in [(corrupted,'sequence'),(self.trace('reset'),'reset'),(b''.join(cut),'stale')]:
            _,meta,summary,_,_,_=self.run_live(wire)
            self.assertEqual(meta['status'],'failed');self.assertIn(error,meta['error'])
            self.assertNotEqual(summary['status'],'complete')
            self.assertEqual(summary['processed_rows'],summary['raw_frames'])

    def test_slow_or_absent_display_does_not_decimate_saved_frames(self):
        out,meta,summary,box,_,_=self.run_live(self.trace('read_latency_60'),seconds=60)
        self.assertEqual(meta['status'],'complete');self.assertEqual(summary['processed_rows'],6000)
        self.assertEqual(len(box.history),3000)
        with out.with_suffix('.attitude.csv').open() as f:self.assertEqual(sum(1 for _ in csv.DictReader(f)),6000)

    def test_notification_copy_cannot_modify_capture_bias(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        serial=FakeSerial(self.normal)
        def state(event):
            if event['phase']=='recording':event['bias_dps'][0]=99999;event['configuration']['active_nodes'].append(7)
        with contextlib.redirect_stdout(io.StringIO()):
            meta=capture(serial,Path(temp.name)/'run.csv',2,session='0123456789abcdef0123456789abcdef',clock=serial.clock,on_state=state)
        self.assertEqual(meta['status'],'complete');self.assertEqual(meta['configuration']['active_nodes'],[0])
        self.assertLess(abs(meta['bias_dps'][0]),1)

    def test_serial_open_failure_is_reported_to_gui(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);box=Mailbox()
        def fail(*args,**kwargs):raise OSError('SIMULATED serial open failure')
        with contextlib.redirect_stdout(io.StringIO()):
            run_worker('MOCK',Path(temp.name)/'run.csv',2,'HOST MOCK',2.,box,threading.Event(),fail)
        self.assertTrue(box.done);self.assertEqual(box.summary['status'],'failed')
        self.assertIn('serial open',box.summary['raw_error'])

    def test_real_worker_wrapper_complete_and_serial_disconnect(self):
        class FastEvent(threading.Event):
            def wait(self,timeout=None):return self.is_set()  # no real startup wait in a host fixture
        for disconnect in (False,True):
            temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
            box=Mailbox();out=Path(temp.name)/'worker.csv'
            wire=self.normal
            class Connection(FakeSerial):
                def read(self,n):
                    if disconnect and self.offset>=len(self.wire)//2:raise OSError('SIMULATED USB read failure')
                    return super().read(n)
            connection=Connection(wire);opened=[]
            def factory(port,baud,**options):opened.append((port,baud,options));return connection
            with patch('capture_crc.uuid.uuid4',return_value=types.SimpleNamespace(hex='0123456789abcdef0123456789abcdef')):
                with contextlib.redirect_stdout(io.StringIO()):
                    run_worker('HOST-MOCK',out,2,'HOST MOCK ONLY',2.,box,FastEvent(),factory)
            self.assertTrue(connection.closed);self.assertTrue(box.done)
            self.assertEqual(opened,[('HOST-MOCK',460800,dict(timeout=.1,write_timeout=2))])
            self.assertEqual(box.summary['status'],'failed' if disconnect else 'complete')
            self.assertGreater(box.summary['processed_rows'],0)
            self.assertTrue(box.summary['processed_equals_saved_raw_frames'])
            if disconnect:self.assertIn('USB read',box.summary['raw_error'])
            for suffix in ('.csv','.serial.bin','.events.jsonl','.metadata.json','.attitude.csv','.live.json'):
                self.assertTrue(out.with_suffix(suffix).exists())


if __name__=='__main__':unittest.main()
