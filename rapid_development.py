"""SL-RP-002-E05: retrospective trajectory/outcome comparison; offline, no authority."""
import argparse, json, math, statistics as S
from pathlib import Path
import ripeness as R
import rapid_rank as A
import rapid_bottleneck as B
import rapid_redundancy as D

VERSION='SL-RP-002-E05-v0.1'
FEATURES=('snapshot_score','score_change','own_change','pressure_improvement','burden_improvement')

def log_improvement(a,b):
    return math.log(a)-math.log(b) if a is not None and b is not None and a>0 and b>0 else None

def feature_rows(pair, by):
    k,j=pair['slot_before'],pair['slot_after']; rows=[]
    for m in pair['members']:
        sym=m['symbol']; x,y=by[k,sym],by[j,sym]; R.require(x['evaluated'] and y['evaluated'],'unevaluated transition')
        t=m['totals']; rows.append({'symbol':sym,'slot':j,'snapshot_score':m['score_after'],'score_change':m['score_after']-m['score_before'],'own_change':t['own_matched'],'reference_change':t['reference_matched'],'membership_contrast':t['membership_contrast'],'pressure_improvement':log_improvement(x['peak_pressure'],y['peak_pressure']),'burden_improvement':log_improvement(x['pressures']['burden'],y['pressures']['burden']),'setup':y['setup'],'net_bps':y['net_bps']})
    return rows

def association(rows, exclude=None):
    # Matched complete cases for every feature, primary horizon only. Missing is not zero.
    eligible=[r for r in rows if r['symbol']!=exclude]
    good=[r for r in eligible if all(R.finite(r[k]) for k in FEATURES) and R.finite(r['net_bps']['15'])]
    out={}
    for k in FEATURES:
        x=[r[k] for r in good]; y=[r['net_bps']['15'] for r in good]
        out[k]=D.corr(D.ranks(x),D.ranks(y)) if len(good)>=2 else None
    return {'n':len(good),'omitted':len(eligible)-len(good),'spearman_15min':out}

def choices_three(history):
    """Same v0.1 B/C formula, extended retrospectively to each complete three-slot window."""
    maps=[R.indexed(sc['population']) for sc in history]; rows=[]
    for sym,m in maps[-1].items():
        hist=[q.get(sym,{}) for q in maps]
        if not all(R.candidate(x) for x in hist):continue
        x=m['metrics']
        if not m.get('setups') or x['spread_bps']>50 or x['top_liquidity_usd']<2000 or not R.finite(m.get('score')):continue
        p=0
        for old in reversed(hist):
            if not set(m['setups']).intersection(old.get('setups') or []):break
            p+=1
        l=[q['metrics']['top_liquidity_usd'] for q in hist]; b=[q['metrics']['cost_burden'] for q in hist]
        rows.append({'symbol':sym,'snapshot_score':m['score'],'setup_persistence':p,'liquidity_stability':min(l)/max(l),'burden_improvement':log_improvement(b[0],b[-1])})
    if len(rows)<2:return rows,{}
    for k in ('snapshot_score','setup_persistence','liquidity_stability','burden_improvement'):
        q=R.percentile({r['symbol']:r[k] for r in rows})
        for r in rows:r[k+'_percentile']=q[r['symbol']]
    for r in rows:r['ripeness_score']=.5*r['snapshot_score_percentile']+.5*S.mean(r[k+'_percentile'] for k in ('setup_persistence','liquidity_stability','burden_improvement'))
    return sorted(rows,key=lambda r:r['symbol']),{arm:sorted(rows,key=lambda r:(-r[k],r['symbol']))[0]['symbol'] for arm,k in [('B','snapshot_score'),('C','ripeness_score')]}

def paired(choices,by,j):
    if not choices:return {'status':'ABSTAIN','arms':{},'delta_bps':{h:None for h in B.HORIZONS}}
    arms={a:{'symbol':s,'net_bps':by[j,s]['net_bps']} for a,s in choices.items()}
    delta={h:round(arms['C']['net_bps'][h]-arms['B']['net_bps'][h],2) if all(R.finite(arms[a]['net_bps'][h]) for a in ('B','C')) else None for h in B.HORIZONS}
    return {'status':'OBSERVED' if delta['15'] is not None else 'PRIMARY_MISSING','arms':arms,'delta_bps':delta}

def run(scans,outcomes):
    rank=A.run(scans); econ=B.evaluate(scans,outcomes)
    R.require(rank['session_sha256']==econ['session_sha256'],'session mismatch')
    for k,v in rank['scan_sha256'].items():R.require(v==econ['scan_sha256'][int(k)-1],'scan mismatch')
    by={(r['slot'],r['symbol']):r for r in econ['rows']}; R.require(len(by)==len(econ['rows']),'duplicate member-slot')
    slots=[]; allrows=[]
    for p in rank['pairs']:
        rows=feature_rows(p,by); allrows+=rows
        slots.append({'from_slot':p['slot_before'],'to_slot':p['slot_after'],'matched':len(rows),'all':association(rows),'without_LINK':association(rows,'LINK/USD')})
    def med(label):
        return {k:S.median(v) if (v:=[s[label]['spearman_15min'][k] for s in slots if s[label]['spearman_15min'][k] is not None]) else None for k in FEATURES}
    d=R.verified(scans); reports={}
    for k,h in rank['scan_sha256'].items():
        _,raw=R.unique(d,f'observation_{int(k):02d}_scan_report.json');R.require(R.digest(raw)==h,'changed scan');reports[int(k)]=R.load(raw)['scan']
    edges={(p['slot_before'],p['slot_after']) for p in rank['pairs']}; decisions=[]
    for j in sorted(reports):
        if (j-2,j-1) not in edges or (j-1,j) not in edges:continue
        rows,choices=choices_three([reports[k] for k in (j-2,j-1,j)]);decisions.append({'slots':[j-2,j-1,j],'candidates':rows,'choices':choices,**paired(choices,by,j)})
    return {'experiment':VERSION,'classification':'RETROSPECTIVE_DISCOVERY_ONLY','order_authority':'NONE','session_sha256':rank['session_sha256'],'scan_sha256':econ['scan_sha256'],'outcome_sha256':econ['outcome_sha256'],'verified_files':econ['verified_files'],'matched_transitions':len(allrows),'per_transition':slots,'median_within_slot_spearman':med('all'),'median_without_LINK':med('without_LINK'),'three_slot_comparisons':decisions,'rows':allrows,'limitations':['Known discovery outcomes; no prospective claims.','Own change uses matched reference distributions including target; algebraic not causal.','All correlations use within-transition matched complete cases; no pooled independence or p-values.','LINK deletion is post-hoc sensitivity, not a selection rule.','Overlapping windows, one session, same symbols; no independent sample claim.','Hypothetical common-deadline net return with scan costs, no fills; legacy record linkage rather than explicit per-outcome provenance.','Three-slot B/C formula unchanged, extended to all available consecutive rankable windows retrospectively; no thresholds changed.']}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--scans',required=True);p.add_argument('--outcomes',required=True);p.add_argument('--out',required=True);a=p.parse_args();r=run(a.scans,a.outcomes)
    with Path(a.out).open('x',encoding='utf-8') as f:json.dump(r,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps({k:v for k,v in r.items() if k not in ('rows','scan_sha256','outcome_sha256')},indent=2))
if __name__=='__main__':main()
