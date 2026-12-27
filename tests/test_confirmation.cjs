const fs = require('node:fs');
const vm = require('node:vm');
const { test } = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname,'../site/publishing-status/index.html'),'utf8').match(/<script>([\s\S]*?)<\/script>/)[1].replace('sync();check();setInterval(()=>{if(!document.hidden)check();},240000);','sync();');
function setup(storage=new Map()){
  const nodes={};let sha='release-one', state='verified', receipt=sha, fail=false, opens=0;
  const document={getElementById(id){return nodes[id]??={dataset:{},checked:false,disabled:false,textContent:'',hidden:false,href:'https://editor.invalid',events:{},replaceChildren(){},append(){},addEventListener(name,cb){this.events[name]=cb;}}},createElement(){return {}}};
  const fetch=async (url)=>{
    if(fail)throw Error('network unavailable');
    let data;
    if(url.includes('branches/main'))data={commit:{sha}};
    else if(url.includes('actions/workflows'))data={workflow_runs:state==='waiting'?[]:[{head_sha:sha,status:state==='publishing'?'in_progress':'completed',conclusion:state==='failed'?'failure':'success',display_title:'Website publishing',updated_at:'2026-12-27'}]};
    else data={sha:receipt};
    return {ok:true,json:async()=>data};
  };
  const localStorage={getItem:k=>storage.get(k)??null,setItem:(k,v)=>storage.set(k,v),removeItem:k=>storage.delete(k)};
  const ctx=vm.createContext({document,fetch,localStorage,window:{open(){opens++;},addEventListener(){}},AbortSignal,Date,encodeURIComponent,setInterval(){}});
  vm.runInContext(source,ctx);
  const get=id=>document.getElementById(id);
  return {get,storage,check:()=>vm.runInContext('check()',ctx),finish:()=>vm.runInContext('check({finish:true})',ctx),start:()=>get('start').events.click(),cancel:()=>get('cancel').events.click(),review:()=>{get('review').checked=true;get('review').events.change();},change(s,st='verified',r=s){sha=s;state=st;receipt=r;},offline(){fail=true},opens:()=>opens};
}
test('cannot finish without verification and explicit review',async()=>{
  const a=setup();assert.equal(a.get('finish').disabled,true);
  a.change('release-one','publishing');await a.check();
  assert.equal(a.get('review').disabled,true);
  a.change('release-one');await a.check();
  assert.equal(a.get('review').disabled,false);assert.equal(a.get('finish').disabled,true);
  a.review();await a.finish();assert.match(a.get('completion').textContent,/Update complete/);
  assert.equal(JSON.parse(a.storage.get('dcm-publishing-v2:confirmation')).sha,'release-one');
});
test('start session must detect new save before allowing confirmation',async()=>{
  const a=setup();await a.check();a.start();assert.equal(a.opens(),1);await a.check();
  assert.equal(a.get('review').disabled,true);assert.match(a.get('completion').textContent,/No new save/);
  a.change('release-two','waiting');await a.check();assert.equal(a.get('finish').disabled,true);
  a.change('release-two');await a.check();a.review();await a.finish();
  assert.match(a.get('completion').textContent,/Update complete/);assert.equal(a.storage.has('dcm-publishing-v2:session'),false);
});
test('confirmation persists on reload and newer update invalidates it',async()=>{
  const a=setup();await a.check();a.review();await a.finish();
  const b=setup(a.storage);await b.check();assert.match(b.get('completion').textContent,/Update complete/);
  b.change('release-two');await b.check();assert.doesNotMatch(b.get('completion').textContent,/Update complete/);
  assert.equal(b.get('finish').disabled,true);
});
test('new save between review and finish requires new review',async()=>{
  const a=setup();await a.check();a.review();a.change('release-two');await a.finish();
  assert.equal(a.storage.has('dcm-publishing-v2:confirmation'),false);
  assert.equal(a.get('review').checked,false);assert.equal(a.get('finish').disabled,true);
});
test('failed, stale and unavailable publishing remain unconfirmed',async()=>{
  const a=setup();a.change('release-one','failed');await a.check();assert.match(a.get('state').textContent,/not confirmed/);assert.equal(a.get('review').disabled,true);
  a.change('release-one','verified','old');await a.check();assert.equal(a.get('review').disabled,true);
  a.offline();await a.check();assert.equal(a.get('review').disabled,true);
});
test('ending a session without saving does not create confirmation',async()=>{
  const a=setup();await a.check();a.start();a.cancel();assert.equal(a.storage.has('dcm-publishing-v2:session'),false);
  assert.equal(a.storage.has('dcm-publishing-v2:confirmation'),false);assert.equal(a.get('finish').disabled,true);
});
