// Status-only adaptation of saadk408/davinci-resolve-lua-mcp v0.2.0 (MIT).
// Keep the upstream checkout unmodified. Never ship the editing server.
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '../davinci-resolve-lua-mcp');
const esbuild = require(path.join(root, 'node_modules/esbuild'));
const out = path.resolve(__dirname, '../integrations/resolve-status');
const read = file => fs.readFileSync(path.join(root,file),'utf8').replaceAll('\r\n','\n');
function splice(text, start, end, replacement) {
  const a = text.indexOf(start), b = text.indexOf(end,a+start.length);
  if (a < 0 || b < 0) throw Error('Unexpected upstream source at ' + start);
  return text.slice(0,a)+replacement+text.slice(b);
}
async function build() {
  let server = read('src/server.ts');
  server = splice(server, 'export const INSTRUCTIONS =', 'export type ToolResult =',
    "export const INSTRUCTIONS = 'Use resolve_status for connectivity only. Start CurseBreaker_Status from Workspace > Scripts in Resolve. Never edit projects.';\n\n");
  server = splice(server,'if (status.alive) {','return ok(out);','');
  server = splice(server,'// 2. run_lua','return server;','');
  server = server.replace(/'Reports whether the in-Resolve.*',/, "'Report the Resolve ping, product and version. No editing.',");
  if (server.split('server.registerTool(').length !== 2) throw Error('Unexpected tool count');
  let lua = read('bridge/resolve_mcp_bridge.lua');
  const windows=fs.readFileSync(path.join(out,'windows-status.lua'),'utf8');
  lua=lua.replace('-- Requests ----',windows+'\n-- Requests ----');
  if (!lua.includes('local function windows_status()')) throw Error('Missing Windows status hook');
  lua = splice(lua,'-- loadfile + call','-- The id is spliced',`-- Resolve's menu sandbox may omit io. Sample only the fixed ping flags.
local function load_request(path)
  local id = ""
  for i = 0,31 do
    id = id .. (file_exists(path .. ".bit" .. i) and "1" or "0")
  end
  if not file_exists(path) then return nil, "ping expired" end
  return {v=1,id=id,session="*",op="ping",ts=wall(),max_kb=64}
end

`);
  lua = splice(lua,'-- Running a chunk','-- Prefs:','');
  lua = splice(lua,'  elseif req.op == "stop" then','-- One new request','  end\n  return f, nil\nend\n\n');
  lua = lua.replace('run = true, ping = true, stop = true','ping = true')
    .replace('for i = 1, #DIAG_KEYS do set_pref(st, DIAG_KEYS[i], "") end','')
    .replace('runs the chunk a request carries','accepts only a status ping')
    .replace('make_env = make_env,','').replace('run_chunk = run_chunk,','');
  if (/\b(loadfile|loadstring|dofile)\s*\(/.test(lua)) throw Error('Unexpected Lua execution');
  fs.mkdirSync(out,{recursive:true});
  fs.writeFileSync(path.join(out,'CurseBreaker_Status.lua.in'),lua);
  fs.writeFileSync(path.join(out,'LICENSE'),read('LICENSE'));
  const dest=path.join(root,'server/status');
  fs.mkdirSync(dest,{recursive:true});
  fs.copyFileSync(path.join(out,'windows-ping.cjs'),path.join(dest,'windows-ping.cjs'));
  for (const file of fs.readdirSync(path.join(root,'src')).filter(f=>f.endsWith('.ts'))) {
    let source=file==='server.ts' ? server : read('src/'+file);
    if (file==='protocol.ts') {
      source=source.replace('async status(): Promise<BridgeStatus> {',`async status(): Promise<BridgeStatus> {
        if (process.platform==='win32' && path.basename(this.stateDir)==='cursebreaker-status') {
          const base = {lock:this.lock,state_dir:this.stateDir,alive:false};
          try {
            await this.ensureLock(2000);
            try {
              const file=path.join(process.env.APPDATA,'Blackmagic Design','DaVinci Resolve','Support','logs','ResolveDebug.txt');
              return {...base,...await require('./windows-ping.cjs').ping(this.stateDir,file)};
            } finally { this.releaseLockSync(); }
          } catch (e) {
            return {...base,reason:e.kind || 'bridge_error',detail:e.code || 'Windows status unavailable'};
          }
        }`);
      // Under the upstream per-server lock, publish the ready marker last.
      source=splice(source,'const id = randomUUID()', 'await retryTransient(() => this.fs.rename',`
    if (op !== 'ping') throw Error('Only status pings are supported');
    const id = BigInt('0x' + randomUUID().slice(0,8)).toString(2).padStart(32,'0');
    const body = 'ping';
    const flags = Array.from(id, (_,i) => this.requestPath + '.bit' + i);
    const clearFlags = () => Promise.all(flags.map(file => fsp.rm(file,{force:true})));
    await fsp.rm(this.requestPath,{force:true});
    await clearFlags();
    try {
      for (const [i,file] of flags.entries()) {
        if (id[i]==='1') await fsp.writeFile(file,'',{flag:'wx'});
      }
      await fsp.writeFile(this.tmpPath,body,{flag:'wx'});
      `);
      source=splice(source,'if (env.session !== session.session', "this.log.debug('response received'",
        'if (env.session !== session.session || env.op !== "ping" || env.id !== id) throw Error("Unexpected Resolve response");\n            ');
      source=source.replace('await fsp.unlink(this.tmpPath).catch', 'await clearFlags(); await fsp.unlink(this.tmpPath).catch')
        .replace('await retryTransient(() => this.fs.unlink(this.requestPath), { sleep: this.sleep });',
                 'await retryTransient(() => this.fs.unlink(this.requestPath), { sleep: this.sleep }); await clearFlags();')
        .replaceAll('resolve_mcp_bridge','CurseBreaker_Status')
      .replace(/'it may be running a long chunk:.*',/, "'Wait for the other status probe to finish, then retry in Codex.',")
      .replace(/'retry; if it repeats, the installed bridge script.*',/, "'Check that the installed CurseBreaker_Status script matches the workstation build. Restart Resolve and run it again.',");
    }
    if (file==='bridgeInstall.ts') source=source.replace(
      'auto-install is off (RLB_AUTO_INSTALL); copy the two Lua files by hand',
      'Codex status-only mode. Start CurseBreaker_Status in Resolve under Workspace > Scripts.');
    if (file==='index.ts') source=source.replace('void main();',"process.env.RLB_AUTO_INSTALL='false'; void main();");
    const js=esbuild.transformSync(source,{loader:'ts',format:'cjs',target:'node26'});
    fs.writeFileSync(path.join(dest,file.replace(/\.ts$/,'.js')),js.code);
  }
}
build().catch(error=>{console.error(error);process.exitCode=1});
