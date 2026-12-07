"""Six-file consistency checks on host-only fixtures, not new physical tests."""
import contextlib
import csv
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from capture_crc import capture
from live_attitude_crc import Recorder,Mailbox
from tools.review_live_attitude import review
from test_attitude_live_crc import FakeSerial


@unittest.skipUnless(shutil.which('g++'),'optional host C++ compiler unavailable')
class ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory();binary=Path(cls.temp.name)/'host'
        subprocess.run(['g++','-std=c++11','-Wall','-Wextra','-Werror','-I',str(ROOT/'tests/stubs'),
                        '-I',str(ROOT/'include'),'-I',str(ROOT/'lib/BoschBMI270SensorAPI/src'),
                        str(ROOT/'tests/firmware_host.cpp'),'-o',str(binary)],check=True,capture_output=True)
        cls.wire=subprocess.run([str(binary),'normal'],check=True,capture_output=True).stdout
    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()
    def fixture(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);root=Path(tmp.name);out=root/'host.csv'
        serial=FakeSerial(self.wire);rec=Recorder(out,Mailbox())
        with contextlib.redirect_stdout(io.StringIO()):
            meta=capture(serial,out,2,'HOST MOCK ONLY',session='0123456789abcdef0123456789abcdef',
                         clock=serial.clock,on_state=rec.on_state,on_frame=rec.on_frame)
        rec.finish(meta)
        return root,out
    def test_complete_review_matches_batch(self):
        root,_=self.fixture();r=review(root,'host')
        self.assertEqual(r['status'],'PASS_LIVE_CAPTURE_AND_BATCH_PARITY')
        self.assertEqual(r['frames'],200);self.assertEqual(r['derived_rows'],200)
    def test_tampered_angle_with_updated_hash_is_still_rejected(self):
        root,path=self.fixture();p=path.with_suffix('.attitude.csv')
        with p.open(newline='') as f:rows=list(csv.reader(f))
        rows[1][rows[0].index('roll_deg')]='5'
        with p.open('w',newline='') as f:csv.writer(f).writerows(rows)
        s=path.with_suffix('.live.json');meta=json.loads(s.read_text());meta['derived_csv_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
        s.write_text(json.dumps(meta))
        with self.assertRaises(ValueError):review(root,'host')
    def test_bad_summary_count_and_last_angle_are_rejected(self):
        root,path=self.fixture();p=path.with_suffix('.live.json');original=json.loads(p.read_text())
        for key in ('processed_rows','last_euler_deg'):
            data=json.loads(json.dumps(original))
            if key=='processed_rows':data[key]-=1
            else:data[key][0]+=10
            p.write_text(json.dumps(data))
            with self.assertRaises(ValueError):review(root,'host')


if __name__=='__main__':unittest.main()
