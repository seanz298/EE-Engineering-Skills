"""Exercise the CLI that an agent or engineer would actually call."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = {f.stem: f for f in ROOT.glob('skills/*/scripts/*.py')}

class Tools(unittest.TestCase):
    def cli(self, tool, *args, data='', code=0):
        p = subprocess.run([sys.executable, TOOLS[tool], *args], input=data,
                           text=True, capture_output=True, timeout=15)
        self.assertEqual(p.returncode, code, p.stderr + p.stdout)
        return json.loads(p.stdout) if p.stdout else None

    def test_reflection(self):
        r = self.cli('si','--z0','50','--source','50','--load','open')
        self.assertEqual((r['gamma_load'],r['gamma_source']), (1,0))

    def test_skew(self):
        r = self.cli('si','--path','30@6','20@7','--other','50@6','--edge-ps','500')
        self.assertEqual(r['path_minus_other_ps'],20)
        self.assertAlmostEqual(r['round_trip_over_edge'],1.28)

    def test_adc(self):
        r = self.cli('acquisition','ddr','--msps','80','--channels','1','--bits','12','--lanes','4')
        self.assertEqual(r['per_lane_mbps'],240)

    def test_jitter(self):
        r = self.cli('acquisition','jitter','--fin-mhz','100','--rms-fs','300','400')
        self.assertEqual(r['total_rms_fs'],500)

    def test_schedule(self):
        r = self.cli('response','scan,30,125','usb,70,1000,120,25','display,200,10000')
        self.assertAlmostEqual(r['utilization'],0.33)
        self.assertEqual(r['results'][1]['status'],'exceeds_budget')

    def test_deadline(self):
        self.assertEqual(self.cli('response','a,1,2','b,1,2')['results'][1]['slack_us'],0)

    def test_invalid(self):
        self.cli('response','bad,1,0',code=2)

    def test_axi(self):
        trace = (ROOT/'examples/stall.csv').read_text()
        for sample,code in [(trace,1),(trace.replace('4422','3322'),0)]:
            r = self.cli('axis_trace','-','--width-bytes','2','--packet-bytes','4',data=sample,code=code)
            self.assertEqual(r['valid_bytes'],4)
            self.assertEqual(r['errors'],code)

    def test_incomplete(self):
        self.cli('axis_trace','-','--width-bytes','1',data='cycle,valid,ready,data,keep,last\n1,1,0,1,1,1\n',code=3)

    def test_sine(self):
        data = subprocess.check_output([sys.executable,ROOT/'examples/tone.py'],text=True)
        r = self.cli('spectrum','-','--fs','48000','--band','980','1020',data=data)
        self.assertAlmostEqual(r['mean'],1.65)
        self.assertAlmostEqual(r['band_rms'],0.2/2**0.5)
        self.assertEqual(r['dominant_non_dc_bin']['hz'],1000)
        self.assertAlmostEqual(r['dominant_non_dc_bin']['amplitude_peak'],0.2)
