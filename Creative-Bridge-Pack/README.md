# Repository Creative Bridge Pack v0.2 — Windows setup
Companion to Repository Agent Workstation v0.1 (not a replacement). Keep the two packages outside all project repositories, under operator control. The existing v0.1 bridge remains responsible for Blender, Unity, and the dedicated stock ComfyUI image worker. This pack adds a second project-local MCP server and an application-specific operator handoff system. No downloads, application installs, licensing changes, arbitrary script execution, cloud communication or global MCP configuration changes are performed by setup.

## What connects
| Application | Connection | Implemented operations | Acceptance |
| --- | --- | --- | --- |
| Blender | v0.1 MCP; Blender Python/background worker and reviewed addon | Structured primitive asset export/inspection, preview queue | Previously actual Blender test; retest local Windows |
| Unity | v0.1 MCP and C# editor bridge | Verified FBX import/prefab/demo-scene handoff, editor review or configured batch | Previously queue tested; actual Unity Editor required |
| ComfyUI | v0.1 MCP and dedicated loopback instance | Approved stock image checkpoint, texture generation/status/collection | Previously mock GPU worker only |
| DaVinci Resolve Studio | New fixed Python worker using locally installed Resolve API (local external scripting) | Bound project status, optional media-pool import, manual editing/render handoff | Mock API only; verify installed version, edition and permissions |
| Houdini | Configured hython / HOM | Version probe and bounded box/sphere geometry export .bgeo.sc; advanced simulation handoff | Implemented; no actual Houdini license/runtime tested |
| MuJoCo | Bridge virtual environment with [pinned dependency](requirements-mujoco.txt) | Version, fixed bounded pendulum CSV and advanced simulation handoff | Real 100-step pendulum test passed with MuJoCo 4.2.0 |
| Cascadeur | Manual job handoff, documented in-app Python API for future review | Animation brief, approved file inputs, operator-produced outputs | No remote scripting adapter |
| Endorphin | Manual research handoff | Study, screenshot/notes by default; licensed exports only with operator confirmation | No code automation; learning edition motion export disabled |
| Isaac Lab / DeepMimic | Optional manual research handoff | Structured research requests; operator-run scripts/workflows | No training server |
| Animation Rigging, VFX Graph, PhysX, other Unity packages | Through Unity C# / project code | Codex writes reviewed game code, operator compiles/tests in Unity | Not separate MCP engines |

## 1. Choose directories (examples; use your actual paths)
The applications may be on completely different drives. No need to move them to the repository.
```text
%USERPROFILE%\Downloads\Studio-Workstation\Ai-Tools\Repository-Agent-Workstation\   # existing pack + .venv
%USERPROFILE%\Downloads\Studio-Workstation\Ai-Tools\Repository-Agent-Workstation\Creative-Bridge-Pack\  # this pack
D:\Games\MyGame\                                                 # one repository
C:\Program Files\Blender Foundation\...                          # arbitrary installed app
D:\Tools\ComfyUI\                                                # existing app
E:\Applications\...                                              # optional tools
```
Only the target repo receives project configuration, skills and generated outputs. A new repo receives its own configuration and unique ID; no shared job directory. Do not add application directories or other repositories as VS Code workspace roots. External application binaries and scripting modules are operator-configured dependencies, not general-purpose file access.

Before use, review source and unblock only your trusted PowerShell scripts if Windows marks them as downloaded. Do not weaken machine-wide security. If Group Policy blocks unsigned scripts, contact the administrator. You may invoke the Python module directly using the reviewed existing venv.

## 2. Ensure the existing workstation is installed
```powershell
$workstation=Join-Path $env:USERPROFILE "Downloads\Studio-Workstation\Ai-Tools\Repository-Agent-Workstation"
$repo="D:\Games\MyGame"
$pack=Join-Path $workstation "Creative-Bridge-Pack"
$py=Join-Path $workstation ".venv\Scripts\python.exe"
Test-Path $py
Test-Path $repo
```
If this is a freshly cloned repo and not configured, use the original initializer from the original package, in preview mode first:
```powershell
Set-Location $workstation
.\Initialize-Repository.ps1 -Repository $repo -Profile game
.\Initialize-Repository.ps1 -Repository $repo -Profile game -Apply
```
For full Blender/Unity/Comfy connectivity, use actual paths and options at initial setup (-Blender, -Unity, -UnityProject, -ComfyPort, -Checkpoint). If Unity's Assets and ProjectSettings are at Git root, use -UnityProject ".". Otherwise specify its repo-relative subfolder. Do not rerun initialization of a configured repo. Inspect .codex/bridge.local.json or consult original setup guide. The libraries and models are not installed by either initializer.

