"""SL-RP-002-E06: one manual, offline-controlled prospective comparison. No network/orders."""
import argparse, datetime as dt, hashlib, json, re, subprocess, time
from pathlib import Path
import ripeness as R
VERSION='SL-RP-002-E06-v0.1'
NS=10**9
BASE=Path(__file__).resolve().parent
BASE_HASH='a5e94b06f6d222e65c1909545c44f239f96a578690b79ecb9645b2d31da04a63'
BLOCKED={'11fcb3b3884d57289aaf1e070119699a242dea96','57e6d705fa4df1b509c48d077b216a92b9e974cd','4bea81df5198c3522246020c485da5a50c2e0a71'}
WEIGHTS={'acceleration':.5,'cost_burden':-1.,'log_relvol':.5,'momentum':1.,'rs_universe':1.}
CUSTODY='UNVERIFIED_EXTERNAL_RECEIPTS_REQUIRED'
require=R.require

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def seal(x): return dict(x,record_sha256=R.digest(R.canonical(x)))
def check(x):
    require(x.get('record_sha256')==R.digest(R.canonical({k:v for k,v in x.items() if k!='record_sha256'})),'record hash mismatch')
    return x

def read(p): return check(json.loads(Path(p).read_bytes()))
def write(p,x):
    with Path(p).open('x',encoding='utf-8',newline='\n') as f: json.dump(x,f,indent=2,allow_nan=False);f.write('\n')
    return x

