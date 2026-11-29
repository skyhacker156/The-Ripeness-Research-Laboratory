import json, tempfile, unittest, zipfile
from pathlib import Path
import rapid_transience as E

R={'status':'RANKED','metrics':{'r5':.1},'setups':['MOMENTUM'],'reasons':[]}
X=lambda *reasons: {'status':'EXCLUDED','metrics':{'r5':.1},'reasons':list(reasons),'setups':[]}
class TransitionTests(unittest.TestCase):
    def test_persist(self): self.assertEqual(E.transition(R,R,True),('PERSISTED',[]))
    def test_unrankable_precedes_member(self): self.assertEqual(E.transition(R,R,False),('UNOBSERVED_SNAPSHOT',[]))
    def test_stale_is_not_loss(self): self.assertEqual(E.transition(R,{'status':'NO_VALID_DATA','reasons':['stale or missing quote']},True),('UNOBSERVED_INSTRUMENT',[]))
    def test_missing_is_not_loss(self): self.assertEqual(E.transition(R,{},True),('UNOBSERVED_INSTRUMENT',[]))
    def test_setup_loss(self): self.assertEqual(E.transition(R,X('no setup'),True),('EVALUATED_LOSS',['SETUP']))
    def test_multiple_gates(self): self.assertEqual(E.transition(R,X('no setup','cost burden 2 above 1','top-of-book liquidity below $2000','spread above 50'),True),('EVALUATED_LOSS',['SETUP','SPREAD','LIQUIDITY','COST_BURDEN']))
    def test_unknown_reason(self): self.assertEqual(E.transition(R,X('unknown'),True),('EVALUATED_LOSS',['OTHER_OR_UNKNOWN']))
    def test_invalid_origin(self):
        with self.assertRaises(ValueError): E.transition(X('no setup'),R,True)
    def test_momentum_signs(self): self.assertEqual(E.momentum_failures({'r5':0,'r15':-1,'acceleration':1,'rs_btc':-1},'X/USD'),(['r15','rs_btc'],['r5']))
    def test_btc_no_relative_gate(self): self.assertEqual(E.momentum_failures({'r5':1,'r15':1,'acceleration':1,'rs_btc':-1},'BTC/USD'),([],[]))
    def test_censoring_and_no_bridging(self):
        es=E.episodes({'A':['RANKED','RANKED','UNOBSERVED_INSTRUMENT','RANKED','EVALUATED_NOT_RANKED']})
        self.assertEqual([r['observed_count'] for r in es],[2,1]);self.assertTrue(es[0]['left_censored'] and es[0]['right_censored'] and es[1]['left_censored']);self.assertFalse(es[1]['right_censored'])
    def test_window_end_censored(self): self.assertTrue(E.episodes({'A':['EVALUATED_NOT_RANKED','RANKED']})[0]['right_censored'])
    def test_seal_tamper(self):
        x={'a':1};x['record_sha256']=E.sha(E.canonical(x));E.check_seal(x);x['a']=2
        with self.assertRaises(ValueError): E.check_seal(x)
    def test_manifest_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.zip'
            with zipfile.ZipFile(p,'w') as z:z.writestr('a.json','bad');z.writestr('SHA256SUMS.txt','0'*64+'  a.json\n')
            with self.assertRaises(ValueError): E.load_archive(p)
    def test_duplicate_symbol(self):
        with self.assertRaises(ValueError): E.indexed([{'symbol':'X'},{'symbol':'X'}])
    def test_archive_replay(self):
        p=Path(__file__).resolve().parent.parent/'E06-002_Evidence.zip'
        if not p.exists():self.skipTest('original E06-002 archive absent')
        a=E.analyse(p);self.assertEqual(a,json.loads(Path(__file__).with_name('E10_DISCOVERY_SUMMARY.json').read_text(encoding='utf-8')))
        self.assertEqual(a['transition_counts'],{'PERSISTED':3,'UNOBSERVED_INSTRUMENT':4,'UNOBSERVED_SNAPSHOT':2,'EVALUATED_LOSS':5});self.assertEqual(a['sealed_choices'],{})
        self.assertEqual(len(a['episodes']),11);self.assertTrue(all(v['positive']==0 and v['observed']==20 for v in a['final_outcomes_only']['by_horizon'].values()))
if __name__=='__main__':unittest.main()
