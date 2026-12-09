"""Validate the same trained artifact deployed to browsers; no network or secrets."""
import csv,json,subprocess,hashlib
import joblib,numpy as np
from sklearn.metrics import roc_auc_score,recall_score,precision_score,accuracy_score
from model import ROOT,FEATURES
from scripts.build_site import export_forest,build
def test_model_card_and_holdout():
    card=json.loads((ROOT/'artifacts/card.json').read_text())
    assert card['features']==FEATURES
    assert hashlib.sha256((ROOT/'artifacts/model.joblib').read_bytes()).hexdigest()[:12]==card['version']
    rows=list(csv.DictReader((ROOT/'data/training.csv').open(encoding='utf8')))
    assert len(rows)==card['rows']
    assert card['train']+card['validation']+card['test']==len(rows)
    test=rows[-card['test']:]
    x=np.array([[float(r[k]) for k in FEATURES] for r in test])
    y=np.array([int(r['failed']) for r in test])
    p=joblib.load(ROOT/'artifacts/model.joblib').predict_proba(x)[:,1]
    labels=p>=card['threshold']
    actual=dict(roc_auc=roc_auc_score(y,p),recall=recall_score(y,labels),precision=precision_score(y,labels),accuracy=accuracy_score(y,labels))
    for key,val in actual.items():assert abs(val-card['metrics'][key])<1e-9,(key,val)
    assert actual['roc_auc']>=0.70 and actual['recall']>=0.50
def test_browser_model_parity():
    forest=export_forest()
    rows=list(csv.DictReader((ROOT/'data/training.csv').open(encoding='utf8')))
    rows=rows[-360:]
    x=[{k:float(r[k]) for k in FEATURES} for r in rows]
    expected=joblib.load(ROOT/'artifacts/model.joblib').predict_proba(np.array([[r[k] for k in FEATURES] for r in x]))[:,1]
    cmd=['node','--input-type=module','-e',"import {probability} from './shared/risk.mjs'; import fs from 'node:fs'; const {forest,x}=JSON.parse(fs.readFileSync(0,'utf8')); console.log(JSON.stringify(x.map(r=>probability(forest,r))));"]
    p=subprocess.run(cmd,cwd=ROOT,input=json.dumps(dict(forest=forest,x=x)),text=True,capture_output=True,check=True)
    np.testing.assert_allclose(json.loads(p.stdout),expected,atol=1e-12,rtol=0)
def test_build_bundle():
    build()
    out=ROOT/'dist'
    for name in ['index.html','app.js','risk.mjs','forest.json','card.json','release.json','extension.zip','training.csv']:
        assert (out/name).stat().st_size>0
    import zipfile
    with zipfile.ZipFile(out/'extension.zip') as z:
        assert {'manifest.json','background.js','risk.mjs','forest.json'}<=set(z.namelist())
        assert json.loads(z.read('manifest.json'))['background']['type']=='module'
        assert z.read('forest.json')==(out/'forest.json').read_bytes()
