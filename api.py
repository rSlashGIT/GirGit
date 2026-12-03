"""Read-only classroom API. No GitHub credentials or private project source exposed."""
import json,re,subprocess,time,threading,zipfile
from pathlib import Path
from datetime import datetime,timezone
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import FileResponse,HTMLResponse,JSONResponse
from model import ROOT,features,score,dt
app=FastAPI(title="GirGit",docs_url=None,redoc_url=None)
CACHE={}; LOCK=threading.Lock(); DEMO="rslashgit/girgit"
def gh(path):
    try:
        return json.loads(subprocess.check_output(['gh','api',path],text=True,encoding='utf8',timeout=14,stderr=subprocess.DEVNULL))
    except Exception:raise HTTPException(502,"GitHub data unavailable. Check repository access or rate limits.")
def checked(owner,repo):
    if not re.fullmatch(r'[A-Za-z0-9_.-]{1,100}',owner) or not re.fullmatch(r'[A-Za-z0-9_.-]{1,100}',repo) or owner in ('.','..') or repo in ('.','..'):raise HTTPException(400,'Invalid repository')
    meta=gh(f'repos/{owner}/{repo}')
    if meta.get('private') and (owner+'/'+repo).lower()!=DEMO:raise HTTPException(403,'Private project analysis is local-only; no private project data is published.')
    return f'{owner}/{repo}'
def run_info(owner,repo,pr):
    name=checked(owner,repo)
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
    if not 1<=pr<=10000000:raise HTTPException(400,'Invalid pull request')
    key=(owner.lower(),repo.lower(),pr)
    with LOCK:
        if key in CACHE and time.monotonic()-CACHE[key][0]<25:return CACHE[key][1]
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
