import math, unittest
from pathlib import Path
import rapid_redundancy as E
import ripeness as R

class TestE03(unittest.TestCase):
    def test_linear(self): self.assertAlmostEqual(E.corr([1,2,3],[3,5,7]),1)
    def test_inverse(self): self.assertAlmostEqual(E.corr([1,2,3],[3,2,1]),-1)
    def test_constant(self): self.assertIsNone(E.corr([1,1,1],[1,2,3]))
    def test_ties(self): self.assertEqual(E.ranks([2,1,2,3]),[1.5,0,1.5,3])
    def test_nonfinite(self):
        with self.assertRaises(ValueError): E.corr([1,math.nan],[1,2])
    def test_mismatch(self):
        with self.assertRaises(ValueError): E.corr([1,2],[1,2,3])
    def test_deterministic_order(self): self.assertEqual(E.order({'z':1,'a':1,'b':2}),['b','a','z'])
    def test_discovery(self):
        p=Path(__file__).parent.parent/'runfiles.zip'
        if not p.exists(): self.skipTest('original discovery archive not distributed')
        r=E.run(p); slots=r['slots'];self.assertEqual(r['verified_files'],34)
        self.assertEqual([s['slot'] for s in slots],[8,9,10,11]);self.assertEqual(sum(s['n'] for s in slots),110)
        self.assertAlmostEqual(r['pair_summary']['acceleration|momentum']['median_pearson'],.7222168591255661)
        self.assertEqual(sum(s['relative_volume']['undefined'] for s in slots),80)
        self.assertEqual(sum(s['relative_volume']['zero'] for s in slots),15)
        self.assertTrue(all(s['identity_residuals']['momentum_minus_r5_max_abs']==0 for s in slots))
        self.assertTrue(all(s['identity_residuals']['rv30_minus_sqrt2_rv15_max_abs_bps']<2e-6 for s in slots))
        self.assertEqual(sum(s['ablation']['all_valid']['drop']['rs_universe']['top1_changed'] for s in slots),2)
        self.assertEqual(sum(s['ablation']['research_setup_spread_liquidity']['drop']['rs_universe']['top1_changed'] for s in slots),1)
        self.assertTrue(all(not s['ablation']['all_valid']['drop']['acceleration']['top1_changed'] for s in slots))

if __name__=='__main__':unittest.main()
