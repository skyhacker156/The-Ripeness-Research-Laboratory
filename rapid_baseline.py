"""SL-RP-002-E08: offline conventional baselines, no network or orders."""
import argparse, json, time
from pathlib import Path
import ripeness as R
import rapid_prospective as P

VERSION='SL-RP-002-E08-v0.1'
H=('5','15','30')
ARMS=('B','C','M5','M15','R5','CASH')
BASE=Path(__file__).resolve().parent
NS=10**9

def choices(rows,bc,scan):
    by=R.indexed(scan['population']); candidates=R.indexed(rows)
    if not bc:
        R.require(len(rows)<2,'unexpected abstention with sufficient candidates')
        return [],{}
    R.require(len(rows)>=2 and set(bc)=={'B','C'} and set(bc.values())<=set(candidates),'bad B/C choices')
    out=[]
    for s,r in sorted(candidates.items()):
        m=by[s]; x=m['metrics']; v={k:x.get(k) for k in ('r5','r15','cost_bps_roundtrip')}
        R.require(all(R.finite(n) for n in v.values()) and v['cost_bps_roundtrip']>=0,'invalid baseline inputs')
        R.require(R.finite(r['snapshot_score']) and R.finite(r['ripeness_score']),'invalid B/C score')
        if 'roundtrip_cost_bps' in r:R.require(r['roundtrip_cost_bps']==v['cost_bps_roundtrip'],'candidate cost mismatch')
        out.append(dict(symbol=s,snapshot_score=r['snapshot_score'],ripeness_score=r['ripeness_score'],**v))
    def select(k,d=1):return min(out,key=lambda r:(-d*r[k],r['symbol']))['symbol']
    R.require(bc=={'B':select('snapshot_score'),'C':select('ripeness_score')},'B/C selection mismatch')
    return out,dict(bc,M5=select('r5'),M15=select('r15'),R5=select('r5',-1),CASH=None)

def compare(selected,values):
    if not selected:return {'status':'ABSTAIN','arms':{},'C_minus':{},'primary_C_minus_M15_bps':None}
    R.require(set(selected)==set(ARMS) and selected['CASH'] is None,'unexpected arms')
    arms={a:{'symbol':s,'net_bps':{h:0.0 if a=='CASH' else values.get(s,{}).get(h) for h in H}} for a,s in selected.items()}
    for a in arms.values():R.require(all(x is None or R.finite(x) for x in a['net_bps'].values()),'invalid net value')
    delta={a:{h:round(arms['C']['net_bps'][h]-arms[a]['net_bps'][h],2) if all(arms[b]['net_bps'][h] is not None for b in ('C',a)) else None for h in H} for a in ARMS if a!='C'}
    p=delta['M15']['15'];return {'status':'OBSERVED' if p is not None else 'PRIMARY_MISSING','arms':arms,'C_minus':delta,'primary_C_minus_M15_bps':p}

def hashes():
    return {n:P.sha(BASE/n) for n in ('rapid_baseline.py','E08_PROTOCOL.md','ripeness.py','rapid_prospective.py','E06_PROTOCOL.md')}

def replay(scans,outcomes):
    import rapid_bottleneck as E02
    import rapid_development as E05
    import rapid_rank as E01
    import rapid_redundancy as E03
    base=E02.evaluate(scans,outcomes); d=R.verified(scans); _,sb=R.unique(d,'observation_session_report.json');sess=R.load(sb)
    snap={s['slot']+1:s for s in sess['snapshots']}; by={(r['slot'],r['symbol']):r['net_bps'] for r in base['rows']}
    reports={}; windows=[]
    for k,h in enumerate(base['scan_sha256'],1):
        _,b=R.unique(d,f'observation_{k:02d}_scan_report.json');R.require(R.digest(b)==h,'scan changed during replay');reports[k]=R.load(b)['scan']
        R.require(reports[k]['weights']==P.WEIGHTS,'weights mismatch')
    for j in range(3,12):
        slots=list(range(j-2,j+1)); ss=[snap[k] for k in slots]
        if not all(s['rankable'] and s['status']=='COMPLETED' and not s.get('clock_discontinuity_s') for s in ss):continue
        cuts=[int(s['information_cutoff_ns']) for s in ss];R.require(all(45*NS<=b-a<=75*NS for a,b in zip(cuts,cuts[1:])),'cutoff spacing mismatch')
        rows,bc=E05.choices_three([reports[k] for k in slots]); c,selected=choices(rows,bc,reports[j]);v={s:by[j,s] for s in selected.values() if s is not None}
        windows.append({'slots':slots,'candidate_count':len(rows),'candidates':c,'choices':selected,**compare(selected,v)})
    return {'version':VERSION,'mode':'RETROSPECTIVE_DISCOVERY_ONLY','order_authority':'NONE','input_evidence':{k:base[k] for k in ('session_sha256','scan_sha256','outcome_sha256','verified_files')},'code_sha256':dict(hashes(),**{Path(m.__file__).name:P.sha(m.__file__) for m in (E01,E02,E03,E05)}),'windows':windows,'limitations':['Same known discovery session; overlapping windows are dependent.','Price-only rules inherit Sentinel research cohort.','Legacy comparison outcome linkage and cost arithmetic checked by E02; explicit per-horizon reference provenance absent.','No prospective or execution claim.']}

