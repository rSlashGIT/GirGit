"""GirGit: collect real historical GitHub Actions results, no secrets stored."""
import concurrent.futures as cf, csv, json, subprocess, os, pathlib
from datetime import datetime,timezone
ROOT=pathlib.Path(__file__).resolve().parent
DATA=ROOT/'data'; DATA.mkdir(exist_ok=True)
REPOS=['fastapi/fastapi','pallets/flask','psf/requests','pandas-dev/pandas','scikit-learn/scikit-learn','pytest-dev/pytest','encode/httpx','pydantic/pydantic']
def gh(path):
    return json.loads(subprocess.check_output(['gh','api',path],text=True,encoding='utf8',timeout=30,stderr=subprocess.DEVNULL))
def collect(repo):
    out=[]
    for page in range(1,5):
        try: out+=gh(f'repos/{repo}/actions/runs?per_page=100&page={page}')['workflow_runs']
        except Exception as e: print(repo,type(e).__name__,flush=True);break
    # Retain only public metadata, no author identities or source.
    fields=('id','workflow_id','event','head_branch','created_at','updated_at','conclusion','run_attempt')
    return [dict(repo=repo,**{k:r.get(k) for k in fields}) for r in out if r.get('conclusion') in ('success','failure') and r.get('run_attempt',1)==1]
if __name__=='__main__':
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        runs=[]
        for repo,rows in zip(REPOS,pool.map(collect,REPOS)):
            print(repo,len(rows),flush=True);runs+=rows
    runs=list({r['id']:r for r in runs}.values())
    if len(runs)<200: raise RuntimeError('Insufficient real build outcomes')
    (DATA/'public-runs.json').write_text(json.dumps(runs,indent=1),encoding='utf8')
    print('REAL RUNS',len(runs),flush=True)
