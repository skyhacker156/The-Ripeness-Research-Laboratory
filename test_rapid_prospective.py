import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import rapid_prospective as E
import ripeness as R

class Trial(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.base=Path(self.tmp.name);self.root=self.base/'trial'; self.t=E.utc('2027-01-01T00:00:00Z');self.rev='a'*40
        self.mock=patch('rapid_prospective.git_state',return_value=self.rev);self.mock.start();self.addCleanup(self.mock.stop);self.addCleanup(self.tmp.cleanup)
        self.a=E.register(self.root,'unused',self.rev,now=self.t)
        self.cut=self.t+661*E.NS;self.dl=self.cut+300*E.NS;self.mature=self.dl+1800*E.NS
        self.scans=self.base/'scans';self.scans.mkdir();self.out=self.base/'out';self.out.mkdir()
        self.docs={};sn=[];ids={}
        for k in range(11):
            c=self.cut-(10-k)*60*E.NS;pid=f'synthetic-{k}';ids[str(k)]=pid
            sn.append({'slot':k,'status':'COMPLETED','rankable':True,'scheduled_ns':str(c-E.NS),'population_record_id':pid,'information_cutoff_ns':str(c),'admissible_until_ns':str(c+40*E.NS),'clock_discontinuity_s':None})
            j=max(0,k-8);rows=[]
            for i,s in enumerate(('A/USD','B/USD','C/USD')):
                rows.append({'symbol':s,'status':'EXCLUDED','score':[10,9,0][i],'reasons':['synthetic'],'setups':['MOMENTUM'] if i!=0 or k==10 else [],'metrics':{'cost_burden':[.8+j*.3,1.6-j*.3,1.4][i],'top_liquidity_usd':[5000+j*5000,8000,3000+j*100][i],'spread_bps':20,'cost_bps_roundtrip':70}})
            self.docs[f'observation_{k+1:02d}_scan_report.json']={'source':'LIVE_READ_ONLY_PAPER','scan':{'version':'radar-0.1','result':'NO_QUALIFYING_OPPORTUNITY','limits':R.LIMITS,'weights':E.WEIGHTS,'population':rows},'population_record':{'record_id':pid,'reference_source':'RAW_CLOSE','information_cutoff_ns':str(c)},'longitudinal_record':{'population_record_id':pid,'common_information_cutoff_ns':str(c),'decision_deadline_ns':str(c+300*E.NS),'evaluation_start_ns':str(c+300*E.NS)}}
        self.docs['observation_session_report.json']={'started_utc':E.iso(self.t+60*E.NS),'source':'LIVE_READ_ONLY_PAPER','limits':{'thresholds':R.LIMITS,'scheduled_slots':11,'interval_s':60,'observation_window_s':600,'acquisition_allowance_s':45,'late_tolerance_s':15},'snapshots':sn,'population_record_ids':ids,'clock_discontinuities':[],'artifact_committed_slots':list(range(11)),'uncommitted_slots':[]}
        self.bundle(self.scans,self.docs)
        members=[{'symbol':s,'reference_close':10,'reference_provenance':'DEADLINE_BAR_CLOSE','roundtrip_cost_bps':70,'outcomes':{str(h):{'status':'OBSERVED','reference_provenance':'DEADLINE_BAR_CLOSE','gross_return':g,'net_of_estimated_cost':g-.007} for h in (5,15,30)}} for s,g in [('A/USD',.006),('B/USD',.01)]]
        self.od={'outcome_report.json':{'source':'LIVE_READ_ONLY_DATA_KEYLESS','parent_record_id':'synthetic-10','comparison_outcome_record':{'parent_record_id':'synthetic-10','evaluation_start_ns':str(self.dl),'reference_source':'RAW_CLOSE','observation_cursor_ns':str(self.mature),'members':members}}};self.bundle(self.out,self.od)
    def bundle(self,d,docs):
        sums=[]
        for n,x in docs.items():
            b=json.dumps(x).encode();(d/n).write_bytes(b);sums.append(R.digest(b)+'  '+n)
        (d/'SHA256SUMS.txt').write_text('\n'.join(sums)+'\n')
    def plan(self):return E.plan(self.root,self.scans,'unused',now=self.cut+E.NS)
    def score(self):return E.score(self.root,self.out,now=self.mature+E.NS)
    def test_synthetic_divergence(self):
        p=self.plan();self.assertEqual(p['plan']['choices'],{'B':'A/USD','C':'B/USD'});r=self.score();self.assertEqual(r['primary_15min_bps'],40);self.assertEqual(r['custody'],E.CUSTODY)
        with self.assertRaises(ValueError):self.score()
    def test_blocked_revision(self):
        with self.assertRaisesRegex(ValueError,'blocked'):E.register(self.base/'bad','unused',next(iter(E.BLOCKED)),now=self.t)
    def test_no_replacement(self):
        self.plan()
        with self.assertRaisesRegex(ValueError,'already'):self.plan()
    def test_late_plan(self):
        with self.assertRaisesRegex(ValueError,'outside prospective'):E.plan(self.root,self.scans,'unused',now=self.dl+1)
    def test_wrong_commit(self):
        with patch('rapid_prospective.git_state',return_value='b'*40):
            with self.assertRaisesRegex(ValueError,'revision changed'):self.plan()
    def test_uncommitted(self):
        self.docs['observation_session_report.json']['artifact_committed_slots'].remove(10);self.bundle(self.scans,self.docs)
        with self.assertRaisesRegex(ValueError,'not committed'):self.plan()
    def test_clock_jump(self):
        self.docs['observation_session_report.json']['clock_discontinuities']=[{'slot':10,'seconds':8}];self.bundle(self.scans,self.docs)
        with self.assertRaisesRegex(ValueError,'clock-discontinuous'):self.plan()
    def test_early_outcome(self):
        self.plan()
        with self.assertRaisesRegex(ValueError,'not mature'):E.score(self.root,self.out,now=self.mature-1)
    def test_wrong_provenance(self):
        self.plan();self.od['outcome_report.json']['comparison_outcome_record']['members'][0]['outcomes']['15']['reference_provenance']='RAW_CLOSE';self.bundle(self.out,self.od)
        with self.assertRaisesRegex(ValueError,'deadline provenance'):self.score()
    def test_missing_primary(self):
        self.plan();self.od['outcome_report.json']['comparison_outcome_record']['members'][1]['outcomes']['15']={'status':'NO_REFERENCE_AT_START'};self.bundle(self.out,self.od);r=self.score();self.assertEqual(r['status'],'PRIMARY_MISSING');self.assertIsNone(r['primary_15min_bps'])
    def test_abstain(self):
        for k in (9,10,11):self.docs[f'observation_{k:02d}_scan_report.json']['scan']['population']=self.docs[f'observation_{k:02d}_scan_report.json']['scan']['population'][:1]
        self.bundle(self.scans,self.docs);self.assertFalse(self.plan()['plan']['choices']);self.assertEqual(E.score(self.root,now=self.cut+2*E.NS)['status'],'ABSTAIN')
    def test_budget(self):
        self.plan()
        with self.assertRaisesRegex(ValueError,'budget expired'):E.score(self.root,self.out,now=self.t+3601*E.NS)
        self.assertEqual(E.close(self.root,'budget expired',now=self.t+3601*E.NS)['status'],'UNAVAILABLE')
    def test_identical_selection(self):
        for k in (9,10,11):
            for row in self.docs[f'observation_{k:02d}_scan_report.json']['scan']['population']:
                row['metrics']['cost_burden']=1;row['metrics']['top_liquidity_usd']=8000;row['setups']=['MOMENTUM']
        self.bundle(self.scans,self.docs);self.assertEqual(self.plan()['plan']['choices'],{'B':'A/USD','C':'A/USD'});self.assertEqual(self.score()['primary_15min_bps'],0)
if __name__=='__main__':unittest.main()
