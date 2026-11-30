"""Candidate terminal falsification controller. Do not execute on archives before ARBITER clearance."""
import argparse,json,zipfile,statistics as st,subprocess
from pathlib import Path
from preflight import sha,canon,req,sealed,inspect

def net(entry,exit):
    req(entry>0 and exit>0,'price');return 150*(exit/entry-1-.007573)
def summary(v):
    return dict(n=len(v),median=st.median(v) if v else None,mean=st.mean(v) if v else None,total=sum(v),positive=sum(x>0 for x in v),ties=sum(x==0 for x in v))
def decision(m,threshold):return 'RETIRED' if m<=0 or m<=threshold+1e-9 else 'SURVIVES_PRIMARY_ONLY'
def contrast(rows,excluded=None,remove_benchmark=True):
    rr=[r for r in rows if r['pick']!=excluded];out={}
    for arm in ('original','primary','secondary'):
        v=[]; small=0
        for r in rr:
            x=r[arm]
            if x is None:continue
            u=[n for s,n in x.items() if not remove_benchmark or s!=excluded];req(bool(u),'empty benchmark');small+=len(u)<5;v.append(x[r['pick']]-st.mean(u))
        out[arm]=summary(v);out[arm]['fewer_than_five_benchmark_members']=small
    a,b=out['original']['median'],out['primary']['median'];out['diagnostic_survival']=None if a is None or b is None else decision(b,a/2)
    return out

def run(pf,archives):
    rows=[];weeks=[]
    for p in archives:
        with zipfile.ZipFile(p) as z:
            reg=sealed(z.read('registration.json'));cfg=reg['config'];trial=reg['trial_id'];g={}
            for i,(b,s,a,e) in enumerate(cfg['jobs']):
                for r in json.loads(sealed(z.read(f'page_{i:03}.json'))['body']):
                    if a<=r[0]<e:g[b,s,r[0]]=r
            for b,(a,e) in enumerate(cfg['blocks']):
                weeks.extend((trial,b,w) for w in range(a,e,604800))
            for r in pf['rows']:
                if r['trial']!=trial:continue
                b,t=r['block'],r['t'];x=dict(r);x['week']=cfg['blocks'][b][0]+((t-cfg['blocks'][b][0])//604800)*604800
                for arm in ('original','primary','secondary'):
                    x[arm]=None if arm=='secondary' and not r['secondary_coverage'] else {s:net(g[b,s,t-300][4] if arm=='original' else g[b,s,t+(900 if arm=='secondary' else 0)][3],g[b,s,t+14100+(900 if arm=='secondary' else 0)][4]) for s in r['eligible']}
                req(abs(x['original'][r['pick']]-st.mean(x['original'].values())-r['baseline_delta'])<1e-12,'baseline delta mismatch');rows.append(x)
    rows.sort(key=lambda r:r['t']);req(len(rows)==47,'population');allr=contrast(rows);symbols=sorted({s for r in rows for s in r['eligible']});return dict(rows=rows,pooled=allr,disposition=decision(allr['primary']['median'],pf['threshold']),exclude_symbol={s:contrast(rows,s) for s in symbols},exclude_selected_rows_only={s:contrast(rows,s,False) for s in symbols},exclude_week={f'{t}:{b}:{w}':contrast([r for r in rows if (r['trial'],r['block'],r['week'])!=(t,b,w)]) for t,b,w in weeks})

def verify_clearance(root,clear):
    mf=root/'E30R_SHA256SUMS.txt'
    req(clear.get('disposition')=='ARBITER_VERIFIED_EXECUTION_AUTHORIZED' and len(clear.get('commit',''))==40 and all(c in '0123456789abcdef' for c in clear['commit']) and bool(clear.get('review_reference')) and clear.get('manifest_sha256')==sha(mf.read_bytes()),'clearance required (operator attestation, not independently authenticated)')
    def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
    head=git('rev-parse','HEAD');req(head==clear['commit'],'HEAD mismatch');req(not git('status','--porcelain','--untracked-files=all'),'working tree not clean')
    for l in mf.read_text().splitlines():
        h,n=l.split('  ',1);req(sha((root/n).read_bytes())==h,'manifest mismatch '+n)
        req(sha(subprocess.check_output(['git','show',f'HEAD:./{n}'],cwd=root))==h,'committed bytes mismatch '+n)
    req(subprocess.check_output(['git','show','HEAD:./E30R_SHA256SUMS.txt'],cwd=root)==mf.read_bytes(),'committed manifest mismatch')
    return head

def verify_preflight(pf,frozen):req(pf==frozen,'preflight mismatch')
def require_new_output(path):req(not path.exists(),'output already exists')

def main():
    p=argparse.ArgumentParser();p.add_argument('--baseline',type=Path,required=True);p.add_argument('--e21',type=Path,required=True);p.add_argument('--e22',type=Path,required=True);p.add_argument('--clearance',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();root=Path(__file__).resolve().parent;mf=root/'E30R_SHA256SUMS.txt';require_new_output(a.out);clear=json.loads(a.clearance.read_text());head=verify_clearance(root,clear)
    pf=inspect(a.baseline,[a.e21,a.e22]);frozen=sealed((root/'E30R_PREFLIGHT.json').read_bytes());verify_preflight(pf,frozen);x=dict(version='SL-RP-002-E30-R-v1',classification='EXPOSED_TERMINAL_FALSIFICATION',authority='NONE',clearance=clear,git_head=head,manifest_sha256=sha(mf.read_bytes()),preflight_sha256=sha((root/'E30R_PREFLIGHT.json').read_bytes()),**run(pf,[a.e21,a.e22]));x['record_sha256']=sha(canon(x))
    with a.out.open('x',encoding='utf8',newline='\n') as f:json.dump(x,f,indent=2,allow_nan=False)
if __name__=='__main__':main()
