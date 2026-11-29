import json, os, unittest
from pathlib import Path
from unittest.mock import patch
import rapid_baseline as E
import rapid_prospective as P
import ripeness as R
import test_rapid_prospective as T

class Rules(unittest.TestCase):
    def setUp(self):
        self.rows=[{'symbol':'A','snapshot_score':3,'ripeness_score':.25},{'symbol':'B','snapshot_score':2,'ripeness_score':.75},{'symbol':'C','snapshot_score':1,'ripeness_score':.5}]
        self.scan={'population':[{'symbol':s,'metrics':{'r5':a,'r15':b,'cost_bps_roundtrip':70}} for s,a,b in [('A',.02,.03),('B',.01,.01),('C',-.02,.04)]]};self.bc={'B':'A','C':'B'}
    def test_distinct_rules(self):
        _,c=E.choices(self.rows,self.bc,self.scan);self.assertEqual(c,{'B':'A','C':'B','M5':'A','M15':'C','R5':'C','CASH':None})
        v={s:{h:n for h in E.H} for s,n in [('A',-10),('B',30),('C',-20)]};r=E.compare(c,v);self.assertEqual(r['primary_C_minus_M15_bps'],50);self.assertEqual(r['C_minus']['CASH']['15'],30)
    def test_tie_lexicographic(self):
        for x in self.scan['population']:x['metrics']['r5']=x['metrics']['r15']=-.01
        _,c=E.choices(self.rows[::-1],self.bc,self.scan);self.assertEqual((c['M5'],c['M15'],c['R5']),('A','A','A'))
    def test_no_selection_on_missing_input(self):
        self.scan['population'][2]['metrics']['r15']=float('nan')
        with self.assertRaisesRegex(ValueError,'invalid baseline'):E.choices(self.rows,self.bc,self.scan)
    def test_mismatched_bc(self):
        with self.assertRaisesRegex(ValueError,'B/C selection mismatch'):E.choices(self.rows,{'B':'B','C':'A'},self.scan)
    def test_missing_not_zero(self):
        _,c=E.choices(self.rows,self.bc,self.scan);r=E.compare(c,{'B':{'15':30}});self.assertIsNone(r['primary_C_minus_M15_bps']);self.assertEqual(r['status'],'PRIMARY_MISSING');self.assertEqual(r['C_minus']['CASH']['15'],30)
    def test_abstention(self):
        self.assertEqual(E.choices(self.rows[:1],{},self.scan),([],{}));self.assertEqual(E.compare({},{} )['status'],'ABSTAIN')
    def test_replay(self):
        # Explicit environment variables or the user's conventional archive location.
        scans=Path(os.environ.get('E08_SCANS',str(Path(__file__).resolve().parent.parent/'runfiles.zip')));out=Path(os.environ.get('E08_OUTCOMES',str(scans.parent/'sentinel_forward_I7.zip')))
        if not scans.exists() or not out.exists():self.skipTest('discovery archives not present')
        r=E.replay(scans,out);self.assertEqual(r['input_evidence']['verified_files'],{'scans':34,'outcomes':11});self.assertEqual([w['slots'] for w in r['windows']],[[8,9,10],[9,10,11]]);self.assertEqual([w['primary_C_minus_M15_bps'] for w in r['windows']],[0,0]);self.assertEqual([w['arms']['R5']['net_bps']['15'] for w in r['windows']],[-95.62,-55.34])

class Controller(unittest.TestCase):
    def setUp(self):
        self.f=T.Trial();self.f.setUp();self.addCleanup(self.f.doCleanups);f=self.f;self.root=f.base/'E08-trial'
        for r in f.docs.values():
            for i,m in enumerate(r.get('scan',{}).get('population',[])):m['metrics'].update(r5=[.03,.02,.01][i],r15=[.03,.02,.01][i])
        f.bundle(f.scans,f.docs)
        with patch('rapid_baseline.time.time_ns',return_value=f.t+1):E.register(self.root,'unused',f.rev)
    def plan(self):
        with patch('rapid_baseline.time.time_ns',return_value=self.f.cut+P.NS):return E.plan(self.root,self.f.scans,'unused')
    def score(self,now=None):
        with patch('rapid_baseline.time.time_ns',return_value=now if now is not None else self.f.mature+P.NS):return E.score(self.root,self.f.out)
    def test_end_to_end(self):
        p=self.plan();self.assertEqual(p['choices']['M15'],'A/USD');self.assertEqual(p['choices']['C'],'B/USD');r=self.score();self.assertEqual(r['primary_C_minus_M15_bps'],40);self.assertEqual(r['custody'],P.CUSTODY);self.assertEqual(r['C_minus']['CASH']['15'],30)
        with self.assertRaisesRegex(ValueError,'already closed'):self.score()
    def test_early_outcome(self):
        self.plan()
        with self.assertRaisesRegex(ValueError,'not mature'):self.score(self.f.mature-1)
    def test_bad_provenance(self):
        self.plan();self.f.od['outcome_report.json']['comparison_outcome_record']['members'][0]['outcomes']['15']['reference_provenance']='RAW_CLOSE';self.f.bundle(self.f.out,self.f.od)
        with self.assertRaisesRegex(ValueError,'provenance'):self.score()
    def test_missing_primary(self):
        self.plan();self.f.od['outcome_report.json']['comparison_outcome_record']['members'][0]['outcomes']['15']={'status':'MISSING'};self.f.bundle(self.f.out,self.f.od);self.assertIsNone(self.score()['primary_C_minus_M15_bps'])
    def test_late_plan(self):
        with patch('rapid_baseline.time.time_ns',return_value=self.f.dl+1):
            with self.assertRaises(ValueError):E.plan(self.root,self.f.scans,'unused')
    def test_registration_order(self):
        self.f.docs['observation_session_report.json']['snapshots'][0]['scheduled_ns']=str(self.f.t);self.f.bundle(self.f.scans,self.f.docs)
        with self.assertRaisesRegex(ValueError,'predates E08'):self.plan()
    def test_blocked_revision(self):
        with self.assertRaisesRegex(ValueError,'blocked'):E.register(self.f.base/'bad','unused',next(iter(P.BLOCKED)))
    def test_close_preserves_attempt(self):
        r=E.close(self.root,'acquisition failed');self.assertEqual(r['status'],'UNAVAILABLE')
        with self.assertRaises(FileExistsError):E.close(self.root,'replacement')
        with self.assertRaisesRegex(ValueError,'closed'):self.plan()
    def test_no_replacement(self):
        self.plan()
        with self.assertRaisesRegex(ValueError,'already'):self.plan()
    def test_wrong_cost(self):
        self.plan();self.f.od['outcome_report.json']['comparison_outcome_record']['members'][0]['roundtrip_cost_bps']=71;self.f.bundle(self.f.out,self.f.od)
        with self.assertRaisesRegex(ValueError,'cost mismatch'):self.score()

if __name__=='__main__':unittest.main()
