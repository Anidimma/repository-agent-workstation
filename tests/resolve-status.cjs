// Run with node tests/resolve-status.cjs after building the status adapter.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {BridgeClient} = require('../davinci-resolve-lua-mcp/server/status/protocol.js');
const hex = value => Buffer.from(JSON.stringify(value)).toString('hex');

async function test() {
  const stateDir = fs.mkdtempSync(path.join(__dirname, 'resolve-test-'));
  const prefsDir = path.join(stateDir, 'Profiles');
  const prefs = path.join(prefsDir, 'Default', 'Fusion.prefs');
  const client = new BridgeClient({stateDir, prefsDir, maxResponseKb:64, pingTimeoutMs:1000});
  const session = {session:'test-session', state:'running', state_dir:stateDir};
  const initial = 'RLBSession = "' + hex(session) + '"\r\n';
  let timer;
  try {
    assert.equal((await client.status()).reason,'prefs_missing');
    fs.mkdirSync(path.dirname(prefs),{recursive:true});
    fs.writeFileSync(prefs,initial);
    // Simulate the two host facilities: bmd.fileexists and Fusion:SavePrefs.
    let previous;
    timer = setInterval(()=>{
      if (!fs.existsSync(client.requestPath)) return;
      const id = Array.from({length:32},(_,i)=>Number(fs.existsSync(client.requestPath+'.bit'+i))).join('');
      if (id===previous) return;
      previous=id;
      const reply={id,v:1,session:session.session,op:'ping',ok:true,bridge:'fixture',result:{product:'fixture'}};
      fs.writeFileSync(prefs,initial+'RLBResp = "'+id+':'+hex(reply)+'"\r\n');
    },10);
    for (let i=0;i<2;i++) {
      const result=await client.status();
      assert.equal(result.alive,true,JSON.stringify(result));
      assert.equal(result.ping.product,'fixture');
      assert(!fs.readdirSync(stateDir).some(name=>name.startsWith('next.lua')));
    }
    clearInterval(timer);
    assert.equal((await client.status()).reason,'no_reply');
    assert(!fs.readdirSync(stateDir).some(name=>name.startsWith('next.lua')));
    console.log('PASS missing preferences, two ping replies, timeout and marker cleanup');
  } finally {
    clearInterval(timer);
    fs.rmSync(stateDir,{recursive:true,force:true});
  }
}
test().catch(err=>{console.error(err);process.exitCode=1});
