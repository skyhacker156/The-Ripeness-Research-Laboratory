"""E13: retrospective economic feasibility; no network, credentials or orders."""
import argparse, hashlib, json, math, statistics as st
from pathlib import Path
VERSION='SL-RP-002-E13-v0.1'
DEP='5687445a59cf44abfdcd57fce28e8fe11cd695ad60a0549daa04d71ff843405d'
H=('5','15','30'); NOTIONALS=(150,300,3000); TARGETS=(1,3); FEES=(25,10,0); EPS=.02

def require(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def finite(x):return isinstance(x,(float,int)) and not isinstance(x,bool) and math.isfinite(x)
def threshold(cost,q,t):
    require(all(finite(v) for v in (cost,q,t)) and cost>=0 and q>0 and t>=0,'invalid boundary inputs')
    return cost+10000*t/q
def classify(g,needed):
    if g is None:return 'MISSING'
    if g>needed+EPS:return 'ABOVE'
    if g<needed-EPS:return 'BELOW'
    return 'ROUNDING_ZONE'
def med(v):return round(st.median(v),6) if v else None

def evaluate(rows):
    out=[];seen=set()
    for x in rows:
        k=(x['slot'],x['symbol'],x['horizon']);require(k not in seen,'duplicate member horizon');seen.add(k)
        g=x['gross_bps'];c=x['cost_bps'];require(finite(c) and c>=50,'inherited cost below two 25bp fees');require(x['horizon'] in H and x['group'] in ('QUALIFIED','EXCLUDED'),'bad group/horizon')
        require((g is None and x['net_bps'] is None and x['status']!='OBSERVED') or (finite(g) and finite(x['net_bps']) and x['status']=='OBSERVED' and abs(g-c-x['net_bps'])<=.011),'invalid return')
        spread=c-50; scenarios={}
        for fee in FEES:
            cost=spread+2*fee;net=None if g is None else g-cost
            scenarios[str(fee)]={'cost_bps':cost,'net_bps':net,'break_even':classify(g,cost),'targets':{str(q):{str(t):{'required_gross_bps':threshold(cost,q,t),'classification':classify(g,threshold(cost,q,t))} for t in TARGETS} for q in NOTIONALS},'minimum_notional_usd':{str(t):10000*t/net if net is not None and net>EPS else None for t in TARGETS}}
        out.append({**x,'inferred_spread_bps':spread,'max_fee_per_side_break_even_bps':None if g is None or g<spread else (g-spread)/2,'scenarios':scenarios,'zero_friction_targets':{str(q):{str(t):classify(g,threshold(0,q,t)) for t in TARGETS} for q in NOTIONALS}})
    return out

def counts(v):return {s:v.count(s) for s in ('ABOVE','BELOW','ROUNDING_ZONE','MISSING')}
def summarize(rows):
    observed=[x for x in rows if x['gross_bps'] is not None];d={'expected':len(rows),'observed':len(observed),'gross_positive':sum(x['gross_bps']>0 for x in observed),'gross_median_bps':med([x['gross_bps'] for x in observed]),'gross_max_bps':max((x['gross_bps'] for x in observed),default=None),'scenarios':{}}
    for f in map(str,FEES):
        a=[x['scenarios'][f] for x in rows];d['scenarios'][f]={'median_cost_bps':med([x['cost_bps'] for x in a]),'break_even':counts([x['break_even'] for x in a]),'median_net_bps':med([x['net_bps'] for x in a if x['net_bps'] is not None]),'max_net_bps':max((x['net_bps'] for x in a if x['net_bps'] is not None),default=None),'targets':{str(q):{str(t):{'median_required_gross_bps':med([x['targets'][str(q)][str(t)]['required_gross_bps'] for x in a]),'counts':counts([x['targets'][str(q)][str(t)]['classification'] for x in a])} for t in TARGETS} for q in NOTIONALS}}
    d['zero_friction_targets']={str(q):{str(t):counts([x['zero_friction_targets'][str(q)][str(t)] for x in rows]) for t in TARGETS} for q in NOTIONALS};return d

def analyse(e11,e06):
    import rapid_regime as R
    require(sha(Path(R.__file__).read_bytes())==DEP,'E12 dependency hash mismatch')
    source=R.analyse(e11,e06);rows=evaluate(source['rows']);require(len(rows)==306 and sum(x['group']=='QUALIFIED' for x in rows)==42,'cohort mismatch')
    result={'version':VERSION,'mode':'RETROSPECTIVE_DIAGNOSTIC','order_authority':'NONE','source_hashes':source['source_hashes'],'source_E12_record_sha256':source['record_sha256'],'dependency_sha256':DEP,'verified_manifest_entries':source['verified_manifest_entries'],'fee_bps_per_side':FEES,'notionals_usd':NOTIONALS,'targets_usd':TARGETS,'rounding_zone_bps':EPS,'summary':{h:{g:summarize([x for x in rows if x['horizon']==h and (g=='ALL' or x['group']==g)]) for g in ('QUALIFIED','EXCLUDED','ALL')} for h in H},'rows':rows,'limitations':'Same overlapping episode; scenarios are static cost arithmetic, not executable fees, fills, liquidity, slippage or capital recommendations. No threshold changes. Missing stays missing; no new evidence or prospective advantage.'}
    return dict(result,record_sha256=sha(canonical(result)))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--e11',required=True);p.add_argument('--e06',required=True);p.add_argument('--out',required=True);a=p.parse_args();r=analyse(a.e11,a.e06)
    with Path(a.out).open('x',encoding='utf-8',newline='\n') as f:json.dump(r,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps({'version':r['version'],'record_sha256':r['record_sha256'],'primary_15m':r['summary']['15']},indent=2))
if __name__=='__main__':main()