def iso(n): return dt.datetime.fromtimestamp(n//NS,dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
def utc(s):
    require(s.endswith('Z'),'UTC timestamp required');return int(dt.datetime.fromisoformat(s[:-1]+'+00:00').timestamp())*NS

def hashes():
    h={n:sha(BASE/n) for n in ('ripeness.py','rapid_prospective.py','E06_PROTOCOL.md')}
    require(h['ripeness.py']==BASE_HASH,'original Ripeness scoring bytes differ');return h

def git_state(path):
    def cmd(*a):return subprocess.check_output(['git','-C',str(path),*a],text=True).strip()
    rev=cmd('rev-parse','HEAD');require(not cmd('status','--porcelain'),'EAR worktree must be clean');return rev

def register(root,ear_path,reviewed_commit,now=None):
    now=time.time_ns() if now is None else now
    require(re.fullmatch('[0-9a-f]{40}',reviewed_commit) and reviewed_commit not in BLOCKED,'reviewed corrected EAR revision required; known blocked revision refused')
    require(git_state(ear_path)==reviewed_commit,'EAR revision mismatch')
    d=Path(root);d.mkdir(parents=True,exist_ok=False)
    return write(d/'registration.json',seal({'version':VERSION,'trial_id':d.name,'registered_ns':str(now),'start_by_ns':str(now+300*NS),'stop_by_ns':str(now+3600*NS),'ear_commit':reviewed_commit,'files':hashes(),'order_authority':'NONE','custody':CUSTODY,'review_status':'Founder supplied reviewed revision; not independently certified by script'}))

def registration(root):
    a=read(Path(root)/'registration.json');require(a['version']==VERSION and a['files']==hashes(),'registration/version mismatch');return a

def plan(root,scans,ear_path,now=None):
    live=now is None;now=time.time_ns() if live else now;d=Path(root);a=registration(d)
    require(not (d/'result.json').exists() and not (d/'plan.json').exists(),'trial already planned or closed')
    require(git_state(ear_path)==a['ear_commit'],'EAR revision changed')
    v=R.verified(scans);_,sb=R.unique(v,'observation_session_report.json');s=R.load(sb)
    start=utc(s['started_utc']);reg=int(a['registered_ns'])
    require(reg//NS*NS<=start<=int(a['start_by_ns']),'session did not start in registration window')
    require(s['limits']['observation_window_s']==600 and s['limits']['acquisition_allowance_s']==45 and s['limits']['late_tolerance_s']==15,'grid mismatch')
    require(not s.get('interrupted') and not s.get('stopped') and not s.get('clock_discontinuities'),'interrupted or clock-discontinuous session')
    snaps=R.indexed([dict(x,symbol=x['slot']) for x in s['snapshots']]);require(set(snaps)==set(range(11)),'eleven accounted slots required')
    require(set(range(11))<=set(s.get('artifact_committed_slots',[])) and not s.get('uncommitted_slots'),'session artifacts not committed')
    require(int(snaps[0]['scheduled_ns'])>=reg,'session predates registration')
    for k in (8,9,10):
        sn=snaps[k];require(sn['status']=='COMPLETED' and sn.get('rankable') and not sn.get('clock_discontinuity_s'),'final three slots must be rankable and complete')
        _,rb=R.unique(v,f'observation_{k+1:02d}_scan_report.json');r=R.load(rb)
        require(r['scan']['limits']==R.LIMITS and r['scan']['weights']==WEIGHTS,'radar settings mismatch')
        require(reg<=int(r['population_record']['information_cutoff_ns'])<=now,'cutoff outside registered chronology')
    p=R.seal(R.make_plan(scans,False,now=now));require(p['mode']=='PROSPECTIVE_LOCAL_CLOCK_ONLY','not prospective plan')
    require(int(p['decision_deadline_ns'])+1800*NS<=int(a['stop_by_ns']),'outcome would mature beyond trial budget')
    envelope=seal({'version':VERSION,'registration_sha256':a['record_sha256'],'trial_id':a['trial_id'],'ear_commit':a['ear_commit'],'plan':p,'order_authority':'NONE','custody':CUSTODY})
    require(not live or time.time_ns()<=int(p['decision_deadline_ns']),'plan computation exceeded deadline')
    write(d/'plan.json',envelope)
    return envelope

def getplan(root):
    d=Path(root);a=registration(d);x=read(d/'plan.json');p=x['plan']
    require(x['registration_sha256']==a['record_sha256'] and x['trial_id']==a['trial_id'] and x['ear_commit']==a['ear_commit'],'plan linkage mismatch')
    require(p['plan_sha256']==R.digest(R.canonical({k:v for k,v in p.items() if k!='plan_sha256'})) and p['script_sha256']==BASE_HASH and p['version']==R.VERSION and p['mode']=='PROSPECTIVE_LOCAL_CLOCK_ONLY','inner plan mismatch')
    return a,x,p

def score(root,outcomes=None,now=None):
    now=time.time_ns() if now is None else now;d=Path(root);a,x,p=getplan(d)
    require(not (d/'result.json').exists(),'trial already closed')
    require(now<=int(a['stop_by_ns']),'trial budget expired; close as unavailable')
    delta={h:None for h in ('5','15','30')};arms={};evidence=None
    if not p['choices']:
        status='ABSTAIN';require(outcomes is None,'abstention requires no outcomes')
    else:
        require(set(p['choices'])=={'B','C'},'unexpected arms')
        require(now>=int(p['decision_deadline_ns'])+1800*NS,'outcomes not mature')
        require(outcomes is not None,'outcomes required')
        v=R.verified(outcomes); matches=[b for k,b in v.items() if Path(k).name=='outcome_report.json' and R.load(b).get('parent_record_id')==p['final_population_id']]
        require(len(matches)==1,'exactly one matching outcome report required');b=matches[0];evidence=R.digest(b);r=R.load(b);o=r['comparison_outcome_record']
        require(r['source']=='LIVE_READ_ONLY_DATA_KEYLESS' and o['parent_record_id']==p['final_population_id'] and o['evaluation_start_ns']==p['decision_deadline_ns'],'outcome linkage/source mismatch')
        require(int(p['decision_deadline_ns'])+1800*NS<=int(o['observation_cursor_ns'])<=now,'outcome cursor invalid')
        by=R.indexed(o['members']);candidates=R.indexed(p['research_candidates'])
        for arm,sym in p['choices'].items():
            m=by.get(sym);net={h:None for h in delta};states={h:'MEMBER_MISSING' for h in delta}
            if m is not None:
                cost=m['roundtrip_cost_bps'];require(R.finite(cost) and cost>=0 and cost==candidates[sym]['roundtrip_cost_bps'],'cost provenance mismatch')
                for h in delta:
                    z=m['outcomes'].get(h,{});states[h]=z.get('status','MISSING')
                    if states[h]!='OBSERVED':continue
                    require(z.get('reference_provenance')=='DEADLINE_BAR_CLOSE' and m.get('reference_provenance')=='DEADLINE_BAR_CLOSE','explicit deadline provenance required')
                    g,n=z.get('gross_return'),z.get('net_of_estimated_cost');ref=m.get('reference_close')
                    require(R.finite(ref) and ref>0 and R.finite(g) and R.finite(n) and abs(n-(g-cost/10000))<=1.1e-6,'invalid reference or cost arithmetic')
                    net[h]=round(n*10000,2)
            arms[arm]={'symbol':sym,'net_bps':net,'outcome_status':states}
        for h in delta:
            if all(arms[k]['net_bps'][h] is not None for k in ('B','C')):delta[h]=round(arms['C']['net_bps'][h]-arms['B']['net_bps'][h],2)
        status='OBSERVED' if delta['15'] is not None else 'PRIMARY_MISSING'
    return write(d/'result.json',seal({'version':VERSION,'trial_id':a['trial_id'],'registration_sha256':a['record_sha256'],'plan_envelope_sha256':x['record_sha256'],'outcome_sha256':evidence,'status':status,'choices':p['choices'],'abstain_reason':p['abstain_reason'],'arms':arms,'C_minus_B_bps':delta,'primary_15min_bps':delta['15'],'recorded_ns':str(now),'custody':CUSTODY,'order_authority':'NONE','interpretation':'one descriptive hypothetical comparison; no predictive superiority or execution claim'}))

def close(root,reason,now=None):
    now=time.time_ns() if now is None else now;d=Path(root);a=registration(d);require(reason.strip(),'reason required')
    x=read(d/'plan.json') if (d/'plan.json').exists() else None
    if x: getplan(d)
    return write(d/'result.json',seal({'version':VERSION,'trial_id':a['trial_id'],'registration_sha256':a['record_sha256'],'plan_envelope_sha256':x['record_sha256'] if x else None,'status':'UNAVAILABLE','reason':reason,'recorded_ns':str(now),'primary_15min_bps':None,'custody':CUSTODY,'order_authority':'NONE'}))

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',required=True);sp=ap.add_subparsers(dest='cmd',required=True)
    a=sp.add_parser('register');a.add_argument('--ear-path',required=True);a.add_argument('--reviewed-ear-commit',required=True)
    a=sp.add_parser('plan');a.add_argument('--ear-path',required=True);a.add_argument('--scans',required=True)
    a=sp.add_parser('score');a.add_argument('--outcomes')
    a=sp.add_parser('close');a.add_argument('--reason',required=True)
    a=ap.parse_args();d=a.root
    if a.cmd=='register':r=register(d,a.ear_path,a.reviewed_ear_commit)
    elif a.cmd=='plan':r=plan(d,a.scans,a.ear_path)
    elif a.cmd=='score':r=score(d,a.outcomes)
    else:r=close(d,a.reason)
    print(json.dumps(r,indent=2,allow_nan=False))
    if a.cmd in ('register','plan'):
        print('EXTERNAL COMMITMENT:',VERSION,a.cmd,r['trial_id'],r['record_sha256'])
        if a.cmd=='register':print('START BY UTC:',iso(int(r['start_by_ns'])))
        else:
            dl=int(r['plan']['decision_deadline_ns']);print('RECEIPT DEADLINE UTC:',iso(dl));print('OUTCOMES MATURE UTC:',iso(dl+1800*NS))
if __name__=='__main__':main()
