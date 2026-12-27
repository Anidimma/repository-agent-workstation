# Creative Bridge Pack v0.2 validation — 26 December 2026

## Result
18 automated tests executed: 17 passed, 1 skipped (real MuJoCo runtime not present). No failures. An additional compatibility smoke test used the unmodified saved Repository Agent Workstation v0.1 initializer, installed the companion in a disposable game repository, and connected both MCP servers using real SDK stdio sessions. Both servers returned the same unique project ID. No application installers were executed on the user's Windows computer.

## Functional evidence
- Dry-run preview leaves configuration unchanged; -Apply appends only a new MCP stanza, preserves original keys and original server, creates original TOML backup, ignore entries, additional local app configuration and four reviewable skills.
- Repeat initialization refused; pre-existing skill preserved. A copied/mismatched project marker is denied.
- New nine-tool MCP server advertised over actual stdio: creative_info, creative_queue_handoff, creative_job_status, resolve_project_status, resolve_import_media, houdini_status, houdini_create_geometry, mujoco_status, mujoco_simulate_pendulum.
- Handoff created fresh per-app folder, inputs hashed, approval/completion operator command produces output hashes. Changed output rejected. Modified visible job request does not replace authoritative protected runtime request. Missing expected file types rejected.
- Cross-repo traversal, absolute paths, sensitive config paths, symlink and hardlink tested on Linux and rejected. Duplicate job ID and malformed ID rejected. Disabled application denied. Endorphin Learning Edition mode rejects motion exports.
- Resolve project identity and import count exercised with mocked API; mismatched project ID rejected; direct import off by default.
- Bounded Houdini/MuJoCo worker job publishing exercised with mock responses; numeric bounds and invalid geometry rejected. Actual MuJoCo test skipped. These mock outputs are not genuine simulation results.
- Actual original server and companion SDK probes succeeded together, proving configuration compatibility for the saved original release in Linux. Application executable fields deliberately unset in compatibility repo.
- Source compiles under Python 3.12.16. MCP SDK 1.29.0 warns about unresolved Pydantic lifespan annotation in this environment, nonfatal; update/retest pinned dependencies before production.

## Not verified / limitations
- No Windows PowerShell execution, real Windows ACL/junction test, native Codex VS Code approval UI or OS-level app isolation test in this environment. Need acceptance on the user's PC.
- No actual Resolve, Houdini, Cascadeur, Endorphin, Unity or ComfyUI process run during this turn. Existing V0.1 Blender export evidence is from its previous validation; Unity and ComfyUI remain prior partial validations.
- Resolve worker requires supported local external scripting, normally Studio, and stable GetUniqueId method; no real import confirmed. No project DB scanning, rendering or timeline tool implemented.
- Houdini worker implements fixed box/sphere native geometry, not cloth, fluid, particle, destruction or imported HIP automation; no real license/API acceptance.
- MuJoCo fixed pendulum only; not character training. Real MuJoCo import skipped.
- Cascadeur, Endorphin, Isaac Lab and DeepMimic are manual handoff routes. No direct automation API in this companion. Cascadeur has documented in-app scripting, but no verified external runtime adapter. Endorphin Learning Edition restrictions preserved.
- Output job hashes are integrity checks, not authenticated receipts or proof of media validity. Some apps store their databases outside the repo. Same-identity process access, child processes after timeout, configuration race, plugin/package code and globally inherited tools need independent OS controls.
- No generalized arbitrary app-code runner, automatic download/installation, model licensing bypass, payment, Git push, global MCP registration or automatic permission escalation.
- Setup uses a reviewed backup; a partial failure can leave artifacts that the operator must inspect; it is intentionally not a destructive auto-rollback. Output directories are never overwritten.
- Existing GPU use, app versions and local installation paths must be verified. User can choose distinct application folders and one project root per configuration.

See docs/test-log.txt and docs/compatibility-log.txt for automated output. Reproduce in original workstation venv, from this pack directory: python -m unittest discover -s tests -v. Then run both project MCP probes and use each real app smoke test before production.
