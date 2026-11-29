import json, tempfile, unittest, zipfile
from pathlib import Path
import rapid_bottleneck as E

class TestBottleneck(unittest.TestCase):
    def member(self,s=25,l=1000,b=1.5):
        return {'metrics':{'spread_bps':s,'top_liquidity_usd':l,'cost_burden':b},'reasons':['cost burden 1.5 above 1','top-of-book liquidity below $2000']}
    def test_pressure_direction(self):
        self.assertEqual(E.pressures(self.member()),{'spread':.5,'liquidity':2.,'burden':1.5})
    def test_boundary(self):
        self.assertEqual(E.binding(E.pressures(self.member(50,2000,1))),['burden','liquidity','spread'])
    def test_zero_liquidity(self):
        p=E.pressures(self.member(l=0));self.assertIsNone(p['liquidity']);self.assertEqual(E.binding(p),['liquidity'])
    def test_bad_metric(self):
        for m in (self.member(l=-1),self.member(b=float('nan')),self.member(b=0)):
            with self.assertRaises(ValueError):E.pressures(m)
    def test_unevaluated(self):
        self.assertIsNone(E.failures(self.member(),False));self.assertEqual(E.failures(self.member(),True),['burden','liquidity'])
    def test_missing_not_zero(self):
        s=E.return_summary([{'net_bps':{'5':None,'15':0,'30':1}}]);self.assertEqual(s['5']['n'],0);self.assertIsNone(s['5']['median_bps']);self.assertEqual(s['15']['positive'],0);self.assertEqual(s['30']['positive'],1)
    def test_manifest_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);(p/'r.json').write_text('{}');(p/'SHA256SUMS.txt').write_text(E.digest(b'{}')+'  r.json\n');(p/'r.json').write_text('changed')
            with self.assertRaises(ValueError):E.verified(p)
    def test_discovery(self):
        p=Path(__file__).parent.parent
        if not (p/'runfiles.zip').exists() or not (p/'sentinel_forward_I7.zip').exists():self.skipTest('original archives not distributed; place beside lab directory')
        r=E.evaluate(p/'runfiles.zip',p/'sentinel_forward_I7.zip'); self.assertEqual((r['records'],r['evaluated'],r['unevaluated']),(211,110,101));self.assertEqual(r['gate_failure_counts'],{'spread':28,'liquidity':50,'burden':108});self.assertEqual(r['binding_counts'],{'burden':67,'liquidity':43});self.assertEqual(r['transition_summary']['matched'],68);self.assertEqual(r['evaluated_outcomes']['15']['positive'],4);self.assertEqual(r['pressure_bands']['(1,1.25]']['records'],1);self.assertEqual(r['pressure_bands']['(1,1.25]']['outcomes']['15']['positive'],0)
    def test_wrong_outcome_link(self):
        p=Path(__file__).parent.parent
        if not (p/'runfiles.zip').exists() or not (p/'sentinel_forward_I7.zip').exists():self.skipTest('original archives absent')
        with tempfile.TemporaryDirectory() as t:
            d=Path(t); src=E.verified(p/'sentinel_forward_I7.zip')
            for i,(name,b) in enumerate(src.items()):
                sub=d/str(i);sub.mkdir();r=json.loads(b)
                if i==0:r['comparison_outcome_record']['evaluation_start_ns']='0'
                b=json.dumps(r).encode();(sub/'outcome_report.json').write_bytes(b);(sub/'SHA256SUMS.txt').write_text(E.digest(b)+'  outcome_report.json\n')
            with self.assertRaisesRegex(ValueError,'outcome linkage'):E.evaluate(p/'runfiles.zip',d)
if __name__=='__main__':unittest.main()
