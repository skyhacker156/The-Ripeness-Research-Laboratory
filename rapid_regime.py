"""E12: fixed-archive, offline directional selectivity diagnostic. No network or orders."""
import argparse, hashlib, json, math, statistics as st, zipfile
from pathlib import Path, PurePosixPath
VERSION='SL-RP-002-E12-v0.1'
E11='4d60bb9e127ea63433c19cf9adb5577680edbcc972f79af5e72cb0e98ebaaded'
E06='9dfed6b57e105d38270fc35f142deaa64450e3da3f511df00855929269d05710'
SLOTS=(5,6,7,9); H=('5','15','30'); NS=10**9

def require(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def seal(x):return dict(x,record_sha256=sha(canonical(x)))
def checked(b):
    x=json.loads(b);require(x['record_sha256']==sha(canonical({k:v for k,v in x.items() if k!='record_sha256'})),'seal mismatch');return x
def archive(path,expected):
    b=Path(path).read_bytes();require(sha(b)==expected,'wrong archive bytes: '+str(path))
    with zipfile.ZipFile(path) as z:
        pairs=[(n.replace('\\','/'),z.read(n)) for n in z.namelist() if not n.endswith(('/','\\'))]
    d=dict(pairs);require(len(d)==len(pairs),'duplicate path');return d
def manifests(d):
    out={}
    for k,b in d.items():
        if PurePosixPath(k).name!='SHA256SUMS.txt':continue
        for line in b.decode('utf-8-sig').splitlines():
            h,n=line.split(maxsplit=1);p=str(PurePosixPath(k).parent/n.strip().replace('\\','/'))
            require(p in d and p not in out and sha(d[p])==h.lower(),'manifest mismatch: '+p);out[p]=d[p]
    require(bool(out),'no manifests');return out
def unique(d,name):
    a=[v for k,v in d.items() if PurePosixPath(k).name==name];require(len(a)==1,'not unique: '+name);return a[0]
def index(rows):
    d={x['symbol']:x for x in rows};require(len(d)==len(rows),'duplicate symbol');return d
def finite(x):return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def med(v):return st.median(v) if v else None
def sign(x):return 'UP' if x>0 else 'DOWN' if x<0 else 'FLAT'
def round6(x):return round(x,6) if x is not None else None

def compare(rows):
    """Same-slot gross benchmarks; no self comparison or zero imputation."""
    valid=[x for x in rows if x['gross_bps'] is not None]
    btc=next((x['gross_bps'] for x in valid if x['symbol']=='BTC/USD'),None)
    for x in rows:
        g=x['gross_bps'];peers=[y['gross_bps'] for y in valid if y['symbol']!=x['symbol']]
        u=med(peers)
        x['btc_gross_bps']=btc
        x['peer_median_gross_bps']=u
        x['excess_btc_bps']=round6(g-btc) if g is not None and btc is not None and x['symbol']!='BTC/USD' else None
        x['excess_peer_bps']=round6(g-u) if g is not None and u is not None else None
        # Net = benchmark + gross excess - cost, to source rounding tolerance.
        if g is not None and u is not None:
            require(abs(x['net_bps']-(u+x['excess_peer_bps']-x['cost_bps']))<=.011001,'decomposition mismatch')
    return {'btc_gross_bps':btc,'universe_median_gross_bps':med([x['gross_bps'] for x in valid]),'observed':len(valid),'expected':len(rows)}

def group(rows):
    o=[x for x in rows if x['gross_bps'] is not None];out={'expected':len(rows),'observed':len(o),'missing':len(rows)-len(o)}
    for key in ('gross_bps','net_bps','excess_btc_bps','excess_peer_bps','cost_bps'):
        v=[x[key] for x in o if x.get(key) is not None];out[key]={'n':len(v),'median':round6(med(v)),'positive':sum(x>0 for x in v)}
    out['relative_peer_wins_but_nonpositive_net']=sum(x['excess_peer_bps'] is not None and x['excess_peer_bps']>0 and x['net_bps']<=0 for x in o)
    out['relative_btc_wins_but_nonpositive_net']=sum(x['excess_btc_bps'] is not None and x['excess_btc_bps']>0 and x['net_bps']<=0 for x in o)
    out['gross_positive_but_nonpositive_net']=sum(x['gross_bps']>0 and x['net_bps']<=0 for x in o)
    return out

def analyse(e11,e06):
    a=archive(e11,E11);b=archive(e06,E06);ma=manifests(a);mb=manifests(b)
    p=checked(a['plan.json']);r=checked(a['result.json']);c=checked(a['collection.json']);start=checked(a['collection_started.json'])
    require(p['source_archive_sha256']==E06 and p['source_trial']=='E06-002-20261129T214339Z','source linkage')
    require(all(x['plan_sha256']==p['record_sha256'] for x in (r,c,start)) and r['status']=='COMPLETE_RETRIEVAL','collection linkage')
    require(tuple(x['slot'] for x in p['slots'])==SLOTS and tuple(x['slot'] for x in c['slots'])==SLOTS,'slot mismatch')
    rr={(x['slot'],x['symbol']):x for x in r['rows']};require(len(rr)==len(r['rows'])==102,'result population mismatch')
    allrows=[];slots=[]
    for s,cl,receipt in zip(p['slots'],c['slots'],r['retrievals']):
        k=s['slot'];sc=a[f'slot_{k:02}_scan.json'];require(sc==unique(mb,f'observation_{k:02}_scan_report.json') and sha(sc)==s['scan_sha256'],'scan mismatch')
        require(cl['status']=='OK' and sha(a[f'collect_{k:02}.txt'])==cl['log_sha256'],'collection log mismatch')
        ob=unique({n:v for n,v in ma.items() if n.startswith(f'out_{k:02}/')},'outcome_report.json');require(receipt=={'slot':k,'outcome_sha256':sha(ob)},'outcome receipt mismatch')
        scan=json.loads(sc);rep=json.loads(ob);o=rep['comparison_outcome_record'];pop=scan['population_record'];lon=scan['longitudinal_record']
        require(rep['source']=='LIVE_READ_ONLY_DATA_KEYLESS' and rep['parent_record_id']==o['parent_record_id']==pop['record_id']==s['population_id'],'population linkage')
        require(o['information_cutoff_ns']==pop['information_cutoff_ns']==s['cutoff_ns'] and o['evaluation_start_ns']==lon['decision_deadline_ns']==s['deadline_ns'] and int(s['deadline_ns'])-int(s['cutoff_ns'])==300*NS and int(o['observation_cursor_ns'])>=int(s['deadline_ns'])+1800*NS,'chronology mismatch')
        m=index([x for x in scan['scan']['population'] if x['status'] in ('RANKED','EXCLUDED')]);expected=index(s['members']);by=index(o['members']);require(set(m)==set(expected),'cohort mismatch')
        trailing={sym:x['metrics']['r15']*10000 for sym,x in m.items()};require(all(finite(v) for v in trailing.values()),'bad trailing return')
        slot={'slot':k,'trailing_btc_15m_bps':round6(trailing['BTC/USD']),'trailing_universe_median_15m_bps':round6(med(list(trailing.values()))),'horizons':{}}
        for h in H:
            rows=[]
            for sym,x in m.items():
                em=expected[sym];q=by[sym];prev=rr[k,sym];cost=x['metrics']['cost_bps_roundtrip'];g=None;n=None;z=q['outcomes'][h];status=z['status'];grp='QUALIFIED' if x['status']=='RANKED' else 'EXCLUDED'
                require(finite(cost) and cost>=0 and cost==em['cost_bps']==q['roundtrip_cost_bps']==prev['cost_bps'] and q['status']==x['status'] and grp==em['group']==prev['group'],'member mismatch')
                require(prev['deadline'][h]['status']==status,'status mismatch')
                if status=='OBSERVED':
                    require(z['reference_provenance']==q['reference_provenance']=='DEADLINE_BAR_CLOSE' and finite(q['reference_close']) and q['reference_close']>0,'bad provenance')
                    require(finite(z['gross_return']) and finite(z['net_of_estimated_cost']),'nonfinite return')
                    g=round(z['gross_return']*10000,2);n=round(z['net_of_estimated_cost']*10000,2)
                    require(abs(n-(g-cost))<=.011 and g==prev['deadline'][h]['gross_bps'] and n==prev['deadline'][h]['net_bps'],'return arithmetic or E11 mismatch')
                else:require(prev['deadline'][h]['net_bps'] is None,'missing outcome represented as value')
                rows.append({'slot':k,'horizon':h,'symbol':sym,'group':grp,'status':status,'gross_bps':g,'net_bps':n,'cost_bps':cost})
            bench=compare(rows);qg=group([x for x in rows if x['group']=='QUALIFIED']);eg=group([x for x in rows if x['group']=='EXCLUDED']);slot['horizons'][h]={'benchmarks':bench,'QUALIFIED':qg,'EXCLUDED':eg,'qualified_minus_excluded_gross_median':round6(qg['gross_bps']['median']-eg['gross_bps']['median']) if qg['observed'] and eg['observed'] else None,'qualified_minus_excluded_net_median':round6(qg['net_bps']['median']-eg['net_bps']['median']) if qg['observed'] and eg['observed'] else None};allrows+=rows
        slots.append(slot)
    require(sum(x['group']=='QUALIFIED' for x in allrows)==42 and len(allrows)==306,'unexpected cohort size')
    summary={}
    for h in H:
        z=[x for x in allrows if x['horizon']==h];sh=[x['horizons'][h] for x in slots];summary[h]={g:group([x for x in z if x['group']==g]) for g in ('QUALIFIED','EXCLUDED')}
        for field in ('gross','net'):
            v=[x[f'qualified_minus_excluded_{field}_median'] for x in sh if x[f'qualified_minus_excluded_{field}_median'] is not None];summary[h][f'equal_slot_mean_{field}_median_gap']=round6(st.mean(v)) if v else None;summary[h][f'{field}_median_gap_positive_slots']=sum(x>0 for x in v)
    return seal({'version':VERSION,'mode':'RETROSPECTIVE_DIAGNOSTIC','source_hashes':{'E11':E11,'E06':E06},'verified_manifest_entries':{'E11':len(ma),'E06':len(mb)},'primary':'15-minute deadline gross and net vs same-slot BTC, leave-one-out median and cash','status':'COMPLETE' if all(x['gross_bps'] is not None for x in allrows) else 'PARTIAL','order_authority':'NONE','slots':slots,'summary':summary,'rows':allrows,'limitations':'One overlapping episode, conditional on qualifying snapshots and valid members; realized benchmarks are not forecasts; no beta estimation, causal attribution, fills, prospective advantage or threshold changes.'})

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--e11',required=True);p.add_argument('--e06',required=True);p.add_argument('--out',required=True);a=p.parse_args();r=analyse(a.e11,a.e06)
    with Path(a.out).open('x',encoding='utf-8',newline='\n') as f:json.dump(r,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps({k:r[k] for k in ('status','verified_manifest_entries','summary','record_sha256')},indent=2))
if __name__=='__main__':main()
