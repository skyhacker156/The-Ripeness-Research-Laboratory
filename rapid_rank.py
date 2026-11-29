"""SL-RP-002-E01: offline cross-sectional score sensitivity, no execution authority."""
import argparse, json, math, statistics
from pathlib import Path
import ripeness as R

VERSION = 'SL-RP-002-E01-v0.1'
WEIGHTS = {'rs_universe':1.0,'momentum':1.0,'acceleration':0.5,'log_relvol':0.5,'cost_burden':-1.0}
KEYS = {k: ('r15' if k=='rs_universe' else k) for k in WEIGHTS}
TOL = 0.002  # fixed diagnostic tolerance per component, not a trading threshold

def vector(m):
    v={k:m['metrics'][field] for k,field in KEYS.items()}
    R.require(all(R.finite(x) for x in v.values()), 'nonfinite score input')
    return v

def reference(rows):
    R.require(len(rows)>=2,'reference needs at least two members')
    return {k:(statistics.fmean(m[k] for m in rows.values()),statistics.pstdev(m[k] for m in rows.values())) for k in WEIGHTS}

def components(v,ref):
    return {k: w*(v[k]-ref[k][0])/ref[k][1] if ref[k][1] else 0.0 for k,w in WEIGHTS.items()}

def total(v,ref): return sum(components(v,ref).values())

def split(v0,v1,d0,d1):
    a,b,c,d=[components(v,ref) for v,ref in [(v0,d0),(v1,d0),(v0,d1),(v1,d1)]]
    return {k:{'own':((b[k]-a[k])+(d[k]-c[k]))/2,'reference':((c[k]-a[k])+(d[k]-b[k]))/2,'delta':d[k]-a[k]} for k in WEIGHTS}

def parse(sc):
    R.require(sc['version']=='radar-0.1' and sc['weights']==WEIGHTS and sc['limits']==R.LIMITS,'configuration mismatch')
    R.require(sc['result'] in R.RANKABLE,'unrankable')
    allrows=R.indexed(sc['population']); rows={s:m for s,m in allrows.items() if m['status'] in ('RANKED','EXCLUDED')}
    R.require(len(rows)==sc['coverage']['valid'],'population count mismatch')
    R.require(set(rows)<=set(sc['universe']) and len(set(sc['universe']))==sc['coverage']['eligible'],'universe mismatch')
    v={s:vector(m) for s,m in rows.items()}; d=reference(v); err=0.0
    for s,m in rows.items():
        R.require(R.finite(m['score']) and set(m['components'])==set(WEIGHTS),'missing score components')
        a=components(v[s],d)
        R.require(all(R.finite(m['components'][k]) for k in WEIGHTS),'nonfinite component')
        R.require(abs(sum(m['components'].values())-m['score'])<=0.00011,'stored component sum mismatch')
        err=max(err,max(abs(a[k]-m['components'][k]) for k in WEIGHTS))
    R.require(err<=TOL,f'rounded reconstruction mismatch {err}')
    return rows,v,d,err

def compare(a,b):
    m0,v0,d0,e0=a; m1,v1,d1,e1=b
    shared=sorted(v0.keys() & v1.keys()); c0=reference({s:v0[s] for s in shared}); c1=reference({s:v1[s] for s in shared})
    results=[]
    for s in shared:
        full=split(v0[s],v1[s],d0,d1); common=split(v0[s],v1[s],c0,c1)
        per={}
        for k in WEIGHTS:
            f0=components(v0[s],d0)[k];f1=components(v1[s],d1)[k]
            g0=components(v0[s],c0)[k];g1=components(v1[s],c1)[k]
            per[k]={'own_matched':common[k]['own'],'reference_matched':common[k]['reference'],'membership_contrast':(f1-g1)-(f0-g0),'full_own':full[k]['own'],'full_reference':full[k]['reference'],'reconstructed_delta':full[k]['delta'],'recorded_delta':m1[s]['components'][k]-m0[s]['components'][k]}
        totals={k:sum(x[k] for x in per.values()) for k in next(iter(per.values()))}
        totals['rounding_residual']=totals['recorded_delta']-totals['reconstructed_delta']
        R.require(abs(totals['own_matched']+totals['reference_matched']+totals['membership_contrast']-totals['reconstructed_delta'])<1e-9,'decomposition identity')
        results.append({'symbol':s,'score_before':m0[s]['score'],'score_after':m1[s]['score'],'common_score_before':total(v0[s],c0),'common_score_after':total(v1[s],c1),'factors':per,'totals':totals})
    return {'valid_before':len(v0),'valid_after':len(v1),'common':len(shared),'entered':sorted(v1.keys()-v0.keys()),'departed':sorted(v0.keys()-v1.keys()),'reconstruction_max_component_error':max(e0,e1),'members':results}

