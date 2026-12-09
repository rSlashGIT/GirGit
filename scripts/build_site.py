"""Build the deployable static ML application and MV3 extension from one commit."""
import hashlib, json, os, pathlib, shutil, subprocess, sys, zipfile
import joblib
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from model import FEATURES
from demo_app import cart_total,discount
def export_forest():
    artifact=ROOT/'artifacts/model.joblib'
    card=json.loads((ROOT/'artifacts/card.json').read_text())
    assert hashlib.sha256(artifact.read_bytes()).hexdigest()[:12]==card['version'], 'model/card mismatch'
    m=joblib.load(artifact)
    assert list(m.classes_)==[0,1] and m.n_features_in_==len(FEATURES)
    trees=[]
    for e in m.estimators_:
        t=e.tree_
        trees.append(dict(l=t.children_left.tolist(),r=t.children_right.tolist(),f=t.feature.tolist(),t=t.threshold.tolist(),p=[float(v[0][1]/sum(v[0])) for v in t.value]))
    return dict(version=card['version'],threshold=card['threshold'],features=FEATURES,trees=trees)
def build():
    out=ROOT/'dist'
    if out.exists():shutil.rmtree(out)
    shutil.copytree(ROOT/'web',out)
    forest=export_forest()
    (out/'forest.json').write_text(json.dumps(forest,separators=(',',':')),encoding='utf8')
    shutil.copyfile(ROOT/'shared/risk.mjs',out/'risk.mjs')
    shutil.copyfile(ROOT/'artifacts/card.json',out/'card.json')
    shutil.copyfile(ROOT/'data/training.csv',out/'training.csv')
    sha=os.environ.get('GITHUB_SHA') or subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    repo=os.environ.get('GITHUB_REPOSITORY','rSlashGIT/GirGit')
    run=os.environ.get('GITHUB_RUN_ID')
    meta=dict(commit=sha,branch=os.environ.get('GITHUB_REF_NAME','local'),run_url=f'https://github.com/{repo}/actions/runs/{run}' if run else None,model_version=forest['version'],cart_total=cart_total(10,3),discount=discount(100,10),bulk_discount=discount(200,15),source='GitHub Actions' if run else 'Local build')
    (out/'release.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
    (out/'.nojekyll').touch()
    ext=out/'extension'
    shutil.copytree(ROOT/'extension',ext)
    shutil.copyfile(out/'risk.mjs',ext/'risk.mjs')
    shutil.copyfile(out/'forest.json',ext/'forest.json')
    with zipfile.ZipFile(out/'extension.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(ext.rglob('*')):
            if f.is_file():z.write(f,f.relative_to(ext))
    print('Build ready:',out, 'commit',sha[:12],'model',forest['version'])
if __name__=='__main__':build()
