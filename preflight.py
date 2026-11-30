"""Coverage only: no new outcome calculations."""
import argparse, hashlib,json,zipfile,statistics as st
from pathlib import Path

def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def req(x,m):
    if not x:raise ValueError(m)
def sealed(b):
    x=json.loads(b);h=x.pop('record_sha256');req(sha(canon(x))==h,'seal');return x
def coverage(g,b,s,start,end):
    return all((b,s,u) in g and g[b,s,u][5]>0 for u in range(start,end,300))
BASE_SEAL='32062866a174ad7c3c6a59bfbacac4ed3801d199e04aee849bb4a6357cb32947'
def inspect(base,archives):
    raw=base.read_bytes();req(json.loads(raw)['record_sha256']==BASE_SEAL,'baseline identity');old=sealed(raw);out=[]
    for src,p in zip(old['sources'],archives,strict=True):
        req(sha(p.read_bytes())==src['archive_sha256'],'archive identity')
        with zipfile.ZipFile(p) as z:
            reg=sealed(z.read('registration.json'));cfg=reg['config'];col=sealed(z.read('collection.json'));dec=sealed(z.read('decisions.json'));req(reg['trial_id']==src['trial'],'trial');req(dec['collection_sha256']==sha(z.read('collection.json')),'link');g={}
            for i,(b,s,a,e) in enumerate(cfg['jobs']):
                n=f'page_{i:03}.json';rawpage=z.read(n);req(sha(rawpage)==col['pages'][n],'page hash');pg=sealed(rawpage);req(pg['job']==[b,s,a,e],'job')
                for r in json.loads(pg['body']):
                    if a<=r[0]<e:
                        k=(b,s,r[0]);req(k not in g or g[k]==r,'conflict');g[k]=r
            ds={(r['block'],r['t']):r for r in dec['rows']}
            for r in src['rows']:
                if r['qualified'] is not True:continue
                b,t=r['block'],r['t'];syms=sorted(r['past']);d=ds[b,t];req(set(syms)==set(d['eligible']) and d['environment']['range_pass'] is True,'population');pick=min(syms,key=lambda s:(r['past'][s],s));req(pick==r['picks']['raw_down'],'selector')
                for s in syms:
                    req(coverage(g,b,s,t-3600,t+14400),'primary coverage');req(g[b,s,t-3600][3]>0 and g[b,s,t][3]>0,'entry');req(g[b,s,t-300][4]/g[b,s,t-3600][3]-1==r['past'][s],'past reconstruction')
                secondary=all(coverage(g,b,s,t+900,t+15300) for s in syms)
                out.append(dict(trial=src['trial'],block=b,t=t,eligible=syms,pick=pick,secondary_coverage=secondary,baseline_delta=r['net'][pick]-st.mean(r['net'].values())))
    req(len(out)==47 and len({r['t'] for r in out})==47,'population count');out.sort(key=lambda r:r['t']);m=st.median(r['baseline_delta'] for r in out)
    return dict(version='E30-R-preflight-v1',classification='COVERAGE_AND_EXPOSED_BASELINE_ONLY',baseline_sha256=sha(base.read_bytes()),baseline_seal=BASE_SEAL,archives=[sha(p.read_bytes()) for p in archives],primary_n=len(out),secondary_n=sum(r['secondary_coverage'] for r in out),baseline_median=m,threshold=m/2,rows=out)
def main():
    p=argparse.ArgumentParser();p.add_argument('--baseline',type=Path,required=True);p.add_argument('--e21',type=Path,required=True);p.add_argument('--e22',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();x=inspect(a.baseline,[a.e21,a.e22]);x['record_sha256']=sha(canon(x));
    with a.out.open('x',encoding='utf8',newline='\n') as f:json.dump(x,f,indent=2,allow_nan=False)
    print({k:v for k,v in x.items() if k!='rows'})
if __name__=='__main__':main()