def run(path):
    verified=R.verified(path); _,sb=R.unique(verified,'observation_session_report.json'); session=R.load(sb)
    R.require(session['source']=='LIVE_READ_ONLY_PAPER','not live read-only session')
    slots=R.indexed([dict(s,symbol=str(s['slot'])) for s in session['snapshots']]); pairs=[]; prev=None; skipped=[]; hashes={}; unavailable_pairs=[]
    committed=session.get('artifact_committed_slots')
    for k in range(session['limits']['scheduled_slots']):
        sn=slots.get(str(k),{})
        if sn.get('status')!='COMPLETED' or not sn.get('rankable') or sn.get('clock_discontinuity_s') or (committed is not None and k not in committed):
            skipped.append(k+1);prev=None;continue
        _,b=R.unique(verified,f'observation_{k+1:02d}_scan_report.json'); rep=R.load(b);p=rep['population_record']
        R.require(rep['source']=='LIVE_READ_ONLY_PAPER' and p['record_id']==sn['population_record_id']==session['population_record_ids'][str(k)],'source/population mismatch')
        cut=int(p['information_cutoff_ns']);R.require(cut==int(sn['information_cutoff_ns'])==int(rep['scan']['information_cutoff_ns']) and cut<=int(sn['admissible_until_ns']),'cutoff mismatch')
        hashes[str(k+1)]=R.digest(b); cur=parse(rep['scan'])
        if prev and k==prev[0]+1:
            if not 45*R.NS<=cut-prev[1]<=75*R.NS:
                unavailable_pairs.append({'before':k,'after':k+1,'reason':'cutoff spacing outside 45–75 s'})
            elif len(prev[2][1].keys() & cur[1].keys())<2:
                unavailable_pairs.append({'before':k,'after':k+1,'reason':'fewer than two matched members'})
            else:
                pairs.append(dict(compare(prev[2],cur),slot_before=k,slot_after=k+1))
        prev=(k,cut,cur)
    return {'version':VERSION,'classification':'DESCRIPTIVE_REPLAY_ONLY','order_authority':'NONE','session_sha256':R.digest(sb),'scan_sha256':hashes,'skipped_slots':skipped,'unavailable_pairs':unavailable_pairs,'pairs':pairs,'notes':['Recorded rounded metrics, not original full-precision inputs.','Reference distribution includes target itself; own/reference decomposition is algebraic, not causal.','Membership contrast is the difference of full-minus-common scores at each endpoint, not a causal effect of entry/exit.','Unrankable slots and gaps are not compared.','No outcome data, no thresholds changed, no predictive claim.']}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--scans',required=True);ap.add_argument('--out',required=True);a=ap.parse_args(); r=run(a.scans)
    with Path(a.out).open('x',encoding='utf-8') as f: json.dump(r,f,indent=2,allow_nan=False);f.write('\n')
    print(f'{VERSION}: {len(r["pairs"])} adjacent rankable pairs; skipped slots {r["skipped_slots"]}; no authority')
    for p in r['pairs']:
        print(f'{p["slot_before"]}->{p["slot_after"]}: {p["valid_before"]}->{p["valid_after"]} valid, {p["common"]} matched')
        for m in p['members']:
            if m['symbol']=='LINK/USD': print('  LINK:', {k:round(v,4) for k,v in m['totals'].items()})
if __name__=='__main__':main()
