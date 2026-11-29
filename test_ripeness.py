import json, tempfile, unittest, zipfile
from pathlib import Path
import ripeness as R

class TestLab(unittest.TestCase):
    def test_percentile_ties(self): self.assertEqual(R.percentile({'a':1,'b':1,'c':2}),{'a':.25,'b':.25,'c':1})
    def test_singleton(self): self.assertEqual(R.percentile({'a':1}),{'a':.5})
    def test_invalid_candidate(self): self.assertFalse(R.candidate({'status':'NO_VALID_DATA','metrics':{'cost_burden':1,'top_liquidity_usd':2000,'spread_bps':2}}))
    def test_nan(self): self.assertFalse(R.finite(float('nan')))
    def test_manifest_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); (p/'a.json').write_bytes(b'{}'); (p/'SHA256SUMS.txt').write_text(R.digest(b'{}')+'  a.json\n'); self.assertEqual(R.verified(p)['a.json'],b'{}'); (p/'a.json').write_bytes(b'changed')
            with self.assertRaises(ValueError): R.verified(p)
    def test_plan_tamper(self):
        p=R.seal({'choices':{},'version':R.VERSION});p['choices']={'C':'fake'}
        with self.assertRaisesRegex(ValueError,'plan hash mismatch'): R.score(p,'unused')
    def test_discovery_replay(self):
        root=Path(__file__).parent.parent
        if not (root/'runfiles.zip').exists():self.skipTest('discovery archives not distributed; place original archives beside lab directory')
        p=R.seal(R.make_plan(root/'runfiles.zip',True));r=R.score(p,root/'sentinel_forward_I7.zip');self.assertEqual(p['choices'],{'B':'LINK/USD','C':'LINK/USD'});self.assertEqual(r['primary_15min_bps'],0);self.assertEqual(r['arms']['B']['net_bps']['15'],37.97)
    def test_discovery_refused(self):
        root=Path(__file__).parent.parent
        if not (root/'runfiles.zip').exists():self.skipTest('discovery archive absent')
        with self.assertRaisesRegex(ValueError,'known discovery'):R.make_plan(root/'runfiles.zip',False)
if __name__=='__main__':unittest.main()
