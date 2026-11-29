import unittest, math, json
from pathlib import Path
import rapid_feasibility as F

def row(g=100,c=75,status='OBSERVED'):
    return {'slot':5,'symbol':'TEST/USD','horizon':'15','group':'QUALIFIED','gross_bps':g,'net_bps':None if g is None else g-c,'cost_bps':c,'status':status}
class TestBoundary(unittest.TestCase):
    def test_target_150(self): self.assertAlmostEqual(F.threshold(75,150,1),141.6666666667)
    def test_target_3000(self): self.assertEqual(F.threshold(75,3000,3),85)
    def test_invalid_size(self):
        for q in (0,-1,math.inf):
            with self.assertRaises(ValueError):F.threshold(75,q,1)
    def test_rounding(self):
        self.assertEqual([F.classify(g,100) for g in (100.03,99.97,100,100.01,None)],['ABOVE','BELOW','ROUNDING_ZONE','ROUNDING_ZONE','MISSING'])
    def test_fee_sensitivity(self):
        a=F.evaluate([row()])[0]['scenarios'];self.assertEqual([a[f]['net_bps'] for f in ('25','10','0')],[25,55,75])
    def test_notional(self): self.assertEqual(F.evaluate([row()])[0]['scenarios']['25']['minimum_notional_usd']['1'],400)
    def test_negative(self):
        a=F.evaluate([row(-10)])[0];self.assertIsNone(a['max_fee_per_side_break_even_bps']);self.assertIsNone(a['scenarios']['0']['minimum_notional_usd']['1'])
    def test_missing(self):
        a=F.summarize(F.evaluate([row(None,status='PENDING')]));self.assertEqual(a['observed'],0);self.assertEqual(a['scenarios']['25']['break_even']['MISSING'],1)
    def test_cost_floor(self):
        with self.assertRaises(ValueError):F.evaluate([row(c=49)])
    def test_return_mismatch(self):
        r=row();r['net_bps']=0
        with self.assertRaises(ValueError):F.evaluate([r])
    def test_duplicate(self):
        with self.assertRaises(ValueError):F.evaluate([row(),row()])
    def test_zero_friction(self):self.assertEqual(F.evaluate([row(60)])[0]['zero_friction_targets']['150']['1'],'BELOW')
    def test_archive_replay(self):
        root=Path(__file__).resolve().parent.parent;e11=root/'E11-001_Evidence.zip';e06=root/'E06-002_Evidence.zip'
        if not e11.exists() or not e06.exists():self.skipTest('source archives absent')
        r=F.analyse(e11,e06);self.assertEqual(len(r['rows']),306);self.assertEqual(r['summary']['15']['QUALIFIED']['scenarios']['25']['break_even']['ABOVE'],0);self.assertEqual(r['summary']['15']['ALL']['scenarios']['10']['break_even']['ABOVE'],1);self.assertEqual(r['summary']['15']['ALL']['scenarios']['0']['break_even']['ROUNDING_ZONE'],1)
        p=Path(__file__).resolve().parent/'E13_DISCOVERY_SUMMARY.json';self.assertEqual(json.loads(p.read_text())['record_sha256'],r['record_sha256'])
if __name__=='__main__':unittest.main()
