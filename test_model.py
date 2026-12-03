from model import features,score
def test_no_future_leakage():
    h=[{'conclusion':'failure','updated_at':'2026-01-02T00:00:00Z','run_attempt':1},{'conclusion':'success','updated_at':'2026-01-01T00:00:00Z','run_attempt':1}]
    x=features(h,'2026-01-01T12:00:00Z','pull_request','feature');assert x['prior_runs']==1 and x['last_failed']==0
def test_insufficient_history():assert score(features([],'2026-01-01T00:00:00Z','push','main'))['extra_tests']
def test_model_score():
    h=[{'conclusion':'success','updated_at':'2026-01-01T00:00:00Z','run_attempt':1}]*4
    p=score(features(h,'2026-01-02T00:00:00Z','push','main'));assert 0<=p['risk']<=1
