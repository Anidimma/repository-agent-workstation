# Resolve status for CurseBreaker

Inspected [saadk408/davinci-resolve-lua-mcp at a10acbc](https://github.com/saadk408/davinci-resolve-lua-mcp/tree/a10acbc33b5fc3976832d575425c7b35ae1432af), version 0.2.0 (MIT). The Windows port is experimental. The installed version of Resolve is 21.2.2.9. Upstream documents 21.1.

## How a status call works

1. CurseBreaker launches the local Node entry point in `davinci-resolve-lua-mcp/server/status/index.js` over stdio. Only `resolve_status` is registered. The server skips automatic script installation.
2. The operator starts **Workspace → Scripts → CurseBreaker_Status** once per Resolve session. The script lives in the per-user Fusion Scripts Utility folder. Restart Resolve if the menu was already loaded.
3. The script saves session metadata through Fusion preferences. The server looks under the Resolve Support Fusion Profiles directory for a profile containing `Fusion.prefs`.
4. Under the server lock, Node encodes a 32-bit request ID using the presence of empty files named `next.lua.bit0` through `next.lua.bit31` in the dedicated state directory. It publishes `next.lua` last as a ready marker. Lua checks only file existence with `bmd.fileexists`. No file contents are read or executed. Fusion saves the response through its preferences API. Node checks the ID, operation and session and clears the markers. The ID correlates replies and does not authenticate them.
5. A live response includes the Resolve product, version and session information. It does not establish which project is open. Do not use it as evidence of project identity.

## Scope and maintenance

Upstream [server.ts](../davinci-resolve-lua-mcp/src/server.ts) registers 15 tools including arbitrary Lua, opening projects, marker changes and renders. [main.ts](../davinci-resolve-lua-mcp/src/main.ts) normally installs two scripts. The diagnostic script can change a project. Neither the original server nor the diagnostic script is enabled here.

[The build adapter](../tools/build-resolve-status.cjs) removes the extra tools, the executable request loader and the additional status snippet. The upstream source is unchanged. Keep the checkout and its locked Node dependencies in this workstation. Rebuilding requires review of any changed source before replacing the generated server or installed script. The Lua template needs its state directory stamped before installation. Do not copy the unexpanded template into Resolve.

## Verification

From the workstation folder in PowerShell

```powershell
. .\Set-CurseBreakerPaths.ps1
& $bridgePython "$workstation\tools\probe_resolve_status.py"
```

Exit 0 means a live reply. Exit 2 means the MCP server answered but Resolve did not. For `prefs_missing`, open a scratch project, start the script and check the Fusion profile directory. For `never_started`, run the script from the menu. For `no_reply`, reload the Codex window to restart Node, then verify the running session, file existence checks and preference saving. Quit Resolve to stop the script. Avoid concurrent copies of the Lua bridge because they share preference keys.

Run `node tests/resolve-status.cjs` to exercise the generated server against simulated preferences. This check does not launch Resolve or execute Lua.

The Python Resolve worker in Creative Bridge is a separate integration. It remains in manual handoff mode unless explicitly bound to an approved project.
