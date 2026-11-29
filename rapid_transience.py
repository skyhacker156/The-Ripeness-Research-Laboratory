"""SL-RP-002-E10 v0.1. Offline descriptive analysis only; never acquires data or orders."""
import argparse, collections, hashlib, json, math, posixpath, statistics, zipfile
from pathlib import Path

VERSION = 'SL-RP-002-E10-v0.1'
RANKABLE = {'OPPORTUNITIES', 'NO_QUALIFYING_OPPORTUNITY'}
HORIZONS = ('5', '15', '30')
KEYS = ('r5','r15','acceleration','rs_btc','cost_burden','top_liquidity_usd','spread_bps')

def require(ok, why):
    if not ok: raise ValueError(why)

def sha(b): return hashlib.sha256(b).hexdigest()
def canonical(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
def check_seal(x, key='record_sha256'):
    require(x.get(key)==sha(canonical({k:v for k,v in x.items() if k!=key})), 'seal mismatch: '+key)

def load_archive(path):
    with zipfile.ZipFile(path) as z:
        pairs=[(n.replace('\\','/'),z.read(n)) for n in z.namelist() if not n.endswith(('/','\\'))]
    d=dict(pairs); require(len(d)==len(pairs),'duplicate archive paths')
    checked={}
    for k,b in d.items():
        if posixpath.basename(k)!='SHA256SUMS.txt': continue
        for line in b.decode('utf-8-sig').splitlines():
            h,rel=line.split(maxsplit=1); p=posixpath.join(posixpath.dirname(k),rel.strip().replace('\\','/'))
            require(p in d and sha(d[p])==h.lower() and p not in checked,'manifest mismatch: '+p)
            checked[p]=d[p]
    require(bool(checked),'no manifest evidence')
    return d,checked

def unique(d,name):
    vals=[b for k,b in d.items() if posixpath.basename(k)==name]
    require(len(vals)==1,'expected one '+name); return vals[0]

def indexed(rows):
    d={x['symbol']:x for x in rows};require(len(d)==len(rows),'duplicate symbols');return d

def finite(v): return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)

def transition(a,b,next_rankable):
    """Conditioned on a ranked origin. Never infer setup or economics from unobserved target."""
    require(a['status']=='RANKED','origin not ranked')
    if not next_rankable: return 'UNOBSERVED_SNAPSHOT', []
    if not b or b.get('status') not in ('RANKED','EXCLUDED') or not b.get('metrics'):
        return 'UNOBSERVED_INSTRUMENT', []
    if b['status']=='RANKED': return 'PERSISTED', []
    why=b.get('reasons',[]); flags=[]
    if 'no setup' in why: flags.append('SETUP')
    for k,frag in [('SPREAD','spread above'),('LIQUIDITY','top-of-book liquidity'),('COST_BURDEN','cost burden')]:
        if any(frag in w for w in why): flags.append(k)
    return 'EVALUATED_LOSS',flags or ['OTHER_OR_UNKNOWN']

def momentum_failures(m,sym):
    # Only descriptive signs from published rounded metrics. A zero can hide a tiny positive raw value.
    keys=['r15','r5','acceleration']+([] if sym=='BTC/USD' else ['rs_btc'])
    return [k for k in keys if finite(m.get(k)) and m[k]<0], [k for k in keys if m.get(k)==0]

def episodes(states):
    out=[]
    for sym,seq in states.items():
        i=0
        while i<len(seq):
            if seq[i]!='RANKED': i+=1;continue
            first=i
            while i+1<len(seq) and seq[i+1]=='RANKED':i+=1
            out.append({'symbol':sym,'first_observation':first+1,'last_observation':i+1,'observed_count':i-first+1,
                        'left_censored':first==0 or seq[first-1]!='EVALUATED_NOT_RANKED',
                        'right_censored':i==len(seq)-1 or seq[i+1]!='EVALUATED_NOT_RANKED'})
            i+=1
    return out

