"""Projection/control safety check in Node VM; not a browser test."""
import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from curve8 import demo_scenes,write_bundle


class PreviewTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('node'),'optional Node VM unavailable')
    def test_render_gate_for_every_synthetic_frame(self):
        root=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)/'demo'
            with contextlib.redirect_stdout(io.StringIO()):write_bundle(demo_scenes(),out,'SYNTHETIC')
            run=subprocess.run(['node',str(root/'tools/check_curve8_preview.cjs'),str(out/'curve8_pipeline.html')],check=True,capture_output=True,text=True)
            result=json.loads(run.stdout)
            self.assertEqual(result['status'],'PASS_NODE_VM_ONLY')
            self.assertEqual(result['scenes'],12);self.assertEqual(result['accepted'],167);self.assertEqual(result['rejected'],7)


if __name__=='__main__':unittest.main()
