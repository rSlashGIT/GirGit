from scripts.verify_release import approved,eligible
def sample():
    return dict(merged=True,merge_commit_sha='release',base={'ref':'main','repo':{'full_name':'a/b'}},head={'ref':'dev','sha':'head','repo':{'full_name':'a/b'}},user={'login':'author'})
def review(login='reviewer',state='APPROVED',commit='head',id=1):
    return dict(user={'login':login},state=state,commit_id=commit,id=id,author_association='COLLABORATOR')
def test_release_branch_and_commit():
    p=sample();assert eligible(p,'release');assert not eligible(p,'wrong')
    p['head']['ref']='feature/bug';assert not eligible(p,'release')
def test_review_required_and_current():
    p=sample();assert approved(p,[review()])
    assert not approved(p,[])
    assert not approved(p,[review(login='author')])
    assert not approved(p,[review(commit='old')])
    assert not approved(p,[review(),review(state='CHANGES_REQUESTED',id=2)])