def analyse(path):
    d,v=load_archive(path)
    reg=json.loads(unique(d,'registration.json')); env=json.loads(unique(d,'plan.json'));p=env['plan']
    check_seal(reg);check_seal(env);check_seal(p,'plan_sha256')
    require(reg['version']==env['version']=='SL-RP-002-E06-v0.1' and env['registration_sha256']==reg['record_sha256'] and env['trial_id']==reg['trial_id'] and env['ear_commit']==reg['ear_commit'],'registration linkage mismatch')
    sb=unique(v,'observation_session_report.json');ss=json.loads(sb)
    require(sha(sb)==p['session_sha256'] and ss['source']=='LIVE_READ_ONLY_PAPER','session linkage/source mismatch')
    require(ss['limits']['scheduled_slots']==11 and ss['limits']['interval_s']==60 and not ss['clock_discontinuities'] and not ss.get('interrupted') and not ss.get('stopped'),'unexpected session grid or interruption')
    require(len(ss['snapshots'])==11 and set(ss['artifact_committed_slots'])==set(range(11)),'missing committed slots')
    reports=[]; maps=[];rank=[];cuts=[]; hashes=[]
    for k,sn in enumerate(ss['snapshots']):
        b=unique(v,f'observation_{k+1:02}_scan_report.json');r=json.loads(b);pop=r['population_record'];sc=r['scan']
        require(sn['slot']==k and sn['status']=='COMPLETED' and not sn.get('clock_discontinuity_s'),'slot not completed')
        require(r['source']=='LIVE_READ_ONLY_PAPER' and sc['limits']==ss['limits']['thresholds'] and pop['record_id']==sn['population_record_id']==ss['population_record_ids'][str(k)],'scan linkage/config mismatch')
        require(pop['information_cutoff_ns']==sn['information_cutoff_ns'],'cutoff mismatch')
        cuts.append(int(pop['information_cutoff_ns'])); hashes.append(sha(b)); reports.append(r);maps.append(indexed(sc['population']));rank.append(sc['result'] in RANKABLE)
        require(rank[-1]==sn['rankable'],'rankability mismatch')
    require(hashes[-3:]==p['scan_sha256'] and p['final_population_id']==reports[-1]['population_record']['record_id'] and int(p['information_cutoff_ns'])==cuts[-1] and int(p['decision_deadline_ns'])==cuts[-1]+300_000_000_000,'plan evidence mismatch')
    require(all(45<= (b-a)/1e9<=75 for a,b in zip(cuts,cuts[1:])),'cutoff spacing outside 45–75 seconds')
    syms=sorted({s for m in maps for s,x in m.items() if x['status']=='RANKED'})
    states={s:[] for s in syms}; rows=[]
    for i,m in enumerate(maps):
        for s in syms:
            x=m.get(s,{})
            state='UNOBSERVED_SNAPSHOT' if not rank[i] else 'RANKED' if x.get('status')=='RANKED' else 'EVALUATED_NOT_RANKED' if x.get('status')=='EXCLUDED' and x.get('metrics') else 'UNOBSERVED_INSTRUMENT'
            states[s].append(state)
            if state!='RANKED' or i==10:continue
            y=maps[i+1].get(s,{}); cls,flags=transition(x,y,rank[i+1]);before=x['metrics'];after=y.get('metrics') or {}
            neg,zero=momentum_failures(after,s) if cls=='EVALUATED_LOSS' and 'MOMENTUM' in x.get('setups',[]) else ([],[])
            rows.append({'from_observation':i+1,'to_observation':i+2,'symbol':s,'classification':cls,'loss_flags':flags,'next_reasons':y.get('reasons',[]),'elapsed_s':round((cuts[i+1]-cuts[i])/1e9,3),'prior_setups':x.get('setups',[]),'next_setups':y.get('setups') if rank[i+1] and after else None,'before':{k:before.get(k) for k in KEYS},'after':{k:after.get(k) for k in KEYS} if rank[i+1] and after else None,'negative_momentum_inputs':neg,'rounded_zero_momentum_inputs':zero})
    eps=episodes(states)
    # Supplemental forward data are linked ONLY to the final observation, not to earlier qualification times.
    out=json.loads(unique(v,'outcome_report.json'));o=out['comparison_outcome_record'];require(out['source']=='LIVE_READ_ONLY_DATA_KEYLESS' and out['parent_record_id']==o['parent_record_id']==p['final_population_id'] and o['evaluation_start_ns']==p['decision_deadline_ns'] and int(o['observation_cursor_ns'])>=int(p['decision_deadline_ns'])+1800_000_000_000,'outcome scope mismatch')
    om=indexed(o['members']);stats={};ever={s:{} for s in syms}
    for h in HORIZONS:
        values=[]
        for s,m in om.items():
            a=m['outcomes'][h]; val=None
            if a['status']=='OBSERVED':
                require(m['reference_provenance']==a['reference_provenance']=='DEADLINE_BAR_CLOSE' and finite(m['reference_close']) and m['reference_close']>0,'invalid reference')
                g,n,c=a['gross_return'],a['net_of_estimated_cost'],m['roundtrip_cost_bps'];require(all(finite(x) for x in (g,n,c)) and c>=0 and abs(n-(g-c/10000))<=1.1e-6,'cost arithmetic mismatch')
                require(maps[-1][s]['metrics']['cost_bps_roundtrip']==c,'cost mismatch with final scan')
                val=round(n*10000,2);values.append(val)
            if s in ever: ever[s][h]={'status':a['status'],'net_bps':val}
        stats[h]={'observed':len(values),'positive':sum(x>0 for x in values),'median_net_bps':statistics.median(values) if values else None}
    return {'version':VERSION,'mode':'RETROSPECTIVE_DESCRIPTIVE_ONLY','trial_id':reg['trial_id'],'archive_sha256':sha(Path(path).read_bytes()),'verified_manifest_files':len(v),'registration_seal':reg['record_sha256'],'plan_seal':env['record_sha256'],'sealed_choices':p['choices'],'sealed_abstain_reason':p['abstain_reason'],'rankable_observations':sum(rank),'valid_counts':[r['scan']['coverage']['valid'] for r in reports],'qualifying_counts':[sum(x['status']=='RANKED' for x in m.values()) if rank[i] else None for i,m in enumerate(maps)],'ever_ranked_symbols':syms,'states':states,'transitions':rows,'transition_counts':dict(collections.Counter(r['classification'] for r in rows)),'evaluated_loss_flags':dict(collections.Counter(f for r in rows for f in r['loss_flags'])),'episodes':eps,'final_outcomes_only':{'by_horizon':stats,'ever_ranked_symbols':ever,'limitation':'Final decision-deadline returns only; no return from earlier qualification times inferred.'},'order_authority':'NONE'}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--evidence',required=True);ap.add_argument('--out',required=True);a=ap.parse_args();r=analyse(a.evidence)
    with Path(a.out).open('x',encoding='utf-8',newline='\n') as f:json.dump(r,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps({k:r[k] for k in ('trial_id','verified_manifest_files','qualifying_counts','transition_counts','evaluated_loss_flags','final_outcomes_only')},indent=2))
if __name__=='__main__':main()
