import json,subprocess,sys
from model import features,score
repo=sys.argv[1]
data=json.loads(subprocess.check_output(['gh','api',f'repos/{repo}/actions/runs?per_page=100'],text=True,encoding='utf8'))['workflow_runs']
current=next(r for r in data if r.get('conclusion') in ('success','failure'))
history=[r for r in data if r['workflow_id']==current['workflow_id']]
d=score(features(history,current['created_at'],current['event'],current['head_branch']))
d.update(repo=repo,actual_ci=current['conclusion'],run_id=current['id'],note='Historical backtest; current and later outcomes excluded. Not public.')
print(json.dumps(d,indent=2))
