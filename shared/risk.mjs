// Same pre-build features and exact RandomForest tree voting as model.py.
export const FEATURES=['prior_runs','failure_rate','last_failed','failure_streak','is_pr','is_push','is_manual','main_branch'];
export function features(history,at,event,branch){
  const eligible=history.filter(r=>['success','failure'].includes(r.conclusion)&&r.updated_at&&Date.parse(r.updated_at)<Date.parse(at)&&(r.run_attempt??1)===1).sort((a,b)=>Date.parse(b.updated_at)-Date.parse(a.updated_at));
  const recent=eligible.slice(0,10); let streak=0;
  for(const r of recent){if(r.conclusion!=='failure')break;streak++}
  const n=recent.length;
  return {prior_runs:n,failure_rate:n?recent.filter(r=>r.conclusion==='failure').length/n:0,last_failed:+(recent[0]?.conclusion==='failure'),failure_streak:streak,is_pr:+['pull_request','pull_request_target'].includes(event),is_push:+(event==='push'),is_manual:+(event==='workflow_dispatch'),main_branch:+['main','master'].includes(branch)};
}
export function probability(forest,x){
  const row=forest.features.map(k=>Math.fround(Number(x[k])));
  if(row.some(v=>!Number.isFinite(v)))throw new Error('Invalid model input');
  let sum=0;
  for(const tree of forest.trees){
    let i=0;
    while(tree.l[i]!==-1)i=row[tree.f[i]]<=tree.t[i]?tree.l[i]:tree.r[i];
    sum+=tree.p[i];
  }
  return sum/forest.trees.length;
}
export function score(forest,x){
  if(x.prior_runs<3)return {risk:null,band:'Insufficient history',extra_tests:true,features:x,model_version:forest.version};
  const p=probability(forest,x);
  return {risk:Math.round(p*10000)/10000,band:p>=forest.threshold?'Elevated':'Standard',extra_tests:p>=forest.threshold,features:x,model_version:forest.version};
}
export function parsePR(url){
  const u=new URL(url);
  const m=u.pathname.match(/^\/([\w.-]+)\/([\w.-]+)\/pull\/(\d+)(?:\/.*)?$/);
  if(u.protocol!=='https:'||u.hostname!=='github.com'||u.port||u.username||u.password||!m||['.','..'].includes(m[1])||['.','..'].includes(m[2])||!Number.isSafeInteger(Number(m[3]))||Number(m[3])<1)throw Error('Open a valid public GitHub pull request.');
  return {owner:m[1],repo:m[2],pr:Number(m[3])};
}
async function github(path){
  const r=await fetch('https://api.github.com/'+path,{headers:{Accept:'application/vnd.github+json'},credentials:'omit',redirect:'error',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(15000)});
  if(r.status===403||r.status===429)throw Error('GitHub public API limit reached. Retry later; no result was invented.');
  if(r.status===404)throw Error('PR unavailable publicly. Private repositories are not supported.');
  if(!r.ok)throw Error('GitHub API returned '+r.status);
  return r.json();
}
export async function analyzePR(url,forest,fetcher=github){
  const {owner,repo,pr}=parsePR(url);
  const name=encodeURIComponent(owner)+'/'+encodeURIComponent(repo);
  const [p,d]=await Promise.all([fetcher('repos/'+name+'/pulls/'+pr),fetcher('repos/'+name+'/actions/runs?per_page=100')]);
  const runs=d.workflow_runs??[];
  const candidates=runs.filter(r=>r.event==='pull_request'&&(r.head_sha===p.head.sha||(r.pull_requests??[]).some(q=>q.number===pr&&q.head?.sha===p.head.sha)));
  const current=candidates.find(r=>r.name==='GirGit CI')??candidates[0]??null;
  const prior=runs.find(r=>r.event==='pull_request'&&r.name==='GirGit CI')??runs.find(r=>r.event==='pull_request');
  const workflow=current?.workflow_id??prior?.workflow_id;
  const at=current?.created_at??new Date().toISOString();
  const x=features(runs.filter(r=>r.workflow_id===workflow),at,'pull_request',p.head.ref);
  return {...score(forest,x),repo:owner+'/'+repo,pr,actual_ci:current?.conclusion??current?.status??null,run_url:current?.html_url??null,workflow:current?.name??prior?.name??null,changed_files:p.changed_files,prediction_as_of:at,advisory:true,history_limit:100};
}
