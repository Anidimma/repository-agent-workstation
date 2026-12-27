# Resolve status for CurseBreaker

The local Lua MCP copy is maintained by Divinity ([@Anidimma](https://github.com/Anidimma)). The submodule tracks the [workstation fork](https://github.com/Anidimma/davinci-resolve-lua-mcp). The original upstream revision is recorded below.

Inspected [saadk408/davinci-resolve-lua-mcp at a10acbc](https://github.com/saadk408/davinci-resolve-lua-mcp/tree/a10acbc33b5fc3976832d575425c7b35ae1432af), version 0.2.0 (MIT). The Windows port is experimental. The installed version of Resolve is 21.2.2.9. Upstream documents 21.1.

## How a status call works

1. CurseBreaker launches the local Node entry point in `davinci-resolve-lua-mcp/server/status/index.js` over stdio. Only `resolve_status` is registered. The server skips automatic script installation.
2. Open a project and choose **Workspace → Scripts → CurseBreaker_Status** before each check on Windows. Look in Utility if grouped. After a server update, reload the CurseBreaker VS Code window before the first check.
3. Ask Codex to call `resolve_status` once, or use the probe below. Each consumes one activation when the result shows `mode: once`.
4. On this Windows installation the menu host exposes in-memory preferences but lacks SavePrefs and Lua file I/O. The dedicated Windows server uses a random 64-bit ID encoded as empty marker files under `%USERPROFILE%\.davinci-resolve-lua-mcp\cursebreaker-status`. Lua checks only their existence and queries Resolve's product, version and PID.
5. The server checks up to 16 KiB of newly appended text in the local Resolve Support logs file `ResolveDebug.txt` for a matching CB_STATUS_V1 reply. It discards unrelated lines. Normal output is muted on the tested host. A deliberate labelled Lua error delivers the one-shot reply and ends the script. This diagnostic appears as ERROR even on a successful ping. The ID correlates replies but does not authenticate them or establish the open project.

## Scope and maintenance

Upstream [server.ts](../davinci-resolve-lua-mcp/src/server.ts) registers 15 tools including arbitrary Lua, opening projects, marker changes and renders. [main.ts](../davinci-resolve-lua-mcp/src/main.ts) normally installs two scripts. The diagnostic script can change a project. Neither the original server nor the diagnostic script is enabled here.

[The build adapter](../tools/build-resolve-status.cjs) removes the extra tools, the executable request loader and the additional status snippet. The upstream source is unchanged. Keep the checkout and its locked Node dependencies in this workstation. Rebuilding requires review of any changed source before replacing the generated server or installed script. The Lua template needs its state directory stamped before installation. Do not copy the unexpanded template into Resolve.

## Verification

From the workstation folder in PowerShell

```powershell
. .\Set-CurseBreakerPaths.ps1
& $bridgePython "$workstation\tools\probe_resolve_status.py"
```

Exit 0 means a live reply. Exit 2 means the MCP server answered but Resolve did not. For `no_reply`, click the menu entry once and try one call. For `prefs_missing` on Windows, check for a stale Node process or build and verify the configured state folder ends in `cursebreaker-status`. Restart the Codex window. The older Fusion preferences transport remains available outside this Windows configuration.

Run `node tests/windows-ping.cjs` for the Windows transport and `node tests/resolve-status.cjs` for simulated preferences. Neither test launches Resolve.

## Separate media test

The manual MediaTest script is independent of the MCP status call. It creates a new bin, timeline and render job only in `CurseBreaker_MCP_Test`. It changes render settings and selects the new timeline. Keep it out of production projects.

The source generator uses Pillow and imageio-ffmpeg installed under `.venv/resolve-proof-libs`. Run `tools/create_resolve_media.py` with the workstation Python to create the original video, audio, still and preview in an empty Resolve-Test folder. Before installing the MediaTest template replace `@@MEDIA@@` with the absolute output folder using forward slashes and `@@RUN@@` with a fresh eight-digit hexadecimal ID. Validate the completed render using `tools/check_resolve_render.py <id>`. Outputs are excluded from Git.

The Python Resolve worker in Creative Bridge is a separate integration. It remains in manual handoff mode unless explicitly bound to an approved project.
