import unittest
from pathlib import Path
import rapid_development as E
import ripeness as R


def member(s,score,liq,burden,setups):
    return {'symbol':s,'status':'EXCLUDED','score':score,'metrics':{'top_liquidity_usd':liq,'spread_bps':20,'cost_burden':burden},'setups':setups}

class TestDevelopment(unittest.TestCase):
    def test_log_direction(self):
        self.assertGreater(E.log_improvement(2,1),0)
        self.assertLess(E.log_improvement(1,2),0)
        self.assertIsNone(E.log_improvement(None,1))
        self.assertIsNone(E.log_improvement(1,0))
    def test_complete_case_and_missing(self):
        rows=[dict(symbol=s,net_bps={'15':v},**{k:i for k in E.FEATURES}) for i,(s,v) in enumerate([('A',1),('B',2),('C',None)])]
        self.assertEqual(E.association(rows)['n'],2)
        self.assertAlmostEqual(E.association(rows)['spearman_15min']['own_change'],1)
        rows[0]['pressure_improvement']=None
        self.assertEqual(E.association(rows)['n'],1)
        self.assertIsNone(E.association(rows)['spearman_15min']['snapshot_score'])
    def test_constant_factor_and_ties(self):
        rows=[dict(symbol=str(i),net_bps={'15':i},**{k:1 for k in E.FEATURES}) for i in range(3)]
        self.assertIsNone(E.association(rows)['spearman_15min']['own_change'])
    def test_different_selections(self):
        hist=[]
        for i in range(3):
            hist.append({'population':[member('A',3,[10000,5000,2000][i],[1,2,3][i],['M'] if i==2 else []),member('B',2,6000,[3,2,1][i],['M']),member('C',1,[5000,4500,4000][i],2,['M'] if i>0 else [])]})
        rows,c=E.choices_three(hist)
        self.assertEqual(c,{'B':'A','C':'B'})
        self.assertEqual(len(rows),3)
    def test_small_cohort_abstains(self):
        hist=[{'population':[member('A',1,3000,1,['M'])]}]*3
        self.assertEqual(E.choices_three(hist)[1],{})
    def test_paired_missing_and_tie(self):
        by={(1,'A'):{'net_bps':{'5':-1,'15':5,'30':None}},(1,'B'):{'net_bps':{'5':1,'15':None,'30':2}}}
        self.assertEqual(E.paired({'B':'A','C':'A'},by,1)['delta_bps'],{'5':0,'15':0,'30':None})
        self.assertEqual(E.paired({'B':'A','C':'B'},by,1)['status'],'PRIMARY_MISSING')
        self.assertEqual(E.paired({},by,1)['status'],'ABSTAIN')
    def test_leave_link_out(self):
        rows=[dict(symbol=s,net_bps={'15':v},**{k:i for k in E.FEATURES}) for i,(s,v) in enumerate([('A',1),('B',2),('LINK/USD',-1)])]
        self.assertLess(E.association(rows)['spearman_15min']['snapshot_score'],0)
        self.assertAlmostEqual(E.association(rows,'LINK/USD')['spearman_15min']['snapshot_score'],1)
    def test_discovery_replay(self):
        root=Path(__file__).parent.parent
        if not all((root/f).exists() for f in ('runfiles.zip','sentinel_forward_I7.zip')):self.skipTest('original archives not distributed; place beside lab directory')
        r=E.run(root/'runfiles.zip',root/'sentinel_forward_I7.zip')
        self.assertEqual(r['matched_transitions'],68)
        self.assertEqual([s['all']['n'] for s in r['per_transition']],[20,20,28])
        self.assertEqual(r['verified_files'],{'scans':34,'outcomes':11})
        self.assertAlmostEqual(r['median_within_slot_spearman']['snapshot_score'],.35037593985)
        self.assertEqual([p['delta_bps']['15'] for p in r['three_slot_comparisons']],[0,0])
        self.assertEqual([p['arms']['B']['net_bps']['15'] for p in r['three_slot_comparisons']],[42.65,37.97])
        # Match the original v0.1 final-window plan exactly on cohort, choice and score.
        p=R.make_plan(root/'runfiles.zip',True)
        end=r['three_slot_comparisons'][-1]
        self.assertEqual(end['choices'],p['choices'])
        self.assertEqual({x['symbol']:x['ripeness_score'] for x in end['candidates']},{x['symbol']:x['ripeness_score'] for x in p['research_candidates']})
if __name__=='__main__':unittest.main()
