"""SL-RP-002-E02 v0.1: offline descriptive economic bottleneck audit; no authority."""
import argparse, collections, hashlib, json, math, statistics
from pathlib import Path, PurePosixPath
from ripeness import verified, unique, indexed, finite, require, digest, LIMITS, RANKABLE

GATES = {'spread':'spread above', 'liquidity':'top-of-book liquidity', 'burden':'cost burden'}
HORIZONS = ('5','15','30')

def pressures(m):
    x=m['metrics']; s,l,b=(x[k] for k in ('spread_bps','top_liquidity_usd','cost_burden'))
    require(all(finite(v) for v in (s,l,b)) and s>=0 and l>=0 and b>0,'invalid gate metric')
    # Zero liquidity is a failing, unbounded pressure; represent by null, not infinity.
    return {'spread':s/LIMITS['max_spread_bps'],'liquidity':LIMITS['min_top_liquidity_usd']/l if l else None,'burden':b/LIMITS['max_cost_burden']}

def binding(p):
    v={k: (float('inf') if x is None else x) for k,x in p.items()}
    return sorted(k for k,x in v.items() if x==max(v.values()))

def failures(m, evaluated):
    if not evaluated:return None
    return sorted(k for k,frag in GATES.items() if any(frag in r for r in m.get('reasons',[])))

def return_summary(rows):
    return {h:{'n':len(v:=[r['net_bps'][h] for r in rows if r['net_bps'][h] is not None]),'positive':sum(x>0 for x in v),'median_bps':round(statistics.median(v),2) if v else None,'mean_bps':round(statistics.mean(v),2) if v else None} for h in HORIZONS}

