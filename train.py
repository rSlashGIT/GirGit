"""Adapt MIT build-prediction project's pre-execution RandomForest approach to GitHub Actions history."""
import json, pathlib,hashlib,joblib, numpy as np,pandas as pd,mlflow
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score,average_precision_score,accuracy_score,f1_score,recall_score,precision_score
from model import ROOT,FEATURES,features,dt
from collections import defaultdict
D=ROOT/'data'; A=ROOT/'artifacts'; A.mkdir(exist_ok=True)
raw=(D/'public-runs.json').read_bytes(); runs=json.loads(raw); groups=defaultdict(list)
for r in runs:groups[(r['repo'],r['workflow_id'])].append(r)
rows=[]
for key,history in groups.items():
    for r in history:
        x=features(history,r['created_at'],r['event'],r['head_branch'])
        if x['prior_runs']>=3:rows.append(dict(repo=r['repo'],run_id=r['id'],created_at=r['created_at'],**x,failed=int(r['conclusion']=='failure')))
df=pd.DataFrame(rows).sort_values('created_at'); df.to_csv(D/'training.csv',index=False)
n=len(df); a=int(n*.6); b=int(n*.8)
if n<100 or df.failed.nunique()!=2:raise RuntimeError('insufficient real labelled records')
X=df[FEATURES].to_numpy(float); y=df.failed.to_numpy()
if len(set(y[:a]))<2 or len(set(y[b:]))<2:raise RuntimeError('insufficient class diversity')
rf=RandomForestClassifier(n_estimators=100,max_depth=5,min_samples_leaf=12,random_state=42,n_jobs=2,class_weight='balanced_subsample').fit(X[:a],y[:a])
lr=LogisticRegression(max_iter=500,class_weight='balanced').fit(X[:a],y[:a])
pv=rf.predict_proba(X[a:b])[:,1]
threshold=max([.25,.35,.45,.5,.6],key=lambda t:f1_score(y[a:b],pv>=t,zero_division=0))
def metrics(p,t):
    pred=p>=t
    return {'accuracy':float(accuracy_score(y[b:],pred)),'roc_auc':float(roc_auc_score(y[b:],p)),'pr_auc':float(average_precision_score(y[b:],p)),'f1':float(f1_score(y[b:],pred,zero_division=0)),'recall':float(recall_score(y[b:],pred,zero_division=0)),'precision':float(precision_score(y[b:],pred,zero_division=0))}
m=metrics(rf.predict_proba(X[b:])[:,1],threshold); base=metrics(lr.predict_proba(X[b:])[:,1],.5)
joblib.dump(rf,A/'model.joblib',compress=3); version=hashlib.sha256((A/'model.joblib').read_bytes()).hexdigest()[:12]
mlflow.set_tracking_uri('sqlite:///'+(ROOT/'mlflow.db').as_posix());mlflow.set_experiment('GirGit pre-build prediction')
with mlflow.start_run() as run:
    mlflow.log_params({'algorithm':'RandomForest','trees':100,'max_depth':5,'seed':42,'threshold':threshold,'split':'chronological 60/20/20','feature_count':len(FEATURES),'training_rows':a})
    mlflow.log_metrics(m);mlflow.log_artifact(str(A/'model.joblib'))
    card={'version':version,'data_sha256':hashlib.sha256(raw).hexdigest(),'rows':n,'raw_runs':len(runs),'train':a,'validation':b-a,'test':n-b,'failed':int(df.failed.sum()),'threshold':threshold,'metrics':m,'logistic_baseline':base,'test_failure_rate':float(y[b:].mean()),'features':FEATURES,'feature_importance':dict(zip(FEATURES,rf.feature_importances_.tolist())),'mlflow_run':run.info.run_id,'source':'Public GitHub Actions API','repos':sorted(df.repo.unique()),'limitation':'Historical association, uncalibrated probability; cross-repository transfer unverified. Never bypass mandatory tests.'}
    (A/'card.json').write_text(json.dumps(card,indent=2));mlflow.log_artifact(str(A/'card.json'))
print(json.dumps(card,indent=2))
