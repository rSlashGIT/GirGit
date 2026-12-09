import {analyzePR} from './risk.mjs';
let model;
chrome.runtime.onMessage.addListener((msg,sender,respond)=>{
  if(sender.id!==chrome.runtime.id||msg.type!=='girgit-check')return;
  const url=sender.tab?.url||msg.url||'';
  (async()=>{
    model??=await (await fetch(chrome.runtime.getURL('forest.json'))).json();
    return analyzePR(url,model);
  })().then(respond).catch(e=>respond({error:e.message}));
  return true;
});
