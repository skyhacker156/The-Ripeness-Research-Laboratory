import json, unittest, tempfile
from pathlib import Path
import rapid_rank as E
import ripeness as R

class RapidRank(unittest.TestCase):
    def vec(self,x): return {k:x for k in E.WEIGHTS}
    def ref(self,*xs): return E.reference({str(i):self.vec(x) for i,x in enumerate(xs)})
    def test_fixed_reference(self):
        d=self.ref(1,2,3); a=E.split(self.vec(1),self.vec(2),d,d)
        self.assertTrue(all(v['reference']==0 for v in a.values()))
    def test_fixed_target(self):
        a=E.split(self.vec(2),self.vec(2),self.ref(1,2,3),self.ref(2,3,4))
        self.assertTrue(all(v['own']==0 for v in a.values()))
    def test_symmetric_identity(self):
        a=E.split(self.vec(1),self.vec(2),self.ref(1,2,3),self.ref(3,4,8))
        for v in a.values(): self.assertAlmostEqual(v['own']+v['reference'],v['delta'])
    def test_constant(self):
        self.assertEqual(E.total(self.vec(5),self.ref(2,2)),0)
    def test_unrankable(self):
        with self.assertRaisesRegex(ValueError,'unrankable'): E.parse({'version':'radar-0.1','weights':E.WEIGHTS,'limits':R.LIMITS,'result':'INSUFFICIENT_COVERAGE'})
    def test_nonfinite(self):
        with self.assertRaisesRegex(ValueError,'nonfinite'): E.vector({'metrics':{field:float('nan') for field in E.KEYS.values()}})
    def test_membership(self):
        v0={'a':self.vec(1),'b':self.vec(2)};v1={**v0,'c':self.vec(10)};d0=E.reference(v0);d1=E.reference(v1)
        def rows(v,d):return {s:{'score':E.total(x,d),'components':E.components(x,d)} for s,x in v.items()}
        p=E.compare((rows(v0,d0),v0,d0,0),(rows(v1,d1),v1,d1,0))
        self.assertEqual(p['entered'],['c']);self.assertEqual(p['common'],2)
        for m in p['members']:
            t=m['totals'];self.assertAlmostEqual(t['own_matched'],0);self.assertAlmostEqual(t['reference_matched'],0);self.assertAlmostEqual(t['membership_contrast'],t['recorded_delta'])
    def test_discovery(self):
        path=Path(__file__).resolve().parent.parent/'runfiles.zip'
        if not path.exists():self.skipTest('original archive not distributed')
        r=E.run(path);self.assertEqual(r['skipped_slots'],list(range(1,8)));self.assertEqual(len(r['pairs']),3)
        p=r['pairs'][-1];m=next(m for m in p['members'] if m['symbol']=='LINK/USD');t=m['totals']
        self.assertEqual(p['entered'],['HYPE/USD','SKY/USD','TRUMP/USD']);self.assertAlmostEqual(t['recorded_delta'],-2.8253,places=4);self.assertAlmostEqual(t['own_matched'],.656,places=3);self.assertLess(abs(t['rounding_residual']),.001)
if __name__=='__main__':unittest.main()
