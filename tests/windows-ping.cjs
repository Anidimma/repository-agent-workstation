const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {ping} = require('../integrations/resolve-status/windows-ping.cjs');

async function test() {
  const dir=fs.mkdtempSync(path.join(__dirname,'status-'));
  const log=path.join(dir,'test.log');
  const marker=path.join(dir,'cb-status.ready');
  const response = id => 'CB_STATUS_V1 '+id+' DaVinci_Resolve 21.2.2 123 once END\r\n';
  let timer;
  try {
    fs.writeFileSync(log,response('0'.repeat(64)));
    assert.equal((await ping(dir,log,160)).alive,false);
    timer=setInterval(()=>{
      if (!fs.existsSync(marker)) return;
      const bits=Array.from({length:64},(_,i)=>Number(fs.existsSync(marker+'.bit'+i))).join('');
      fs.appendFileSync(log,'unrelated data\n'+response('1'.repeat(64))+response(bits));
      clearInterval(timer);
    },10);
    const result=await ping(dir,log,1500);
    assert.deepEqual(result.ping,{product:'DaVinci Resolve',version:'21.2.2',pid:123,mode:'once'});
    assert.equal((await ping(dir,log,160)).alive,false);
    assert.deepEqual(fs.readdirSync(dir),['test.log']);
    console.log('PASS: fresh reply, stale response rejection, cleanup');
  } finally {
    clearInterval(timer);
    fs.rmSync(dir,{recursive:true,force:true});
  }
}
test().catch(e=>{console.error(e);process.exitCode=1});
