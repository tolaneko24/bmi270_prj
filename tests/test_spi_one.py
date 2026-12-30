"""One-SPI host/emulated tests. No hardware results are created or asserted."""
import configparser
import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from capture_spi_one import FW, capture


class FixtureSerial:
    def __init__(self,wire):self.lines=wire.splitlines(keepends=True);self.offset=0;self.time=0.;self.commands=[]
    def write(self,data):self.commands.append(data);return len(data)
    def readline(self,size=2048):
        self.time+=.01
        if self.offset>=len(self.lines):self.time+=1;return b''
        line=self.lines[self.offset];self.offset+=1;return line
    def clock(self):return self.time


@unittest.skipUnless(shutil.which('gcc') and shutil.which('g++'),'C/C++ host compilers unavailable')
class SPIPilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.root=Path(cls.tmp.name);cls.binary=cls.root/'spi_host'
        api=ROOT/'lib/BoschBMI270SensorAPI/src';objects=[]
        for name in ('bmi2','bmi270'):
            obj=cls.root/(name+'.o');objects.append(str(obj))
            subprocess.run(['gcc','-std=c99','-I',str(api),'-c',str(api/(name+'.c')),'-o',str(obj)],check=True,capture_output=True)
        subprocess.run(['g++','-std=c++11','-Wall','-Wextra','-Werror','-I',str(ROOT/'tests/spi_stubs'),
                        '-I',str(ROOT/'tests/stubs'),'-I',str(ROOT/'include'),'-I',str(api),
                        str(ROOT/'tests/spi_one_host.cpp'),*objects,'-o',str(cls.binary)],check=True,capture_output=True)
        cls.normal=subprocess.run([str(cls.binary),'normal'],check=True,capture_output=True).stdout

    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()

    def run_capture(self,wire=None):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);out=Path(tmp.name)/'out'
        serial=FixtureSerial(self.normal if wire is None else wire)
        with contextlib.redirect_stdout(io.StringIO()):report=capture(serial,out,0,serial.clock)
        return report,out,serial

    def test_actual_bosch_read_dummy_and_write_contract_with_cs_edges(self):
        subprocess.run([str(self.binary),'bus_contract'],check=True,capture_output=True)

    def test_actual_sketch_and_api_initialize_readback_and_capture(self):
        report,out,serial=self.run_capture()
        self.assertEqual(report['status'],'complete');self.assertGreater(report['records'],1900)
        self.assertEqual(report['configuration']['chip_id'],0x24)
        self.assertFalse(report['crc_present']);self.assertFalse(report['module_unique_identity_verified'])
        # Logger closes after run_end; a later human-readable firmware comment
        # need not have reached the PC before it closes the port.
        recorded=(out/'serial.txt').read_bytes()
        self.assertTrue(self.normal.startswith(recorded))
        self.assertEqual(json.loads(recorded.splitlines()[-1][2:])['event'],'run_end')
        self.assertEqual((out/'samples.csv').read_text().count('\n'),report['records']+1)
        self.assertEqual(serial.commands,[b'INFO\n',b'N0\n',b'STATIC\n'])
        self.assertEqual(report['mean_acc_g'],[0.,0.,1.])
        self.assertAlmostEqual(report['mean_gyro_dps'][0],8/65.536)

    def test_wrong_chip_does_not_start_data_collection(self):
        wire=subprocess.run([str(self.binary),'wrong_chip'],check=True,capture_output=True).stdout
        report,_,_=self.run_capture(wire)
        self.assertEqual(report['status'],'failed');self.assertEqual(report['records'],0)

    def test_unplug_starvation_and_stop_leave_failed_prefix(self):
        for mode in ('unplug','no_data','stopped'):
            wire=subprocess.run([str(self.binary),mode],check=True,capture_output=True).stdout
            report,out,_=self.run_capture(wire)
            self.assertEqual(report['status'],'failed',mode)
            self.assertTrue((out/'report.json').is_file())

    def test_busy_node_change_is_refused_in_actual_sketch(self):
        wire=subprocess.run([str(self.binary),'busy'],check=True,capture_output=True).stdout
        events=[json.loads(x[2:]) for x in wire.decode().splitlines() if x.startswith('# {')]
        self.assertTrue(any(x.get('code')=='busy' for x in events))
        self.assertEqual([x for x in events if x['event']=='run_end'][0]['node_id'],0)

    def test_missing_duplicate_or_wrong_node_data_is_rejected(self):
        lines=self.normal.splitlines(keepends=True);pos=next(i for i,line in enumerate(lines) if line.startswith(b'D,'))
        for variant in ('missing','duplicate','node'):
            copy=lines[:]
            if variant=='missing':del copy[pos+2]
            if variant=='duplicate':copy.insert(pos+1,copy[pos])
            if variant=='node':copy[pos]=copy[pos].replace(b'D,0,',b'D,1,',1)
            report,_,_=self.run_capture(b''.join(copy))
            self.assertEqual(report['status'],'failed',variant)

    def test_reset_and_source_change_are_rejected(self):
        lines=self.normal.splitlines(keepends=True);pos=next(i for i,line in enumerate(lines) if line.startswith(b'D,'))
        for packet in ({'event':'boot','fw':FW,'boot_id':123},
                       {'event':'info','fw':'different-firmware','boot_id':123}):
            copy=lines[:];copy.insert(pos+2,('# '+json.dumps(packet)+'\n').encode())
            report,_,_=self.run_capture(b''.join(copy));self.assertEqual(report['status'],'failed')

    def test_config_mismatch_is_rejected(self):
        report,_,_=self.run_capture(self.normal.replace(b'"gyro_range_dps":500',b'"gyro_range_dps":2000'))
        self.assertEqual(report['status'],'failed');self.assertEqual(report['records'],0)

    def test_old_firmware_and_wrong_gpio_report_are_rejected_before_recording(self):
        for wire, expected in (
            (self.normal.replace(FW.encode(), b'bmi270_spi_one_pilot_v1'), FW),
            (self.normal.replace(b'"cs":13', b'"cs":10'), 'không phù hợp: cs'),
        ):
            with self.subTest(expected=expected):
                report,_,serial=self.run_capture(wire)
                self.assertEqual(report['status'],'failed')
                self.assertEqual(report['records'],0)
                self.assertIn(expected,report['error'])
                self.assertNotIn(b'STATIC\n',serial.commands)

    def test_existing_output_is_kept(self):
        report,out,serial=self.run_capture();before=(out/'serial.txt').read_bytes()
        with self.assertRaises(FileExistsError):capture(serial,out,0,serial.clock)
        self.assertEqual((out/'serial.txt').read_bytes(),before)

    def test_root_build_selects_only_spi_and_uses_unchanged_local_bosch(self):
        cfg=configparser.ConfigParser();cfg.read(ROOT/'platformio.ini')
        self.assertEqual(cfg['platformio']['default_envs'], 'esp32s3_spi_pair')
        self.assertEqual({s for s in cfg.sections() if s.startswith('env:')},
                         {'env:esp32s3_spi_one', 'env:esp32s3_spi_pair', 'env:esp32s3_spi_eight', 'env:esp32s3_spi_eight_session', 'env:esp32s3_spi_eight_session_cs9', 'env:esp32s3_spi_eight_session_cs3'})
        self.assertEqual(cfg['env:esp32s3_spi_one']['build_src_filter'], '+<main.cpp>')
        self.assertEqual(cfg['env:esp32s3_spi_pair']['build_src_filter'], '+<spi_pair.cpp>')
        self.assertEqual(cfg['env:esp32s3_spi_eight_session']['build_src_filter'], '+<spi_eight.cpp>')
        self.assertEqual(cfg['env:esp32s3_spi_eight_session']['build_flags'], '-DTUNG_SPI8_EXTENDED=1')
        self.assertEqual(cfg['env:esp32s3_spi_eight_session_cs9']['build_src_filter'], '+<spi_eight.cpp>')
        self.assertEqual(cfg['env:esp32s3_spi_eight_session_cs9']['build_flags'], '-DTUNG_SPI8_EXTENDED=1 -DTUNG_N0_CS9=1')
        self.assertEqual(cfg['env:esp32s3_spi_eight_session_cs3']['build_src_filter'], '+<spi_eight.cpp>')
        self.assertEqual(cfg['env:esp32s3_spi_eight_session_cs3']['build_flags'], '-DTUNG_SPI8_EXTENDED=1 -DTUNG_N0_CS3=1')
        self.assertEqual((ROOT/cfg['platformio'].get('lib_dir', 'lib')).resolve(), (ROOT/'lib').resolve())
        self.assertFalse((ROOT/'spi_one_pilot/platformio.ini').exists())
        self.assertEqual(cfg['env:esp32s3_spi_one']['monitor_speed'],'115200')
        self.assertEqual(cfg['env:esp32s3_spi_pair']['monitor_speed'],'250000')
        snapshot=json.loads((ROOT/'lib/BoschBMI270SensorAPI/SOURCE_SNAPSHOT.json').read_text())
        import hashlib
        for name,sha in snapshot['source_sha256'].items():
            self.assertEqual(hashlib.sha256((ROOT/'lib/BoschBMI270SensorAPI/src'/name).read_bytes()).hexdigest(),sha)


if __name__=='__main__':unittest.main()
