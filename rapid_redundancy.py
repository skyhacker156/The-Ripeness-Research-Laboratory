"""SL-RP-002-E03: offline factor dependence and score sensitivity, no order authority."""
import argparse, itertools, json, math, statistics as S
from pathlib import Path
import ripeness as R
import rapid_rank as A

VERSION='SL-RP-002-E03-v0.1'
KEYS=tuple(sorted(A.WEIGHTS))

def corr(a,b):
    R.require(len(a)==len(b) and len(a)>=2 and all(R.finite(x) for x in a+b),'invalid correlation inputs')
    if len(set(a))<2 or len(set(b))<2:return None
    return S.correlation(a,b)

def ranks(a):
    return [sum(y<x for y in a)+(sum(y==x for y in a)-1)/2 for x in a]

def order(scores):return sorted(scores,key=lambda s:(-scores[s],s))

def slot_analysis(sc):
    rows,v,d,err=A.parse(sc); syms=sorted(rows)
    raw={k:[v[s][k] for s in syms] for k in KEYS}
    weighted={k:[rows[s]['components'][k] for s in syms] for k in KEYS}
    pairs={}
    for a,b in itertools.combinations(KEYS,2):
        pairs[a+'|'+b]={'pearson':corr(raw[a],raw[b]),'spearman':corr(ranks(raw[a]),ranks(raw[b])),'weighted_pearson':corr(weighted[a],weighted[b])}
    # Use recorded scores and components, not refitted weights; no recomputation of gates.
    scores={s:rows[s]['score'] for s in syms}; cohort=[s for s in syms if rows[s].get('setups') and not any('spread above' in r or 'top-of-book liquidity' in r for r in rows[s]['reasons'])]
    ablation={}
    for label,pop in [('all_valid',syms),('research_setup_spread_liquidity',cohort)]:
        base=order({s:scores[s] for s in pop}); k=min(5,len(base)); info={'n':len(base),'baseline_top':base[:k],'drop':{}}
        for f in KEYS:
            alt=order({s:scores[s]-rows[s]['components'][f] for s in pop})
            info['drop'][f]={'top':alt[:k],'top1_changed':alt[0]!=base[0] if base else None,'top_k_overlap':len(set(alt[:k])&set(base[:k])) if k else None}
        ablation[label]=info
    m=[rows[s]['metrics'] for s in syms]
    def resid(fn):return max(abs(fn(x)) for x in m)
    # Rounded fields: tolerances check consistency, not proof of raw-input identity.
    identities={'rv30_minus_sqrt2_rv15_max_abs_bps':resid(lambda x:x['rv30_bps']-math.sqrt(2)*x['rv15_bps']), 'momentum_minus_r5_max_abs':resid(lambda x:x['momentum']-x['r5']), 'cost_minus_spread_minus_50_max_abs_bps':resid(lambda x:x['cost_bps_roundtrip']-x['spread_bps']-50), 'rs_universe_minus_centered_r15_max_abs':resid(lambda x:x['rs_universe']-(x['r15']-S.median(y['r15'] for y in m))), 'burden_minus_cost_over_rv30_max_abs':resid(lambda x:x['cost_burden']-x['cost_bps_roundtrip']/x['rv30_bps'])}
    rel={'undefined':sum(not R.finite(x['relvol']) for x in m),'zero':sum(R.finite(x['relvol']) and x['relvol']==0 for x in m),'positive':sum(R.finite(x['relvol']) and x['relvol']>0 for x in m),'log_factor_zero':sum(x['log_relvol']==0 for x in m),'weighted_components_when_log_zero':sorted({rows[s]['components']['log_relvol'] for s in syms if rows[s]['metrics']['log_relvol']==0})}
    R.require(sum(rel[k] for k in ('undefined','zero','positive'))==len(m),'invalid relative volume')
    return {'n':len(syms),'symbols':syms,'reconstruction_max_component_error':err,'pairs':pairs,'identity_residuals':identities,'relative_volume':rel,'ablation':ablation}

def run(path):
    d=R.verified(path);_,sb=R.unique(d,'observation_session_report.json'); sess=R.load(sb)
    R.require(sess['source']=='LIVE_READ_ONLY_PAPER' and sess['limits']['thresholds']==R.LIMITS,'session configuration mismatch')
    slots={x['slot']:x for x in sess['snapshots']};R.require(len(slots)==len(sess['snapshots']),'duplicate slots')
    committed=sess.get('artifact_committed_slots'); results=[]; skipped=[]
    for k in range(sess['limits']['scheduled_slots']):
        sn=slots.get(k,{})
        if sn.get('status')!='COMPLETED' or not sn.get('rankable') or sn.get('clock_discontinuity_s') or (committed is not None and k not in committed):skipped.append(k+1);continue
        _,b=R.unique(d,f'observation_{k+1:02d}_scan_report.json');r=R.load(b);p=r['population_record'];sc=r['scan'];cut=int(p['information_cutoff_ns'])
        R.require(r['source']=='LIVE_READ_ONLY_PAPER' and p['record_id']==sn['population_record_id']==sess['population_record_ids'][str(k)],'population link mismatch')
        R.require(cut==int(sn['information_cutoff_ns'])==int(sc['information_cutoff_ns']) and cut<=int(sn['admissible_until_ns']),'cutoff mismatch')
        results.append(dict(slot_analysis(sc),slot=k+1,scan_sha256=R.digest(b)))
    aggregate={}
    for a,b in itertools.combinations(KEYS,2):
        key=a+'|'+b; vals=[s['pairs'][key]['pearson'] for s in results];good=[v for v in vals if v is not None]
        aggregate[key]={'pearson_by_slot':vals,'median_pearson':S.median(good) if good else None,'defined_slots':len(good),'abs_ge_0_8':sum(abs(v)>=.8 for v in good)}
    return {'experiment':VERSION,'classification':'RETROSPECTIVE_DESCRIPTIVE_ONLY','order_authority':'NONE','session_sha256':R.digest(sb),'verified_files':len(d),'skipped_slots':skipped,'slots':results,'pair_summary':aggregate,'limitations':['Within-slot cross-sectional associations, not independent samples or predictive independence.','Rounded values; structural identities justified by radar definitions, residuals check consistency.','Research cohort excludes failed spread/liquidity and missing setups but includes cost-only failures; no execution eligibility.','Ablations are arithmetic diagnostics on unchanged populations and gates; no optimization, outcome comparison or recommendation to change weights.','Correlation does not identify causal or conditional independence; constant factors have undefined correlations.']}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--scans',required=True);p.add_argument('--out',required=True);a=p.parse_args();r=run(a.scans)
    with Path(a.out).open('x',encoding='utf-8') as f:json.dump(r,f,indent=2,allow_nan=False);f.write('\n')
    print(f'{VERSION}: {len(r["slots"])} rankable slots, {sum(s["n"] for s in r["slots"])} valid instrument-slot records; no authority')
    print(json.dumps(r['pair_summary'],indent=2))
if __name__=='__main__':main()
