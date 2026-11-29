"""SL-RP-001 v0.1 | offline research only; standard library; no trading or network."""
import argparse, hashlib, json, math, re, statistics, time, zipfile
from pathlib import Path, PurePosixPath

VERSION='SL-RP-001-v0.1'
NS=10**9
RANKABLE={'OPPORTUNITIES','NO_QUALIFYING_OPPORTUNITY'}
LIMITS={'max_bar_age_s':150,'max_cost_burden':1.0,'max_quote_age_s':15,'max_spread_bps':50.0,'min_bars':255,'min_coverage':0.5,'min_top_liquidity_usd':2000.0}
DISCOVERY='5a40f056024d88531657eef1974769e7ede43df570c3e02ee05a7322394b8303'

def require(ok,msg):
    if not ok: raise ValueError(msg)
def digest(b): return hashlib.sha256(b).hexdigest()
def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def load(b): return json.loads(b)
def finite(x): return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def indexed(rows):
    d={r['symbol']:r for r in rows}; require(len(d)==len(rows),'duplicate symbols'); return d

def files(path):
    p=Path(path)
    if p.is_file():
        with zipfile.ZipFile(p) as z:
            pairs=[(n.replace('\\','/'),z.read(n)) for n in z.namelist() if not n.endswith(('/','\\'))]
    else: pairs=[(f.relative_to(p).as_posix(),f.read_bytes()) for f in p.rglob('*') if f.is_file()]
    d=dict(pairs); require(len(d)==len(pairs),'duplicate paths'); return d

def verified(path):
    d=files(path); checked={}
    for n,b in d.items():
        if PurePosixPath(n).name!='SHA256SUMS.txt': continue
        for line in b.decode('utf-8-sig').splitlines():
            h,rel=line.split(maxsplit=1); rel=rel.strip().replace('\\','/')
            k=str(PurePosixPath(n).parent/rel)
            require(k in d and digest(d[k])==h.lower(),f'hash mismatch or missing: {k}')
            require(k not in checked,f'duplicate manifest entry: {k}'); checked[k]=d[k]
    require(checked,'no verified files'); return checked

def unique(d,name):
    matches=[(k,v) for k,v in d.items() if PurePosixPath(k).name==name]
    require(len(matches)==1,f'expected one verified {name}'); return matches[0]

def percentile(values):
    # Midrank ties; higher values always better; singleton neutral.
    n=len(values); return {s: (sum(x<v for x in values.values())+(sum(x==v for x in values.values())-1)/2)/(n-1) if n>1 else .5 for s,v in values.items()}

def candidate(m):
    x=m.get('metrics') or {}; keys=['cost_burden','top_liquidity_usd','spread_bps']
    return m.get('status') in ('EXCLUDED','RANKED') and all(finite(x.get(k)) for k in keys) and x['cost_burden']>0 and x['top_liquidity_usd']>0

