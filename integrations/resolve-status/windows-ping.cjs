// Only read bytes appended during this request. Never log or return raw log data.
const fs = require('node:fs/promises');
const path = require('node:path');
const {randomBytes} = require('node:crypto');
const {setTimeout: pause} = require('node:timers/promises');

async function ping(stateDir, logPath, timeout = 5000) {
  const start = Date.now();
  const id = [...randomBytes(8)].map(n => n.toString(2).padStart(8,'0')).join('');
  const marker = path.join(stateDir,'cb-status.ready');
  const flags = Array.from(id, (_,i) => marker+'.bit'+i);
  const response = new RegExp('CB_STATUS_V1 '+id+' ([A-Za-z0-9._-]{1,64}) ([A-Za-z0-9._-]{1,64}) (\\d+) (print|once) END');
  const file = await fs.open(logPath,'r');
  const started = [];
  let published = false;
  try {
    const {size:offset} = await file.stat();
    for (const p of [marker,...flags]) await fs.rm(p,{force:true});
    for (const [i,p] of flags.entries()) {
      if (id[i]==='1') {
        await fs.writeFile(p,'',{flag:'wx'});
        started.push(p);
      }
    }
    await fs.writeFile(marker,'',{flag:'wx'});
    published = true;
    while (Date.now()-start < timeout) {
      await pause(60);
      const size = (await file.stat()).size;
      if (size <= offset) continue;
      const buf = Buffer.alloc(Math.min(16384,size-offset));
      const {bytesRead} = await file.read(buf,0,buf.length,size-buf.length);
      const match = response.exec(buf.toString('utf8',0,bytesRead));
      if (!match) continue;
      const [,product,version,pid,mode] = match;
      return {alive:true, ping_ms:Date.now()-start,
        ping:{product:product.replaceAll('_',' '),version,pid:Number(pid),mode}};
    }
    return {alive:false,reason:'no_reply'};
  } finally {
    await file.close();
    if (published) await fs.rm(marker,{force:true});
    await Promise.all(started.map(p=>fs.rm(p,{force:true})));
  }
}
module.exports = {ping};