def reg(root):
    d=Path(root);a=P.read(d/'E08_registration.json');e=P.registration(d)
    R.require(a['version']==VERSION and a['files']==hashes() and a['e06_registration_sha256']==e['record_sha256'] and a['trial_id']==e['trial_id']==d.name and a['ear_commit']==e['ear_commit'] and int(e['registered_ns'])<=int(a['registered_ns'])<=int(e['start_by_ns']),'E08 registration mismatch')
    return a,e

def register(root,ear_path,commit):
    d=Path(root);files=hashes();e=P.register(d,ear_path,commit);a=P.seal({'version':VERSION,'trial_id':d.name,'registered_ns':str(time.time_ns()),'e06_registration_sha256':e['record_sha256'],'ear_commit':commit,'files':files,'custody':P.CUSTODY,'order_authority':'NONE'})
    return P.write(d/'E08_registration.json',a)

def plan(root,scans,ear_path):
    d=Path(root);a,e=reg(d);R.require(not (d/'E08_plan.json').exists() and not (d/'E08_result.json').exists(),'already planned or closed')
    v=R.verified(scans);_,sb=R.unique(v,'observation_session_report.json');s=R.load(sb);sn=next(x for x in s['snapshots'] if x['slot']==0)
    R.require(int(sn['scheduled_ns'])>=int(a['registered_ns']),'acquisition predates E08 registration')
    x=P.plan(d,scans,ear_path);p=x['plan'];_,raw=R.unique(v,'observation_11_scan_report.json');R.require(R.digest(raw)==p['scan_sha256'][-1] and R.digest(sb)==p['session_sha256'],'scan/session mismatch')
    rows,selected=choices(p['research_candidates'],p['choices'],R.load(raw)['scan'])
    now=time.time_ns();R.require(now<=int(p['decision_deadline_ns']),'E08 plan late')
    return P.write(d/'E08_plan.json',P.seal({'version':VERSION,'trial_id':a['trial_id'],'registration_sha256':a['record_sha256'],'e06_plan_sha256':x['record_sha256'],'sealed_ns':str(now),'decision_deadline_ns':p['decision_deadline_ns'],'population_id':p['final_population_id'],'candidate_count':len(p['research_candidates']),'candidates':rows,'choices':selected,'custody':P.CUSTODY,'order_authority':'NONE'}))

def outcome_values(p,outcomes,now):
    deadline=int(p['decision_deadline_ns']);R.require(now>=deadline+1800*NS,'outcomes not mature')
    v=R.verified(outcomes);matches=[b for k,b in v.items() if Path(k).name=='outcome_report.json' and R.load(b).get('parent_record_id')==p['population_id']];R.require(len(matches)==1,'expected one matching outcome report')
    b=matches[0];r=R.load(b);o=r['comparison_outcome_record'];R.require(r['source']=='LIVE_READ_ONLY_DATA_KEYLESS' and o['parent_record_id']==p['population_id'] and int(o['evaluation_start_ns'])==deadline and deadline+1800*NS<=int(o['observation_cursor_ns'])<=now,'outcome provenance/timing mismatch')
    by=R.indexed(o['members']);costs=R.indexed(p['candidates']);values={}
    for s in set(p['choices'].values())-{None}:
        m=by.get(s);values[s]={h:None for h in H}
        if m is None:continue
        c=m['roundtrip_cost_bps'];R.require(R.finite(c) and c>=0 and c==costs[s]['cost_bps_roundtrip'],'cost mismatch')
        for h in H:
            z=m['outcomes'].get(h,{});
            if z.get('status')!='OBSERVED':continue
            g,n,ref=z.get('gross_return'),z.get('net_of_estimated_cost'),m.get('reference_close');R.require(z.get('reference_provenance')==m.get('reference_provenance')=='DEADLINE_BAR_CLOSE' and all(R.finite(y) for y in (g,n,ref)) and ref>0 and abs(n-(g-c/10000))<=1.1e-6,'invalid observed outcome provenance/arithmetic')
            values[s][h]=round(n*10000,2)
    return values,R.digest(b)

