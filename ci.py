import os,json,subprocess,sys,pathlib
from datetime import datetime,timezone
from model import features,score,ROOT
repo=os.environ.get('GITHUB_REPOSITORY','')
event=os.environ.get('GITHUB_EVENT_NAME','push')
branch=os.environ.get('GITHUB_HEAD_REF') or os.environ.get('GITHUB_REF_NAME','main')
history=[]
try:
    if repo:
        # Only read history from this workflow, not other workflows or current results.
        data=json.loads(subprocess.check_output(['gh','api',f'repos/{repo}/actions/workflows/ci.yml/runs?per_page=100'],text=True,encoding='utf8',timeout=25))
        history=data['workflow_runs']
        current=next((r for r in history if str(r['id'])==os.environ.get('GITHUB_RUN_ID')),None)
        at=current['created_at'] if current else datetime.now(timezone.utc).isoformat()
    else:at=datetime.now(timezone.utc).isoformat()
except Exception:
    at=datetime.now(timezone.utc).isoformat()
risk=score(features(history,at,event,branch))
pathlib.Path('ci-risk.json').write_text(json.dumps(risk,indent=2))
print(json.dumps(risk,indent=2))
if os.environ.get('GITHUB_OUTPUT'):
    with open(os.environ['GITHUB_OUTPUT'],'a') as f:f.write('extra='+str(risk['extra_tests']).lower()+'\n')
if os.environ.get('GITHUB_STEP_SUMMARY'):
    with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:f.write('## GirGit pre-build risk\n\n'+json.dumps(risk,indent=2)+'\n\nMandatory tests always run.\n')
