# Security and permissions
**Do not mistake workspace scope, MCP allowlists or AGENTS.md for unconditional OS isolation.** This package generates an opt-in named permissions profile that allows root reads on Windows for elevated sandbox compatibility and denies broad reads on other platforms, grants one workspace read/write, protects common secret paths, config/skill/runtime paths, disables command network, and asks before MCP calls. Named profiles are beta; check official docs and active config for conflicts. Some minimal runtime locations are deliberately readable. Actual Windows enforcement, IDE context attachments, inherited servers and auth have not been verified here. Codex approvals are enforced by the client if supported; direct SDK callers bypass them. The bridge only exposes bounded, validated operations, not arbitrary shell/Python/C# execution tools.
## Threat model
| Risk | Mitigation | Remaining risk |
|---|---|---|
| Agent reads sibling repo | Single workspace, explicit permission rule, canary test, OS identity | Windows root reads allow access outside the workspace. Use OS isolation for a hard boundary. |
| Path traversal / junctions / hardlinks | Root marker, canonical relative paths, no reparse links, sensitive-path filters, exclusive output | Same-identity adversarial race, operator tampering, local app processes |
| Prompt injection in documents, tool results | Treat external content as data; never elevate based on content; explicit allowlist | Model may misinterpret; review approvals |
| Arbitrary executable app code | Fixed Blender script, Unity trusted importer, constructed Comfy graph | Unity project packages/editor code, Blender add-ons, Comfy model loaders remain trusted code |
| Shared Comfy queue/output | Dedicated loopback port, dirs, receipt checks, owned queue delete | Loopback is not authentication; same-user processes can connect; use OS isolation |
| Secrets / credentials | Denied common secret paths, no token logging, do not store secrets in repo | Hosted Codex processes selected context; other secrets may have unconventional names |
| Overwrites/destructive operations | Fresh IDs, exclusive files, no delete tools, hash checks | Authorized native editing can change project files; Git backups |
| Supply chain | Review/pin dependencies, trusted app binaries, no automatic custom nodes or installers | Dependency and model vulnerabilities; audit versions |
| GPU/CPU denial of service | One bounded image, 80 objects, fixed timeouts, manual concurrency check | Multiple sessions may submit; local expensive workloads, OS/process limits |
| Publishing/network | Default command network off; explicit user approval and separate authenticated CLI | User credentials can authorize external operations; no auto-push |
## Permissions and approvals
- Read: inspect scoped files/metadata; client asks on MCP calls; avoid sensitive files.
- Write: ordinary repo edits allowed within profile; preview diff before commit. Generated files use unique IDs and manifest. No access to siblings.
- App launch/write: confirm actual project ID, capability, input, expected path and cost. Never use a cached approval for expanded scope.
- Dependency install, network, publishing, destructive work, arbitrary generated scripts, large GPU jobs: explicit review per operation; no automatic elevation; separate operator-run invocation. No repo deletion, credential collection, auto Git push, global queue interruption or global system changes in bundled tools.
- Emergency: stop Codex task; stop dedicated worker in its operator console (Ctrl+C), close live editor if safe, retain job receipts; inspect before replaying. Queued Comfy cancellation by owned job; running queue job requires operator stop; no cross-job interrupt.
## Strong isolation on Windows (operator task)
For projects whose contents must be inaccessible to one another, use a separate standard Windows account per project, or a separate VM/sandbox with only that repository mounted. **Do not use a single administrative account as the boundary.** Before changing permissions, back up files and review with the owner.
1. Create dedicated standard account or VM using Windows administrative UI, after approval. Do not disable UAC or security products.
2. Under Properties > Security > Advanced, review inheritance on project roots. Give each project's account access to its own root, trusted bridge binaries and approved shared read-only model weights; deny/remove inherited access to other project data for that account, preserving owner/admin recovery access. Do not blindly change whole-drive ACLs.
3. Run VS Code, Codex, Python bridge, Blender, Unity, ComfyUI under that same restricted identity (and use a separate Codex configuration/session store); no inherited global MCP or remote connector with wider rights. Do not mount sibling repo paths or credentials in a VM.
4. Keep bridge distribution, project configuration and skills protected from agent writes, preferably owner-controlled ACL. Treat repo itself as trusted code only after review, particularly Unity packages/scripts and app add-ons.
5. Dedicated Comfy instance with disabled custom nodes, separate local input/output/temp/user directories. Shared checkpoint storage read-only, vetted model files only. Limit worker network at OS/VM boundary where practical; hosted Codex needs approved network separately.
6. Repeat tests from Setup, including native access, tools, execution, log and file hashes, and test all inherited/global tools. If any fail, do not connect sensitive repositories.
## Audit and recovery
Audit entries in .agent-runtime/audit.jsonl plus tool logs in IDE and job records; local logs not tamper-proof, retain read-only external backup if required. Review Git diff and asset manifests; commit only reviewed changes; keep binary source files/Unity metadata, use Git LFS if appropriate. To roll back a generated addition, review before manually removing its fresh asset directory; do not delete project-wide files. If a handoff fails mid-operation, retain receipts, check actual destination state, use fresh IDs only after diagnosis.