## 3. Configure the companion
```powershell
Set-Location $pack
if (!(Test-Path .\apps.local.json)) { Copy-Item .\apps.example.json .\apps.local.json }
code .\apps.local.json
```
Edit the copy using real existing paths. In JSON, forward slashes in Windows absolute paths are often easier than escaped backslashes. Example values:
- resolve.python_exe: compatible Python executable (installed Resolve version must support it).
- resolve.api_root: C:/ProgramData/Blackmagic Design/DaVinci Resolve/Support/Developer/Scripting (common location; verify Modules/DaVinciResolveScript.py and bundled README).
- resolve.script_lib: C:/Program Files/Blackmagic Design/DaVinci Resolve/fusionscript.dll (common location; verify).
- houdini.hython: absolute path to the installed Houdini bin/hython.exe. Enable only if installed and appropriately licensed.
- mujoco.python_exe: a dedicated interpreter with the official mujoco package installed. Enable only when installed.
- cascadeur, endorphin, isaaclab, deepmimic: optional install_directory is an operator note, not execution capability.
- enabled true authorizes this app's manual handoff and, where supported, its bounded direct operations, subject to independent feature flags.
- Endorphin licensed_export remains false unless you hold an appropriate production license with actually supported export. Never bypass licensing.

The template deliberately has blank API paths, disabled direct Resolve acknowledgement/import, and optional Houdini/MuJoCo disabled. You can install the companion and use manual handoffs before enabling any direct APIs. Preview:
```powershell
.\Configure-CreativeBridge.ps1 -Repository $repo -Workstation $workstation -AppsFile "$pack\apps.local.json"
```
If preview is correct:
```powershell
.\Configure-CreativeBridge.ps1 -Repository $repo -Workstation $workstation -AppsFile "$pack\apps.local.json" -Apply
```
Operator-only Python alternative, from pack folder:
```powershell
& $py -m creative_bridge.configure $repo --apps "$pack\apps.local.json"
& $py -m creative_bridge.configure $repo --apps "$pack\apps.local.json" --apply
```
Setup reads original project root and ID. It preserves existing TOML entries and appends one unique server stanza, backs up existing config, adds exact local ignore entries, copies four new skills without overwriting existing ones, and adds AGENTS.creative-bridge-review.md if absent. Review and merge necessary instructions into AGENTS.md manually. It will not alter existing core config or permissions. It refuses repeat installation; if interrupted, review backup/partial files before any retry. Do not delete policy blindly.
### Unified setup, updates and relocation

From the workstation directory, the following commands are alternatives to the
separate setup scripts above. Run each preview first. Repeat with `-Apply`
only after reviewing its output. Choose the command for the current state.

```powershell
Set-Location $workstation
$apps = Join-Path $pack "apps.local.json"

# Fresh project, or add the companion to an existing core installation
.\Initialize-Repository.ps1 -Repository $repo -Profile game -Creative -AppsFile $apps

# Existing companion, after editing the complete apps.local.json
.\Initialize-Repository.ps1 -Repository $repo -UpdateCreative -AppsFile $apps

# Moved project, before setup or updates
.\Initialize-Repository.ps1 -Repository $repo -Repair
```

Existing core settings are preserved. Setup without an apps file uses
apps.example.json, which enables manual handoffs only. Updates require an
explicit file and replace the entire app selection. Omitted apps are disabled.
The installer checks worker paths and Resolve binding fields. An enabled
Resolve entry without acknowledgement supports handoff only. Tool lists
reflect the configured workers and write permissions. Restart Codex after changes.

Repair validates both identities and rewrites only generated root fields.
Missing markers, ambiguous servers and conflicting IDs require manual review.
To undo an update or repair, stop the affected project session and restore
the files from the printed backup folder under .agent-runtime into .codex.
If core installation succeeded but companion setup failed, correct the cause
and retry -Creative with the existing core. Review any partial files first.

