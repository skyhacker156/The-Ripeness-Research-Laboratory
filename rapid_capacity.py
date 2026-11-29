"""E17 offline retrospective quote capacity audit; no network or orders."""
import argparse, hashlib, json, math, statistics, tempfile, zipfile
from pathlib import Path
from collections import Counter
import rapid_cross_venue as E
V='SL-RP-002-E17-v0.1'
SIZES=(25,50,100,150)
TARGETS=(1,3)
FEE=.0025
NAMES={'registration.json','started.json','collection.json','result.json'}|{f'slot_{i:02d}.json' for i in range(16)}|{f'decision_{i:02d}.json' for i in range(5,11)}
def require(ok,msg):
    if not ok: raise ValueError(msg)
def load(path):
    with zipfile.ZipFile(path) as z:
        names=z.namelist(); require(len(names)==len(set(names)) and set(names)==NAMES,'unexpected archive inventory')
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            for n in names:
                if n!='result.json': (p/n).write_bytes(z.read(n))
            # Re-run original score, including source, raw quotes, chronology, seals, manifests and plans.
            computed=E.score(p); original=E.verify(json.loads(z.read('result.json')))
            require(computed==original,'E16 score mismatch')
            require(computed['status']=='DESCRIPTIVE_COMPLETE','incomplete E16 session')
            return [E.read(p/f'slot_{i:02d}.json') for i in range(16)],original

def boundary(size,target):
    return ((1+FEE+target/size)/(1-FEE)-1)*10000

def evaluate(a,b,s,size):
    row=dict(slot=a['index'],exit_slot=b['index'],symbol=s,notional=size,status=None,net_usd=None,entry_ask=None,exit_bid=None,entry_depth_usd=None,exit_capacity_usd=None,roundtrip_capacity_usd=None,ungated_net_usd=None)
    if not E.interval(a,b): row['status']='INVALID_INTERVAL';return row
    q=a['quotes'][s]['alpaca'];x=b['quotes'][s]['alpaca']
    if q['status']!='VALID':row['status']='ENTRY_QUOTE_INVALID';return row
    ask=q['ask']; row.update(entry_ask=ask,entry_depth_usd=ask*q['ask_size'],spread_bps=q['spread_bps'])
    if x['status']=='VALID':
        cap=ask*x['bid_size']; ratio=x['bid']/ask
        row.update(exit_bid=x['bid'],exit_capacity_usd=cap,roundtrip_capacity_usd=min(row['entry_depth_usd'],cap),ungated_net_usd=size*(ratio*(1-FEE)-(1+FEE)))
    if q['spread_bps']>50:row['status']='ENTRY_SPREAD';return row
    if row['entry_depth_usd']<size:row['status']='ENTRY_DEPTH';return row
    if x['status']!='VALID':row['status']='EXIT_QUOTE_INVALID';return row
    if row['exit_capacity_usd']<size:row['status']='EXIT_DEPTH';return row
    row['status']='OBSERVED_PROXY';row['net_usd']=row['ungated_net_usd'];return row

def summarize(rows):
    obs=[r for r in rows if r['status']=='OBSERVED_PROXY']; nets=[r['net_usd'] for r in obs]; ung=[r['ungated_net_usd'] for r in rows if r['ungated_net_usd'] is not None]
    return dict(scheduled=len(rows),statuses=dict(Counter(r['status'] for r in rows)),observed=len(obs),positive=sum(x>0 for x in nets),target_hits={str(t):sum(x>=t for x in nets) for t in TARGETS},ungated_target_hits={str(t):sum(x>=t for x in ung) for t in TARGETS},best_net=max(nets,default=None),median_net=statistics.median(nets) if nets else None,best_ungated_net=max(ung,default=None))

def run(path):
    slots,source=load(path)
    rows=[evaluate(slots[i],slots[i+5],s,n) for n in SIZES for i in range(11) for s in E.SYMS]
    summary={str(n):summarize([r for r in rows if r['notional']==n]) for n in SIZES}
    by_symbol={s:{str(n):summarize([r for r in rows if r['notional']==n and r['symbol']==s]) for n in SIZES} for s in E.SYMS}
    return E.seal(dict(version=V,classification='RETROSPECTIVE_QUOTE_CAPACITY',source_archive_sha256=E.digest(Path(path).read_bytes()),source_result_seal=source['record_sha256'],source_trial=source['trial_id'],parameters=dict(sizes=list(SIZES),targets=list(TARGETS),fee_per_side=FEE,max_entry_spread_bps=50,entry_slots=list(range(11)),horizon_slots=5),boundaries_bps={str(n):{str(t):boundary(n,t) for t in TARGETS} for n in SIZES},summary=summary,by_symbol=by_symbol,rows=rows,order_authority='NONE',interpretation='Displayed level-one quotes, overlapping retrospective windows, not fills; outcome availability is not entry-time knowledge.'))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--evidence',required=True);p.add_argument('--out',required=True);a=p.parse_args();r=run(a.evidence);E.write(a.out,r);print(json.dumps({k:v for k,v in r.items() if k not in ('rows','by_symbol')},indent=2))
if __name__=='__main__':main()
