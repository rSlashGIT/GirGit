chrome.runtime.onMessage.addListener((msg,sender,respond)=>{
  if(msg.type!=='girgit-check')return;
  const url=sender.tab?.url||msg.url||'';
  const m=url.match(/^https:\/\/github\.com\/([\w.-]+)\/([\w.-]+)\/pull\/(\d+)(?:[/?#]|$)/);
  if(!m){respond({error:'Open a GitHub pull request first.'});return;}
  fetch('https://girgit.22ai.in/api/pr/'+encodeURIComponent(m[1])+'/'+encodeURIComponent(m[2])+'/'+m[3],{cache:'no-store'}).then(async r=>{const x=await r.json();respond(r.ok?x:{error:x.detail||'Analysis unavailable'});}).catch(()=>respond({error:'GirGit backend is unreachable.'}));return true;
});