## 4. Test both MCP servers
```powershell
Set-Location $workstation
& $py tools\mcp_probe.py $repo
Set-Location $pack
.\Test-CreativeBridge.ps1 -Repository $repo -Workstation $workstation
.\Test-CreativeBridge.ps1 -Repository $repo -Workstation $workstation -Schema
code -n "$repo"
```
The probe verifies direct SDK handshake, project identity and advertised tools. Not an IDE permissions test or application test. Open single repo in VS Code; review local config, trust only approved repo, reload/new Codex session. Codex may also inherit global connectors: review and isolate those. Paste VS-CODE-AGENT-PROMPT.md into your agent. Use skills e.g. $creative-pipeline or $physical-simulation. Have it list tools and compare original project_info and creative_info IDs.

For live status checks from the pack directory, run
` .\Test-CreativeBridge.ps1 -Repository $repo -Workstation $workstation -CheckApps `.
This launches the configured workers and may check out a Houdini licence.
It reports disabled/manual routes separately and exits with an error for a
failed worker. It does not import media, generate assets or test the core
applications. A normal probe checks MCP connectivity only.

## 5. Existing direct integrations
Blender: original package includes installable Blender addon; use trusted install, save scene in repo before live preview, ask for approval; no arbitrary Blender Python via MCP. Asset export manifests are project-bound. Review them and import in Unity.
Unity: original Install-Unity-Bridge.ps1 preview then -Apply after verifying actual Unity project. Only reviewed Editor script installed; queue import via original MCP, approve in Tools > Repo Agent inside the correct project; compile/test game scripts yourself in correct editor. Unity Animation Rigging and Visual Effect Graph are engine packages, not standalone servers; install compatible versions in Package Manager only after review.
ComfyUI: original Start-Comfy-Worker.ps1 preview and -Apply with real absolute ComfyRoot and ComfyPython, configured unique port/checkpoint, local dedicated worker, no custom nodes. Confirm dedicated directories before setting dedicated_instance_ack in core bridge.local.json. Stock image checkpoint workflow only; Wan workflows need separate reviewed adaptation. Avoid overlapping intensive tasks on 16 GB VRAM. No unrelated shared Comfy queue access.

## 6. DaVinci Resolve
Resolve Studio is required for external local scripting in referenced Resolve manuals. If using Free or API unavailable, use manual handoff; do not enable network scripting or bypass license. In Studio, review Preferences > System > General > External Scripting Using > Local; do NOT choose Network. Create a dedicated disposable Resolve project, with media inside the repo; the database itself may remain in Resolve's separately managed location. Do not use current-project automation on unrelated material.
Populate python_exe, api_root and script_lib in your apps.local.json template, and open the intended test project. From pack:
```powershell
.\Get-ResolveIdentity.ps1 -Workstation $workstation -AppsFile "$pack\apps.local.json"
```
This is an operator-only diagnostic identifying the open project's stable UID. If missing, stop and use manual handoff; never fall back to name-only matching. In apps.local.json copy the verified values, set exact project_uid, ack_local_project true only after binding the isolated project, allow_import false. Preview and apply -UpdateCreative. Restart Codex and ask to call resolve_project_status. Verify it names only the intended project. Only then opt in to allow_import true and repeat the update. Then use an approved disposable clip. Import calls media-pool ImportMedia for local media into the current folder of the bound project. No project-list access, timeline creation, export, rendering, Fusion execution or global database mutation via this tool. If partial import/timeout, inspect Media Pool before trying another job; no automatic retries.
Handoff for timeline edits: queue job with existing media files and desired output .mp4/.mov; operator creates edits, exports fresh output to assigned out directory, reviews and completes receipt.

## 7. Houdini / MuJoCo
Houdini: configure absolute hython path, enabled true, allow_geometry false initially; check version with houdini_status. Hython may acquire a license. Confirm correct license and permissions, then allow_geometry true and request a fresh job with shape box/sphere and size 0.1–10. Outputs .bgeo.sc (native Houdini geometry, not directly a Unity FBX). No arbitrary Houdini scripts, cached scene execution or automatic VFX renders. For a fluid/fracture simulation, generate reviewed HOM/VEX project code and submit via manual handoff. Conversion/export to Unity is a reviewed separate step.
MuJoCo: set up separate trusted Python environment for experimentation; install official mujoco with operator-reviewed package/dependency commands, not global installs. Configure its exact interpreter and enabled true. Use mujoco_status, then mujoco_simulate_pendulum (10–2000 steps, +/-90 degrees). Outputs CSV angle/velocity/time. Not a full AI character trainer. More advanced model/Isaac Lab/DeepMimic scripts should be authored, version-pinned and reviewed for operator execution in isolated simulation environments.

