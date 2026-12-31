# Repository Agent Workstation v0.1
**Codex inside VS Code is the agent.** The workstation adds project-local instructions, skills, a scoped MCP tool registry and a small Python bridge. It does not run another LLM or replace Codex. This is a functional, intentionally bounded MVP, not a fully certified production isolation product.

## Start here
1. Read [Windows installation guide](docs/SETUP.md) and [security boundaries](docs/SECURITY.md).
2. Extract this package to a trusted directory **outside** every working repository. Review code before installing dependencies.
3. Sign in to the official Codex extension using your ChatGPT account. Review its current permission settings.
4. Run `Install-Bridge.ps1` without flags to review, then `-Apply` only after approval. Initialize each repo separately.
5. Verify MCP discovery and strict isolation using the guide. Connect Blender, Unity and ComfyUI independently.
6. Chat in the Codex panel of the one authorized VS Code folder. The terminal is for setup, review and troubleshooting—not everyday prompting.

## Included
- Seven profiles include 101 individual skills, Markdown context templates, project-scoped generated TOML and tool allowlists. All profiles receive [workstation knowledge](skills/workstation-knowledge/INDEX.md).
- Working MCP stdio protocol, bounded Blender creation/export/inspection, manual live preview queue (headless operator tested), verified FBX handoff, Unity Editor extension, dedicated ComfyUI stock-node broker.
- An original watchtower example, architecture diagrams, source, scripts, tests, and recorded validation.
- No auto-install of system apps, no global Codex changes, no cloud API keys or local LLM.

## Documentation
[Architecture](docs/ARCHITECTURE.md) · [Integration matrix](docs/INTEGRATIONS.md) · [Setup](docs/SETUP.md) · [Security](docs/SECURITY.md) · [Skills](docs/SKILLS.md) · [Resources](docs/RESOURCES.md) · [Roadmap](docs/ROADMAP.md) · [Validation](docs/VALIDATION.md) · [Developer guide](docs/DEVELOPER.md) · [Sources](docs/SOURCES.md)

## Important status
Actual Linux-container MCP + Blender exports and add-on operator passed. The Blender GUI review dialog still needs a local check. The Unity Editor, real ComfyUI generation, Windows PowerShell execution, signed-in VS Code activation and full cross-repo OS isolation have **not** passed live tests here. Run acceptance tests before relying on them. Strict project permissions are version-dependent; no broad permission fallback is included. The local bridge is not an OS sandbox.
# Repair repository paths and Windows sandbox startup

From the workstation folder, preview all installed bridge roots, apply the
repair, then verify that the probe reports the intended root.

```powershell
$repo = [IO.Path]::GetFullPath((Join-Path (Get-Location).Path '..\..\Built\Games\CurseBreaker'))
.\Initialize-Repository.ps1 -Repository $repo -Repair
.\Initialize-Repository.ps1 -Repository $repo -Repair -Apply
.\.venv\Scripts\python.exe tools\mcp_probe.py $repo
```

Repair requires the existing generated marker and TOML configuration.
On Windows, repair also detects a generated profile that denies root reads.
Applying the repair grants filesystem root read access for elevated sandbox
startup. This allows broader reads outside the workspace while retaining
specific denials, write restrictions and network settings.
It updates the core and any installed Creative Bridge markers and MCP roots. It preserves the project
ID, capabilities and permissions. Independent copies that need their own
identity should use fresh initialization in a clean project. Review any
custom absolute paths separately. Restart the project's Codex session after
repair. To undo, copy all original files from the printed
`.agent-runtime/repair-*` backup directory into the project's `.codex` folder.

In this workstation's Codex chat, use `/inspect` for a read-only overview
of the workspace, `/inspect bridge` to explore a directory in depth, or
`/inspect How does the initializer choose capabilities?` to investigate a
question. No error is required. External files require explicit permission.

Send `/repair <issue>`
or its alias `/fix <issue>` for a fix, `/configure` to check and correct authorized settings, or `/trace <issue>` for a repository and web investigation.
These are AGENTS.md instructions. If the UI intercepts slash commands,
send them as ordinary text prefixed with “Please run”.

## Creative Bridge

The optional [Resolve status adapter](docs/RESOLVE-STATUS.md) uses a pinned
Git submodule. From the workstation root, run these commands to build and test it.

```powershell
git submodule update --init --recursive
npm.cmd --prefix davinci-resolve-lua-mcp ci --ignore-scripts
node tools/build-resolve-status.cjs
node tests/resolve-status.cjs
```

See [setup and recovery](Creative-Bridge-Pack-Setup.md) for unified installation,
application checks and safe updates. Use `-Creative` for setup, `-UpdateCreative`
with an explicit apps file for changes, and `-Repair` for relocation.


### Studio AI subprocess compatibility

Application workers receive closed standard input so a Blender subprocess cannot block on the MCP transport. The export worker explicitly saves uncompressed .blend assets to preserve the BLENDER file signature expected by the verifier. This can increase file size. Run the repository tests with Blender on the test process PATH to exercise real export, inspection and the mock Unity handoff.

Blender MCP returns an absolutePath for each saved file under Assets/Generated/<asset_id>/. The on-disk manifest keeps portable relative paths.

## Provisioning verification

The core initializer now generates COMMANDS.md when absent and checks bridge root identity, MCP registration, selected skills and guidance before writing .agent-runtime/provisioning.json. Existing policies are retained. This is a structural certificate. Use tools/mcp_probe.py to validate project_info and test each required application separately. Preview -Repair first and apply only after review.