def evaluate(scans,outcomes):
    sd=verified(scans); od=verified(outcomes)
    _,sb=unique(sd,'observation_session_report.json'); session=json.loads(sb)
    require(session['source']=='LIVE_READ_ONLY_PAPER' and session['limits']['thresholds']==LIMITS,'session source/limits mismatch')
    require(session['scheduled_observations']==11,'expected 11 scheduled slots')
    slots={s['slot']:s for s in session['snapshots']}; require(len(slots)==len(session['snapshots'])==11,'unexpected slot set')
    forward={}; forward_hashes={}
    for k,b in od.items():
        if PurePosixPath(k).name!='outcome_report.json':continue
        r=json.loads(b); p=r['parent_record_id']; require(p not in forward,'duplicate outcome parent'); forward[p]=r; forward_hashes[p]=digest(b)
    rows=[]; slot_info=[]; scan_hashes=[]; used=set()
    for k in range(11):
        sn=slots[k]; require(sn['status']=='COMPLETED' and not sn.get('clock_discontinuity_s'),'unusable slot: report refusal rather than substitute')
        _,b=unique(sd,f'observation_{k+1:02d}_scan_report.json'); r=json.loads(b); sc=r['scan']; pop=r['population_record']; pid=pop['record_id']; lr=r['longitudinal_record']; scan_hashes.append(digest(b))
        require(r['source']=='LIVE_READ_ONLY_PAPER' and sc['limits']==LIMITS and sc['version']=='radar-0.1' and pop['reference_source']=='RAW_CLOSE','scan configuration/reference mismatch')
        require(pid==sn['population_record_id']==session['population_record_ids'][str(k)]==lr['population_record_id'],'population link mismatch')
        require(pop['information_cutoff_ns']==sn['information_cutoff_ns']==lr['common_information_cutoff_ns'],'cutoff mismatch')
        require(int(pop['information_cutoff_ns'])<=int(sn['admissible_until_ns']),'overdue cutoff')
        require(int(lr['decision_deadline_ns'])-int(pop['information_cutoff_ns'])==300*10**9,'deadline mismatch')
        require(sc['result'] in RANKABLE|{'INSUFFICIENT_COVERAGE'},'unexpected scan result')
        evaluated=sc['result'] in RANKABLE
        require(evaluated==sn['rankable'],'rankability mismatch')
        o=forward[pid]; used.add(pid); c=o['comparison_outcome_record']; require(o['source']=='LIVE_READ_ONLY_DATA_KEYLESS' and c['parent_record_id']==pid and c['evaluation_start_ns']==lr['decision_deadline_ns'] and c['reference_source']=='RAW_CLOSE','outcome linkage mismatch')
        require(int(c['observation_cursor_ns'])>=int(c['evaluation_start_ns'])+30*60*10**9,'unmatured outcomes')
        by=indexed(c['members']); pby=indexed(pop['members']); scby=indexed(sc['population']); n=0
        for sym,m in scby.items():
            if m['status'] not in ('RANKED','EXCLUDED'):continue
            x=m['metrics']; p=pressures(m); f=failures(m,evaluated); z=by[sym]; original=pby[sym]
            cost=x['cost_bps_roundtrip']; require(finite(cost) and cost>=0 and cost==z['roundtrip_cost_bps']==original['roundtrip_cost_bps'],'cost mismatch')
            require(original['reference_close']==m['reference_close'] and original['status']==m['status'],'population member mismatch')
            net={}; gross={}
            for h in HORIZONS:
                a=z['outcomes'][h]; g=a.get('gross_return'); v=a.get('net_of_estimated_cost')
                if a['status']!='OBSERVED':net[h]=gross[h]=None;continue
                require(finite(g) and finite(v) and finite(z['reference_close']) and z['reference_close']>0,'invalid observed outcome')
                require(a.get('reference_provenance','DEADLINE_BAR_CLOSE')=='DEADLINE_BAR_CLOSE','wrong reference provenance')
                require(abs(v-(g-cost/10000))<=1.1e-6,'cost arithmetic mismatch')
                net[h]=round(v*10000,2);gross[h]=round(g*10000,2)
            peak=max(p.values()) if all(v is not None for v in p.values()) else None
            rows.append({'slot':k+1,'symbol':sym,'evaluated':evaluated,'failures':f,'setup':bool(m.get('setups')) if evaluated else None,'pressures':p,'binding':binding(p),'peak_pressure':peak,'net_bps':net,'gross_bps':gross,'cost_bps':cost})
            n+=1
        require(n==sc['coverage']['valid'],'valid count mismatch')
        slot_info.append({'slot':k+1,'evaluated':evaluated,'valid':n})
    require(used==set(forward),'extraneous outcome parent')
    ev=[r for r in rows if r['evaluated']]; un=[r for r in rows if not r['evaluated']]
    groups={}
    for r in ev:groups.setdefault('+'.join(r['failures']) or 'none',[]).append(r)
    group_summary={k:{'records':len(v),'setup_present':sum(r['setup'] for r in v),'outcomes':return_summary(v)} for k,v in sorted(groups.items())}
    bands={k:[] for k in ('<=1','(1,1.25]','(1.25,2]','>2_or_unbounded')}
    for r in ev:
        p=r['peak_pressure']; band='>2_or_unbounded' if p is None or p>2 else '(1.25,2]' if p>1.25 else '(1,1.25]' if p>1 else '<=1';bands[band].append(r)
    transitions=[]
    for k in range(1,11):
        a={r['symbol']:r for r in ev if r['slot']==k}; b={r['symbol']:r for r in ev if r['slot']==k+1}
        for s in sorted(a.keys()&b.keys()):
            x,y=a[s],b[s]; p,q=x['peak_pressure'],y['peak_pressure']; transitions.append({'from_slot':k,'to_slot':k+1,'symbol':s,'binding_changed':x['binding']!=y['binding'],'failure_set_changed':x['failures']!=y['failures'],'peak_pressure_change':round(q-p,8) if p is not None and q is not None else None,'next_net_15_bps':y['net_bps']['15']})
    return {'experiment':'SL-RP-002-E02-v0.1','mode':'RETROSPECTIVE_DISCOVERY_ONLY','authority':'NONE','session_sha256':digest(sb),'scan_sha256':scan_hashes,'outcome_sha256':forward_hashes,'verified_files':{'scans':len(sd),'outcomes':len(od)},'slots':slot_info,'records':len(rows),'evaluated':len(ev),'unevaluated':len(un),'all_outcomes':return_summary(rows),'evaluated_outcomes':return_summary(ev),'unevaluated_outcomes':return_summary(un),'gate_failure_counts':{k:sum(k in r['failures'] for r in ev) for k in GATES},'failure_groups':group_summary,'pressure_bands':{k:{'records':len(v),'outcomes':return_summary(v)} for k,v in bands.items()},'binding_counts':dict(collections.Counter('+'.join(r['binding']) for r in ev)),'transition_summary':{'matched':len(transitions),'binding_changed':sum(t['binding_changed'] for t in transitions),'failure_set_changed':sum(t['failure_set_changed'] for t in transitions),'pressure_improved':sum(t['peak_pressure_change'] is not None and t['peak_pressure_change']<0 for t in transitions),'pressure_worsened':sum(t['peak_pressure_change'] is not None and t['peak_pressure_change']>0 for t in transitions)},'transitions':transitions,'rows':rows,'limitations':['Recorded rounded metrics; canonical failure reasons used only in rankable slots.','Pressure ratios are descriptive diagnostics, not alternate gates or scores.','Old I7 outcome format lacks explicit per-outcome provenance; comparison record start and RAW_CLOSE parent checked, not independent feed authentication.','Repeated instruments and horizons overlap; no independent samples, causal claim or executed P&L.']}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--scans',required=True);p.add_argument('--outcomes',required=True);p.add_argument('--out',required=True);a=p.parse_args(); r=evaluate(a.scans,a.outcomes)
    with Path(a.out).open('x',encoding='utf-8') as f:json.dump(r,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps({k:v for k,v in r.items() if k not in ('rows','transitions','scan_sha256','outcome_sha256')},indent=2))
if __name__=='__main__':main()
