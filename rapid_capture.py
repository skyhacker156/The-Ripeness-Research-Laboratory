"""SL-RP-002-E07: offline capture stress and fixed-exit delayed entry, no authority."""
import argparse, collections, hashlib, json, math, statistics
from pathlib import Path
import rapid_bottleneck as E02
import ripeness

HORIZONS=('5','15','30')
FRACTIONS=(1,.75,.5,.25)
DELAYS=((5,15),(5,30),(15,30))
NOTIONALS=(3000,150)
TARGETS=(1,3)

def need(ok,msg):
    if not ok: raise ValueError(msg)

def valid(x):
    return isinstance(x,(float,int)) and not isinstance(x,bool) and math.isfinite(x)

def capture(g,c,f):
    need(valid(g) and g>-10000 and valid(c) and c>=0 and valid(f) and 0<=f<=1,'bad capture input')
    return f*max(g,0)+min(g,0)-c

def delay(gd,gh,c):
    need(all(valid(g) and g>-10000 for g in (gd,gh)) and valid(c) and c>=0,'bad delay input')
    return 10000*((1+gh/10000)/(1+gd/10000)-1)-c

def median(x): return round(statistics.median(x),6) if x else None

def stats(values):
    return {'observed':len(values),'positive':sum(x>0 for x in values),'median_net_bps':median(values),'rounding_sensitive_abs_le_0_02_bps':sum(abs(x)<=.02 for x in values)}

def summarize(rows):
    cap={}; breakeven={}; targets={}; pairs={}; concentration={}
    for h in HORIZONS:
        present=[r for r in rows if r['gross_bps'][h] is not None]
        cap[h]={'missing':len(rows)-len(present),'recorded':stats([r['recorded_net_bps'][h] for r in present]),'stress':{str(f):stats([capture(r['gross_bps'][h],r['cost_bps'],f) for r in present]) for f in FRACTIONS}}
        ratios=[r['cost_bps']/r['gross_bps'][h] for r in present if r['gross_bps'][h]>0]
        breakeven[h]={'positive_gross':len(ratios),'full_capture_insufficient':sum(x>1 for x in ratios),'exact_break_even':sum(x==1 for x in ratios),'median_required_fraction_given_positive_gross':median(ratios)}
        targets[h]={str(q):{str(t):sum(capture(r['gross_bps'][h],r['cost_bps'],1)>=10000*t/q for r in present) for t in TARGETS} for q in NOTIONALS}
        concentration[h]=dict(sorted(collections.Counter(r['symbol'] for r in present if capture(r['gross_bps'][h],r['cost_bps'],1)>0).items()))
    for d,h in DELAYS:
        key=f'{d}->{h}'; complete=[r for r in rows if r['gross_bps'][str(d)] is not None and r['gross_bps'][str(h)] is not None]
        a=[capture(r['gross_bps'][str(h)],r['cost_bps'],1) for r in complete]; b=[delay(r['gross_bps'][str(d)],r['gross_bps'][str(h)],r['cost_bps']) for r in complete]
        n=sum(x>0 for x in a); kept=sum(x>0 and y>0 for x,y in zip(a,b))
        pairs[key]={'missing':len(rows)-len(complete),'baseline':stats(a),'delayed':stats(b),'retained_positive':kept,'lost_positive':n-kept,'newly_positive':sum(x<=0 and y>0 for x,y in zip(a,b)),'positive_retention_fraction':kept/n if n else None,'median_paired_change_bps':median([y-x for x,y in zip(a,b)]),'delayed_positive_by_symbol':dict(sorted(collections.Counter(r['symbol'] for r,y in zip(complete,b) if y>0).items()))}
    return {'records':len(rows),'capture':cap,'break_even':breakeven,'target_counts_full_capture':targets,'full_capture_positive_by_symbol':concentration,'fixed_exit_delays':pairs}

def evaluate(scans,outcomes):
    base=E02.evaluate(scans,outcomes); rows=[]
    for r in base['rows']:
        g=r['gross_bps']; n=r['net_bps']; c=r['cost_bps']
        need(valid(c) and c>=0,'invalid cost')
        for h in HORIZONS:
            need((g[h] is None)==(n[h] is None),'missing gross/net mismatch')
            if g[h] is not None:
                need(valid(n[h]) and abs(capture(g[h],c,1)-n[h])<=.021,'recorded net mismatch')
        rows.append({'slot':r['slot'],'symbol':r['symbol'],'evaluated':r['evaluated'],'setup':r['setup'],'cost_bps':c,'gross_bps':g,'recorded_net_bps':n,'break_even_capture_fraction':{h:c/g[h] if g[h] is not None and g[h]>0 else None for h in HORIZONS},'stress_net_bps':{h:{str(f):capture(g[h],c,f) if g[h] is not None else None for f in FRACTIONS} for h in HORIZONS},'delayed_net_bps':{f'{d}->{h}':delay(g[str(d)],g[str(h)],c) if g[str(d)] is not None and g[str(h)] is not None else None for d,h in DELAYS}})
    return {'experiment':'SL-RP-002-E07-v0.1','mode':'RETROSPECTIVE_DISCOVERY_ONLY','order_authority':'NONE','input_evidence':{k:base[k] for k in ('session_sha256','scan_sha256','outcome_sha256','verified_files')},'code_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in map(Path,(__file__,E02.__file__,ripeness.__file__))},'protocol_sha256':hashlib.sha256(Path(__file__).with_name('E07_PROTOCOL.md').read_bytes()).hexdigest(),'summaries':{name:summarize(rs) for name,rs in [('all_valid',rows),('evaluated',[r for r in rows if r['evaluated']]),('evaluated_with_setup',[r for r in rows if r['evaluated'] and r['setup']])]},'rows':rows,'limitations':['Reuses previously exposed I7 archives; no new market observations.','E02 checks common-deadline linkage and cost arithmetic; legacy outcomes lack explicit per-horizon provenance.','Asymmetric capture stress and same-cost delayed entry are hypothetical, not fill or slippage estimates.','Gross/net inputs rounded to 0.01 bp; near-zero classification may change.','Sparse endpoints cannot establish path extrema, continuous profitability or opportunity half-life.','Correlated records; no predictive validation or trading authority.']}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--scans',required=True);p.add_argument('--outcomes',required=True);p.add_argument('--out',required=True);a=p.parse_args(); r=evaluate(a.scans,a.outcomes)
    with Path(a.out).open('x',encoding='utf-8') as f:json.dump(r,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps({'experiment':r['experiment'],'mode':r['mode'],'verified_files':r['input_evidence']['verified_files'],'summaries':r['summaries']},indent=2))
if __name__=='__main__': main()
