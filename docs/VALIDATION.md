# Validation report — 25 December 2026
## Result
15 of 15 automated tests passed (10.086 s). An additional actual Blender add-on register/unregister and preview operator test passed in headless Blender. Actual watchtower exported through MCP (2.54 s) and reopened; all 3 asset hashes verified. Proof of concept is partial: the Unity bridge is source plus verified queue/handoff, not a running Unity import here; Comfy broker is transport-tested against a mock worker, not an actual GPU generation.

## Environment
Linux container, Python 3.12.16, Blender 4.3.2, MCP SDK 1.29.0, Codex CLI 0.172.0-alpha.2. No Windows PowerShell, Unity Editor or running ComfyUI installation available. Codex sign-in and extension UI not tested. No changes made to user's Windows machine or global Codex config. No local LLM loaded.

## Automated test coverage
| Test | Evidence |
|---|---|
| Profile/skill format | 100 distinct SKILL.md; software 39 / game 91, profile subset |
| Config syntax and scope | TOML parses, root/ID, approved tool allowlist, prompt mode, no network |
| Dry run / existing config | no path writes on dry-run; existing config refused |
| Cross-repo read / traversal / secret files | relative/absolute sibling and sensitive file rejected |
| Symlink / hardlink | rejects alias to sibling data (Linux tested, Windows junction code not live-tested) |
| Root marker mismatch | copied config from another root rejected |
| Disabled capability | software profile cannot call Blender/Comfy |
| Scene contract | reject unsafe IDs, invalid geometry, extra fields, out-of-range values |
| Live queue | pending job, foreign/invalid IDs refused |
| Comfy graph/history | mock server; reject model/size/steps, bound job/output, reject non-PNG, collect valid synthetic PNG, scoped cancellation, no interrupt |
| Comfy dedicated acknowledgement | fail closed without acknowledgement |
| Real MCP discovery and denial | stdio SDK handshake & actual tools list, read project, reject sibling |
| Real Blender MCP export & inspect | actual executable created cube .blend/.fbx/.glb, headers & reopened mesh verified; duplicate ID rejected; 2.23s |
| Unity handoff | actual Blender FBX, mock Unity project directory, queue job verified, altered FBX refused; no Unity running |
| Add-on ZIP & C# source | ZIP integrity, expected script declarations; not C# compilation |

## Actual example
The watchtower is an original simple primitive scene with 11 reopened mesh objects. Exported via actual MCP call, then reopened by Blender using fixed inspection worker. File sizes: 728,972 bytes BLEND, 56,012 bytes FBX, 32,492 bytes GLB. All files match manifest SHA-256. Included in examples/actual-blender-export. The manifest is bound to a disposable project ID and original asset-relative paths; re-generate in the target repo. No visual rendering or gameplay validation claimed.
Additional live-preview test: unpacked installable ZIP, registered Python operators, saved test file in disposable repo, invoked approved preview operator headlessly, confirmed additional cube and applied_unsaved receipt, unregistered. Actual GUI review dialog needs operator verification.

## Unresolved acceptance gates
- CLI named filesystem profile launched but nested bwrap failed to create NETLINK_ROUTE socket (Operation not permitted). Native read/write denial is **NOT VERIFIED**. The bridge-level checks are verified; OS separation, no inherited connectors, Windows ACLs and actual VS Code tool/approval enforcement must be tested on the real PC. No claim that sibling files are inaccessible under the same OS identity.
- PowerShell scripts reviewed but not executed in Windows. Windows-specific paths/junctions and application version compatibility need acceptance.
- Unity C# source not compiled or executed; actual scene/prefab/metadata, gameplay, batch flow and logs must be tested.
- Real Comfy model discovery, GPU queues, worker launch, generation and visual texture check unverified; mock success is not AI output. PNG header/dimensions and hashes checked; no full decoder or image content validation.
- No performance benchmarks for Windows, Unity or GPU; current timings are CPU-side Blender export and tests. No production-grade process termination, audit integrity, RAG or generalized arbitrary application tools. Application bridges require restricted OS execution to close trust boundary. Review full setup and security docs before use.
- SDK emitted a nonfatal Pydantic settings unresolved annotation warning in actual MCP tests. Tests completed; dependency pin/revalidation recommended for production.

## Reproduction
From package root: `python -m unittest discover -s tests -v` (venv interpreter with SDK; real Blender on PATH). See docs/evidence for captured logs. Test named sandbox with tools/probe_permissions.py as described in installation guide. User should perform actual Unity and Comfy acceptance and verify the Codex approval UI.
