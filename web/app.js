import {analyzePR} from './risk.mjs';
const $=x=>document.getElementById(x);const e=(t,x,c)=>{const n=document.createElement(t);n.textContent=x;if(c)n.className=c;return n};
async function get(name){const r=await fetch('./'+name,{cache:'no-store'});if(!r.ok)throw Error('Cannot load '+name);return r.json()}
function stage(parent,label,value){const div=e('div','','stage');div.append(e('span',label),e('b',String(value)));parent.append(div)}
function link(parent,label,url){if(!url)return;const a=e('a',label);a.href=url;a.target='_blank';a.rel='noopener noreferrer';parent.append(a)}
let model;
async function init(){
  const [d,r,f]=await Promise.all([get('card.json'),get('release.json'),get('forest.json')]);model=f;
  $('model-state').textContent='Random Forest · '+d.version;
  stage($('release'),'Build source',r.source);stage($('release'),'Commit',r.commit.slice(0,12));stage($('release'),'Branch',r.branch);link($('release'),'Open build run ↗',r.run_url);
  for(const [k,v] of [['Real build runs',d.raw_runs],['Labelled rows',d.rows],['Test ROC-AUC',d.metrics.roc_auc.toFixed(3)],['Failure recall',Math.round(d.metrics.recall*100)+'%']]){const a=e('div','','metric');a.append(e('span',k),e('strong',String(v)));$('metrics').append(a)}
  for(const [k,v] of Object.entries({'Train / validation / test':d.train+' / '+d.validation+' / '+d.test,'Accuracy':(d.metrics.accuracy*100).toFixed(1)+'%','Failure precision':(d.metrics.precision*100).toFixed(1)+'%','Average precision':d.metrics.pr_auc.toFixed(3),'MLflow run ID':d.mlflow_run,'Model version':d.version}))stage($('model'),k,v);
  for(const [k,v] of [['Feature branches','Isolated changes'],['Pull requests','Code + ML tests'],['Elevated / unknown risk','Extra regression tests'],['Reviewed main merge','Cloud release'],['Evidence','GitHub Actions']])stage($('pipeline'),k,v);
  stage($('cart'),'3 items × ₹10','₹'+r.cart_total);stage($('cart'),'₹100 less 10%','₹'+r.discount); stage($('cart'),'₹200 less 15%','₹'+r.bulk_discount);
}
async function analyze(ev){ev.preventDefault();$('result').replaceChildren(e('p','Reading public GitHub history…'));try{if(!model)throw Error('Model is not ready');const d=await analyzePR($('url').value.trim(),model);const a=e('div','','result');a.append(e('div',d.risk===null?'Insufficient history':Math.round(d.risk*100)+'% · '+d.band,'risk'),e('p',d.extra_tests?'Mandatory + extra tests recommended.':'Mandatory tests recommended.'));stage(a,'Previous completed runs',d.features.prior_runs);stage(a,'Historical failure rate',Math.round(d.features.failure_rate*100)+'%');stage(a,'Actual CI outcome (separate)',d.actual_ci||'Not yet available');stage(a,'Files changed (context only)',d.changed_files??'Unknown');stage(a,'Model version',d.model_version);link(a,'Open actual GitHub run ↗',d.run_url);$('result').replaceChildren(a)}catch(err){$('result').replaceChildren(e('p',err.message,'bad'))}}
$('form').onsubmit=analyze;init().catch(err=>$('model-state').textContent=err.message);
