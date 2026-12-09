"""Reject production deployment unless the exact main commit came from an approved dev PR."""
import json,os,subprocess
def eligible(pr,sha):
    return pr.get('merged') is True and pr.get('merge_commit_sha')==sha and pr['base']['ref']=='main' and pr['head']['ref']=='dev' and pr['base']['repo']['full_name']==pr['head']['repo']['full_name']
def approved(pr,reviews):
    author=pr['user']['login'].lower()
    latest={}
    for r in sorted(reviews,key=lambda r:(r.get('submitted_at') or '',r['id'])):
        if r['state'] in {'APPROVED','CHANGES_REQUESTED','DISMISSED'}:latest[r['user']['login'].lower()]=r
    if any(r['state']=='CHANGES_REQUESTED' for r in latest.values()):return False
    return any(login!=author and r['state']=='APPROVED' and r['commit_id']==pr['head']['sha'] and r.get('author_association') in {'OWNER','MEMBER','COLLABORATOR'} for login,r in latest.items())
def gh(path,paginate=False):
    args=['gh','api',path]+(['--paginate','--slurp'] if paginate else [])
    data=json.loads(subprocess.check_output(args,text=True))
    return [r for page in data for r in page] if paginate else data
def main():
    repo=os.environ['GITHUB_REPOSITORY'];sha=os.environ['GITHUB_SHA']
    for candidate in gh(f'repos/{repo}/commits/{sha}/pulls?per_page=100'):
        pr=gh(f'repos/{repo}/pulls/{candidate["number"]}')
        if eligible(pr,sha) and approved(pr,gh(f'repos/{repo}/pulls/{pr["number"]}/reviews?per_page=100',True)):
            print(f'Approved merged PR #{pr["number"]}; exact release commit {sha}')
            return
    raise SystemExit('No independently approved dev -> main PR for this exact commit; deployment blocked.')
if __name__=='__main__':main()