def score(root,outcomes=None):
    d=Path(root);a,e=reg(d);p=P.read(d/'E08_plan.json');_,x,inner=P.getplan(d);now=time.time_ns()
    R.require(not (d/'E08_result.json').exists() and p['version']==VERSION and p['registration_sha256']==a['record_sha256'] and p['e06_plan_sha256']==x['record_sha256'] and p['trial_id']==a['trial_id'] and p['population_id']==inner['final_population_id'] and p['decision_deadline_ns']==inner['decision_deadline_ns'],'plan linkage mismatch or already closed')
    R.require(int(a['registered_ns'])<=int(p['sealed_ns'])<=int(p['decision_deadline_ns']) and now<=int(e['stop_by_ns']),'invalid plan chronology or budget')
    if p['choices']:
        R.require(outcomes is not None,'outcomes required');values,h=outcome_values(p,outcomes,now)
    else:
        R.require(outcomes is None,'no outcome acquisition for abstention');values,h={},None
    R.require(time.time_ns()<=int(e['stop_by_ns']),'budget exceeded during scoring')
    return P.write(d/'E08_result.json',P.seal({'version':VERSION,'trial_id':a['trial_id'],'registration_sha256':a['record_sha256'],'plan_sha256':p['record_sha256'],'outcome_sha256':h,'recorded_ns':str(time.time_ns()),'custody':P.CUSTODY,'order_authority':'NONE',**compare(p['choices'],values)}))

def close(root,reason):
    d=Path(root);a,e=reg(d);R.require(reason.strip(),'reason required');p=P.read(d/'E08_plan.json') if (d/'E08_plan.json').exists() else None
    return P.write(d/'E08_result.json',P.seal({'version':VERSION,'trial_id':a['trial_id'],'registration_sha256':a['record_sha256'],'plan_sha256':p['record_sha256'] if p else None,'recorded_ns':str(time.time_ns()),'status':'UNAVAILABLE','reason':reason,'custody':P.CUSTODY,'order_authority':'NONE'}))

def main():
    ap=argparse.ArgumentParser(description=__doc__);sp=ap.add_subparsers(dest='cmd',required=True)
    r=sp.add_parser('replay');r.add_argument('--scans',required=True);r.add_argument('--outcomes',required=True);r.add_argument('--out',required=True)
    for name in ('register','plan','score','close'):
        r=sp.add_parser(name);r.add_argument('--root',required=True)
        if name in ('register','plan'):r.add_argument('--ear-path',required=True)
        if name=='register':r.add_argument('--reviewed-ear-commit',required=True)
        if name=='plan':r.add_argument('--scans',required=True)
        if name=='score':r.add_argument('--outcomes')
        if name=='close':r.add_argument('--reason',required=True)
    a=ap.parse_args()
    if a.cmd=='replay':result=replay(a.scans,a.outcomes);P.write(a.out,result)
    elif a.cmd=='register':result=register(a.root,a.ear_path,a.reviewed_ear_commit)
    elif a.cmd=='plan':result=plan(a.root,a.scans,a.ear_path)
    elif a.cmd=='score':result=score(a.root,a.outcomes)
    else:result=close(a.root,a.reason)
    print(json.dumps(result,indent=2,allow_nan=False))
    if a.cmd in ('register','plan'):print('E08 COMMITMENT:',result['trial_id'],result['record_sha256'])
    if a.cmd=='plan':
        t=int(result['decision_deadline_ns']);print('RECEIPT DEADLINE UTC:',P.iso(t));print('OUTCOMES MATURE UTC:',P.iso(t+1800*NS))
if __name__=='__main__':main()
