import unittest,tempfile,subprocess
from pathlib import Path
from rapid_e30r import net,decision,contrast,summary,verify_clearance,verify_preflight,require_new_output
from preflight import coverage,sha
class Tests(unittest.TestCase):
    def test_cost(self):self.assertAlmostEqual(net(100,100),-1.13595)
    def test_threshold(self):
        for m in (.25,.25+1e-10,.249):self.assertEqual(decision(m,.25),'RETIRED')
        self.assertEqual(decision(.2501,.25),'SURVIVES_PRIMARY_ONLY');self.assertEqual(decision(0,-1),'RETIRED')
    def test_uniform(self):
        a={'A':2,'B':0,'C':1};r=dict(pick='A',original=a,primary=a,secondary=a);self.assertEqual(contrast([r])['primary']['median'],1);self.assertEqual(contrast([r],'B')['primary']['median'],.5);self.assertEqual(contrast([r],'B',False)['primary']['median'],1);self.assertEqual(contrast([r],'A')['primary']['n'],0);self.assertEqual(contrast([r],'B')['primary']['fewer_than_five_benchmark_members'],1)
    def test_ties(self):self.assertEqual(summary([0,1,-1])['ties'],1)
    def test_coverage(self):
        g={(0,'A',0):[0,1,1,1,1,1]};self.assertTrue(coverage(g,0,'A',0,300));self.assertFalse(coverage(g,0,'A',0,600));g[0,'A',0][5]=0;self.assertFalse(coverage(g,0,'A',0,300))
    def test_existing_output(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'out';p.touch()
            with self.assertRaisesRegex(ValueError,'already exists'):require_new_output(p)
    def test_preflight_mismatch(self):
        with self.assertRaisesRegex(ValueError,'preflight mismatch'):verify_preflight({'a':1},{'a':2})
    def test_clearance(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);f=p/'a';f.write_bytes(b'a');mf=p/'E30R_SHA256SUMS.txt';mf.write_text(sha(b'a')+'  a\n')
            def git(*a):return subprocess.check_output(['git',*a],cwd=p,text=True).strip()
            git('init','-q');git('add','.');git('-c','user.name=Test','-c','user.email=test@example.invalid','commit','-qm','fixture');h=git('rev-parse','HEAD');c=dict(disposition='ARBITER_VERIFIED_EXECUTION_AUTHORIZED',commit=h,manifest_sha256=sha(mf.read_bytes()),review_reference='synthetic fixture')
            self.assertEqual(verify_clearance(p,c),h)
            with self.assertRaisesRegex(ValueError,'clearance required'):verify_clearance(p,{})
            with self.assertRaisesRegex(ValueError,'HEAD mismatch'):verify_clearance(p,dict(c,commit='0'*40))
            f.write_bytes(b'b')
            with self.assertRaisesRegex(ValueError,'not clean'):verify_clearance(p,c)
            git('add','.');git('-c','user.name=Test','-c','user.email=test@example.invalid','commit','-qm','bad manifest')
            with self.assertRaisesRegex(ValueError,'manifest mismatch'):verify_clearance(p,dict(c,commit=git('rev-parse','HEAD')))
if __name__=='__main__':unittest.main()