def make_plan(path, discovery=False, now=None):
    now=time.time_ns() if now is None else now
    d=verified(path); _,sb=unique(d,'observation_session_report.json'); sess=load(sb)
    require(sess['source']=='LIVE_READ_ONLY_PAPER','not live read-only evidence')
    require(sess['limits']['thresholds']==LIMITS and sess['limits']['scheduled_slots']==11 and sess['limits']['interval_s']==60,'configuration mismatch')
    snaps={s['slot']:s for s in sess['snapshots']}; require(len(snaps)==len(sess['snapshots']),'duplicate slots')
    require(10 in snaps and snaps[10]['status']=='COMPLETED','final slot absent or not completed; record session as unavailable')
    reports=[]; hashes=[]
    for k in (8,9,10):
        if k not in snaps or snaps[k]['status']!='COMPLETED': reports.append(None); hashes.append(None); continue
        _,b=unique(d,f'observation_{k+1:02d}_scan_report.json'); r=load(b); p=r['population_record']; l=r['longitudinal_record']
        require(r['source']=='LIVE_READ_ONLY_PAPER' and p['reference_source']=='RAW_CLOSE' and r['scan']['version']=='radar-0.1','source/reference/version mismatch')
        require(p['record_id']==sess['population_record_ids'][str(k)]==snaps[k]['population_record_id']==l['population_record_id'],'population linkage mismatch')
        require(int(p['information_cutoff_ns'])==int(snaps[k]['information_cutoff_ns'])==int(l['common_information_cutoff_ns']),'cutoff mismatch')
        require(int(p['information_cutoff_ns'])<=int(snaps[k]['admissible_until_ns']),'overdue snapshot')
        require(int(l['decision_deadline_ns'])-int(p['information_cutoff_ns'])==300*NS,'deadline mismatch')
        require(l['evaluation_start_ns']==l['decision_deadline_ns'],'comparison start mismatch')
        reports.append(r); hashes.append(digest(b))
    final=reports[-1]; p=final['population_record']; cutoff=int(p['information_cutoff_ns']); deadline=int(final['longitudinal_record']['decision_deadline_ns'])
    require(discovery or p['record_id']!=DISCOVERY,'known discovery session; use --discovery')
    require(discovery or cutoff<=now<=deadline,'outside prospective decision window; use --discovery for retrospective work')
    rows=[]; reason=None
    if not all(r and r['scan']['result'] in RANKABLE and not snaps[k].get('clock_discontinuity_s') for k,r in zip((8,9,10),reports)):
        reason='three consecutive evaluated snapshots unavailable'
    else:
        cuts=[int(r['population_record']['information_cutoff_ns']) for r in reports]
        require(all(45*NS<=b-a<=75*NS for a,b in zip(cuts,cuts[1:])),'unexpected cutoff spacing')
        maps=[indexed(r['scan']['population']) for r in reports]
        for sym,m in maps[-1].items():
            hist=[q.get(sym,{}) for q in maps]
            if not all(candidate(x) for x in hist): continue
            x=m['metrics']
            # Research cohort ONLY. Burden gate is deliberately not a cohort restriction.
            if not m.get('setups') or x['spread_bps']>50 or x['top_liquidity_usd']<2000 or not finite(m.get('score')): continue
            persistence=0
            for old in reversed(hist):
                if not set(m['setups']).intersection(old.get('setups') or []): break
                persistence+=1
            burden=[old['metrics']['cost_burden'] for old in hist]; liq=[old['metrics']['top_liquidity_usd'] for old in hist]
            rows.append({'symbol':sym,'snapshot_score':m['score'],'setup_persistence':persistence,'liquidity_stability':min(liq)/max(liq),'burden_improvement':math.log(burden[0])-math.log(burden[-1]),'burden':burden,'liquidity':liq,'setups':m['setups'],'roundtrip_cost_bps':x['cost_bps_roundtrip'],'canonical_status':m['status'],'canonical_reasons':m['reasons']})
        if len(rows)<2: reason='fewer than two matched research candidates'
    choices={}
    if reason is None:
        for key in ('snapshot_score','setup_persistence','liquidity_stability','burden_improvement'):
            pct=percentile({r['symbol']:r[key] for r in rows})
            for r in rows:r[key+'_percentile']=pct[r['symbol']]
        for r in rows:r['ripeness_score']=.5*r['snapshot_score_percentile']+.5*statistics.mean(r[k+'_percentile'] for k in ('setup_persistence','liquidity_stability','burden_improvement'))
        for arm,key in [('B','snapshot_score'),('C','ripeness_score')]: choices[arm]=sorted(rows,key=lambda r:(-r[key],r['symbol']))[0]['symbol']
    return {'version':VERSION,'mode':'DISCOVERY_REPLAY' if discovery else 'PROSPECTIVE_LOCAL_CLOCK_ONLY','order_authority':'NONE','created_ns':str(now),'final_population_id':p['record_id'],'information_cutoff_ns':str(cutoff),'decision_deadline_ns':str(deadline),'session_sha256':digest(sb),'scan_sha256':hashes,'research_candidates':sorted(rows,key=lambda r:r['symbol']),'choices':choices,'abstain_reason':reason,'script_sha256':digest(Path(__file__).read_bytes())}

