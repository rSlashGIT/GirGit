"""Pre-build signals only, shared by trainer, CI, and extension API."""
from datetime import datetime,timezone
import pathlib,json,joblib,numpy as np
ROOT=pathlib.Path(__file__).resolve().parent
FEATURES=['prior_runs','failure_rate','last_failed','failure_streak','is_pr','is_push','is_manual','main_branch']
def dt(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
def features(history,at,event,branch):
    eligible=sorted((r for r in history if r.get('conclusion') in ('success','failure') and r.get('updated_at') and dt(r['updated_at'])<dt(at) and r.get('run_attempt',1)==1),key=lambda r:dt(r['updated_at']),reverse=True)
    recent=eligible[:10]; streak=0
    for r in recent:
        if r['conclusion']!='failure':break
        streak+=1
    return dict(zip(FEATURES,[len(recent),sum(r['conclusion']=='failure' for r in recent)/len(recent) if recent else 0.0,int(bool(recent and recent[0]['conclusion']=='failure')),streak,int(event in ('pull_request','pull_request_target')),int(event=='push'),int(event=='workflow_dispatch'),int(branch in ('main','master'))]))
def score(x):
    if x['prior_runs']<3:return {'risk':None,'band':'Insufficient history','extra_tests':True,'features':x}
    a=joblib.load(ROOT/'artifacts/model.joblib')
    p=float(a.predict_proba(np.asarray([[x[k] for k in FEATURES]],dtype=float))[0,1])
    card=json.loads((ROOT/'artifacts/card.json').read_text())
    return {'risk':round(p,4),'band':'Elevated' if p>=card['threshold'] else 'Standard','extra_tests':p>=card['threshold'],'features':x,'model_version':card['version']}
