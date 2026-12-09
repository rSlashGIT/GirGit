"""Read-only classroom API. No GitHub credentials or private project source exposed."""
import json,re,subprocess,time,threading,zipfile
import httpx
from pathlib import Path
from datetime import datetime,timezone
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import FileResponse,HTMLResponse,JSONResponse
from model import ROOT,features,score,dt
app=FastAPI(title="GirGit",docs_url=None,redoc_url=None,openapi_url=None)
CACHE={}; LOCK=threading.Lock(); DEMO="rslashgit/girgit"
CALLS=[]
PUBLIC_REPOS={x.lower() for x in ('fastapi/fastapi','pallets/flask','psf/requests','pandas-dev/pandas','scikit-learn/scikit-learn','pytest-dev/pytest','encode/httpx','pydantic/pydantic')}
DEMO_PRS={1,2}
# Only the deliberately prepared demo PRs may use the signed-in owner's CLI.
# Other repositories never reach the authenticated CLI.
def gh(path):
    try:
        if path in ('repos/rSlashGIT/GirGit','repos/rSlashGIT/GirGit/pulls/1','repos/rSlashGIT/GirGit/pulls/2','repos/rSlashGIT/GirGit/actions/runs?per_page=100'):
            return json.loads(subprocess.check_output(['gh','api',path],text=True,encoding='utf8',timeout=14,stderr=subprocess.DEVNULL))
        with httpx.Client(timeout=12,follow_redirects=False,trust_env=False,headers={'Accept':'application/vnd.github+json','User-Agent':'GirGit-classroom'}) as c:
            r=c.get('https://api.github.com/'+path)
            r.raise_for_status()
            return r.json()
    except Exception:
        raise HTTPException(502,"GitHub data unavailable or public rate limit reached.")
def checked(owner,repo,pr):
    name=(owner+'/'+repo).lower()
    if name==DEMO and pr in DEMO_PRS:
        return 'rSlashGIT/GirGit'
    if name not in PUBLIC_REPOS:
        raise HTTPException(403,'This classroom build supports only the GirGit demo PRs and approved public repositories.')
    return name
def run_info(owner,repo,pr):
    name=checked(owner,repo,pr)
    p=gh(f'repos/{name}/pulls/{pr}')
    branch=p['head']['ref'];sha=p['head']['sha']
    data=gh(f'repos/{name}/actions/runs?per_page=100')
    runs=data['workflow_runs']
    candidates=[r for r in runs if r.get('head_sha')==sha and r.get('event')=='pull_request']
    # Pick a real workflow: prefer the named GirGit CI, otherwise the latest matching PR workflow.
    current=next((r for r in candidates if r.get('name')=='GirGit CI'),None) or next(iter(candidates),None)
    if not current:
        current=next((r for r in runs if r.get('head_sha')==sha),None)
    if current:
        workflow=current['workflow_id'];at=current['created_at'];event=current['event'];branch=current['head_branch']
    else:
        recent=next((r for r in runs if r.get('event')=='pull_request'),None)
        workflow=recent['workflow_id'] if recent else None
        at=datetime.now(timezone.utc).isoformat();event='pull_request'
    history=[r for r in runs if r['workflow_id']==workflow]
    d=score(features(history,at,event,branch))
    d.update(repo=name,pr=pr,workflow=current.get('name') if current else 'Previous PR workflow',actual_ci=(current.get('conclusion') or current.get('status')) if current else None,run_url=current.get('html_url') if current else None,changed_files=p.get('changed_files'),additions=p.get('additions'),deletions=p.get('deletions'),prediction_as_of=at,advisory=True)
    return d
@app.get('/api/pr/{owner}/{repo}/{pr}')
def pr_analysis(owner:str,repo:str,pr:int):
    checked(owner,repo,pr)
    if not 1<=pr<=10000000:raise HTTPException(400,'Invalid pull request')
    key=(owner.lower(),repo.lower(),pr)
    with LOCK:
        if key in CACHE and time.monotonic()-CACHE[key][0]<25:return CACHE[key][1]
        now=time.monotonic()
        CALLS[:]=[x for x in CALLS if now-x<60]
        if len(CALLS)>=10:raise HTTPException(429,'Classroom API is busy; retry after a minute.')
        CALLS.append(now)
        if len(CACHE)>150:CACHE.clear()
        d=run_info(owner,repo,pr);CACHE[key]=(time.monotonic(),d)
        return d
@app.get('/health')
def health():
    return {'status':'ready','model':json.loads((ROOT/'artifacts/card.json').read_text())['version']}
@app.get('/api/model')
def model():return json.loads((ROOT/'artifacts/card.json').read_text())
@app.get('/api/demo')
def demo():
    p=ROOT/'demo-evidence.json'
    return json.loads(p.read_text(encoding='utf-8-sig')) if p.exists() else {'status':'Verification not yet recorded'}
@app.get('/training.csv')
def training():return FileResponse(ROOT/'data/training.csv',filename='GirGit-training.csv',media_type='text/csv')
@app.get('/extension.zip')
def extension():return FileResponse(ROOT/'GirGit-extension.zip',filename='GirGit-extension.zip',media_type='application/zip')
@app.get('/demo-cart')
def cart():
    import httpx
    try:return httpx.get('http://127.0.0.1:18531/cart?price=10&quantity=3',timeout=3).json()
    except Exception:raise HTTPException(503,'Sandbox container not running')
@app.get('/')
def home():return FileResponse(ROOT/'web/index.html',media_type='text/html')
@app.get('/app.js')
def script():return FileResponse(ROOT/'web/app.js',media_type='application/javascript')
@app.get('/style.css')
def style():return FileResponse(ROOT/'web/style.css',media_type='text/css')