def seal(plan):return dict(plan,plan_sha256=digest(canonical(plan)))
def score(plan,path):
    check={k:v for k,v in plan.items() if k!='plan_sha256'}
    require(plan['plan_sha256']==digest(canonical(check)),'plan hash mismatch')
    require(plan['version']==VERSION and plan['script_sha256']==digest(Path(__file__).read_bytes()),'version/script mismatch')
    if not plan['choices']:return {'plan_sha256':plan['plan_sha256'],'mode':plan['mode'],'status':'ABSTAIN','reason':plan['abstain_reason']}
    d=verified(path); found=[]
    for k,b in d.items():
        if PurePosixPath(k).name!='outcome_report.json': continue
        r=load(b)
        if r.get('parent_record_id')==plan['final_population_id']:found.append(r)
    require(len(found)==1,'expected exactly one verified matching outcome report')
    r=found[0]; o=r['comparison_outcome_record']; require(r['source']=='LIVE_READ_ONLY_DATA_KEYLESS' and o['parent_record_id']==plan['final_population_id'] and o['evaluation_start_ns']==plan['decision_deadline_ns'] and o['reference_source']=='RAW_CLOSE','outcome linkage/reference mismatch')
    require(int(o['observation_cursor_ns'])>=int(plan['decision_deadline_ns'])+30*60*NS,'outcome cursor before full maturation')
    by=indexed(o['members']); res={}
    for arm,sym in plan['choices'].items():
        m=by[sym]; expected=next(c['roundtrip_cost_bps'] for c in plan['research_candidates'] if c['symbol']==sym); require(m['roundtrip_cost_bps']==expected,'cost provenance mismatch'); require(finite(m['reference_close']) and m['reference_close']>0 and finite(m['roundtrip_cost_bps']),'invalid outcome reference/cost')
        res[arm]={'symbol':sym,'net_bps':{}}
        for h in ('5','15','30'):
            a=m['outcomes'][h]; g=a.get('gross_return'); n=a.get('net_of_estimated_cost')
            if a['status']!='OBSERVED' or not finite(g) or not finite(n): res[arm]['net_bps'][h]=None; continue
            require(abs(n-(g-m['roundtrip_cost_bps']/10000))<=1.1e-6,'inconsistent cost arithmetic')
            res[arm]['net_bps'][h]=round(n*10000,2)
    delta={h:round(res['C']['net_bps'][h]-res['B']['net_bps'][h],2) if all(res[a]['net_bps'][h] is not None for a in ('B','C')) else None for h in ('5','15','30')}
    return {'plan_sha256':plan['plan_sha256'],'mode':plan['mode'],'status':'OBSERVED' if delta['15'] is not None else 'PRIMARY_MISSING','arms':res,'C_minus_B_bps':delta,'primary_15min_bps':delta['15'],'order_authority':'NONE','interpretation':'hypothetical paired comparison; no independent custody or execution claim'}

def main():
    ap=argparse.ArgumentParser(description=__doc__); sub=ap.add_subparsers(dest='cmd',required=True)
    p=sub.add_parser('plan');p.add_argument('--scans',required=True);p.add_argument('--discovery',action='store_true');p.add_argument('--out',required=True)
    p=sub.add_parser('score');p.add_argument('--plan',required=True);p.add_argument('--outcomes',required=True);p.add_argument('--out',required=True)
    a=ap.parse_args(); result=seal(make_plan(a.scans,a.discovery)) if a.cmd=='plan' else score(load(Path(a.plan).read_bytes()),a.outcomes)
    if a.cmd=='plan' and not a.discovery: require(time.time_ns()<=int(result['decision_deadline_ns']),'plan computation exceeded deadline')
    with Path(a.out).open('x',encoding='utf-8') as f: json.dump(result,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps({k:v for k,v in result.items() if k!='research_candidates'},indent=2))
if __name__=='__main__':main()