## 8. Manual handoffs (all apps; particularly Cascadeur and Endorphin)
Example agent tool call:
```json
{"application":"cascadeur","job_id":"creature-walk-v1","description":"Review original quadruped rig and develop a 2-second walk cycle.","inputs":["Assets/Creature/rig.fbx"],"expected_outputs":[".fbx"]}
```
MCP creative_queue_handoff generates CreativeWorkspace/Jobs/cascadeur/creature-walk-v1/request.json and out/. The operator checks the brief, opens only the corresponding project and exports licensed outputs to out/. Cascadeur has documented in-app Python APIs, but direct automation is not implemented. Free plan may restrict supported export formats. Use a licensed export-capable edition where appropriate.
Endorphin Learning Edition: queue research notes and screenshots only; no commercial production or bypassing motion export restriction. No safe supported automation interface verified; never execute unverified installers.
When the operator has reviewed the exact inputs and output files:
```powershell
Set-Location $pack
.\Complete-Handoff.ps1 -Repository $repo -Workstation $workstation -Application cascadeur -JobId creature-walk-v1 -Notes "Reviewed and exported the approved animation."
```
Agent calls creative_job_status to verify receipt and output hashes. Authoritative metadata lives in .agent-runtime/creative/jobs; visible request is a copy. Direct app workers use the same unique output directory scheme. No arbitrary absolute inputs, no cross-repo outputs, no overwrite. A failed or incomplete job may leave partial files and no receipt; inspect before new ID.
For film or game workflow, let Codex generate project-specific source (review C#, Python, scene files, workflows), then execute through bounded tools or operator-run reviewed app steps. A queued job is not a completed output.

## 9. Security, reversal and acceptance
The companion preserves the original permission profile; never change it to full access just to make tool calls work. Logical path checks, client approval prompts, hash receipts and a fixed worker API are defense-in-depth, not OS isolation or authentication. Same-user application processes, add-ons, third-party packages, app databases and external tools may have wider access. Use separate standard OS accounts/VMs with only one repository mounted when confidentiality is required, restrict application access/credentials, keep package/config/runtime protected, and independently test all apps and inherited MCPs. Never trust a model-created or mutable receipt as proof of operator identity. Direct SDK calls bypass Codex approval UI. Resolve imports modify app DB outside the repo only after explicit exact-project binding. Hython may check out a license. Worker timeout kills the direct child, not necessarily its descendants; investigate application state, never auto-retry.
Disable companion by closing agent and workers then reviewing removal of just its server stanza from .codex/config.toml. Keep existing core config, reviewed assets, logs and skills. Backup can restore the pre-companion TOML only if no subsequent changes were made; otherwise perform a manual merge. Ignore local machine paths; don't commit .codex/creative-bridge.local.json or local backup. Review Git changes, licenses and large assets before any commit/push.
Acceptance steps: test disposable repo A and B, confirm native and both MCP servers deny cross-project access in both directions, confirm app executable rights, use actual app license/runtime checks, test one small approved job per app, inspect outputs and receipts. If boundary tests fail, do not use sensitive workspaces.

## References (verify actual installed versions)
- Codex project settings: https://developers.openai.com/codex/config-basic
- Codex MCP: https://developers.openai.com/codex/mcp
- Blackmagic Resolve 20 manual, System Preferences: https://documents.blackmagicdesign.com/UserManuals/DaVinci_Resolve_20_Reference_Manual.pdf (local external scripting Studio only); installed Developer/Scripting README for version-specific API. Public mirror for API method evidence: https://github.com/thatcherfreeman/resolve-scripts/blob/main/Documentation/scripting_documentation.txt
- Houdini HOM: https://www.sidefx.com/docs/houdini/hom/ ; hython/licensing: https://www.sidefx.com/docs/houdini/hom/commandline.html
- MuJoCo Python: https://mujoco.readthedocs.io/en/stable/python.html
- Cascadeur Python API: https://cascadeur.com/help/category/215 ; license plans: https://cascadeur.com/plans
- Endorphin Learning Edition historical release: https://www.cgw.com/Press-Center/News/2006/NaturalMotion-Releases-endorphin-2-72.aspx
