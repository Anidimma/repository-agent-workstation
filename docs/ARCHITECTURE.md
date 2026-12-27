# Architecture and decision record
## Recommended architecture
One Codex session per repository, opened as one folder in one VS Code window. Hosted intelligence and local execution are separate. Codex reads repository-tracked instructions, plans work, requests tool approval and invokes native edits/checks or structured MCP. The transport is local stdio, with independent restricted app processes. No separate agent runtime or GPU LLM is needed.
```mermaid
flowchart TD
 U[User in VS Code] --> C[Codex extension / hosted reasoning]
 C --> P[Project permission profile + approvals]
 P --> R[One authorized repo: AGENTS.md, context, skills, Git]
 P --> M[Project-specific MCP stdio server]
 M --> B[Blender background worker / preview add-on]
 M --> Y[Unity Editor queue / batch worker]
 M --> F[Dedicated ComfyUI loopback worker]
 B --> A[Generated asset manifest: FBX GLB BLEND]
 A --> Y
 F --> T[Owned texture output + manifest]
 T --> R
 M --> L[Append-only local audit / job receipts]
 O[OS restricted identity / VM + ACL] -.enforces.-> R
 O -.enforces.-> M
 O -.enforces.-> B
 O -.enforces.-> Y
 O -.enforces.-> F
```
```mermaid
sequenceDiagram
 participant U as User
 participant C as Codex
 participant M as Scoped bridge
 participant B as Blender
 participant Y as Unity
 participant F as ComfyUI
 U->>C: Create original watchtower
 C->>C: Read project context, plan and request approval
 C->>M: blender_create_asset
 M->>B: Fixed worker + validated scene spec
 B-->>M: BLEND, FBX, GLB + mesh evidence
 M-->>C: Manifest + checksums
 C->>M: unity_import_asset (queue)
 M-->>C: Job ID
 U->>Y: Approve and import queued job
 Y-->>M: Receipt (new prefab and scene)
 C->>M: comfy_generate_texture (approve GPU use)
 M->>F: Approved stock workflow
 F-->>M: Owned result
 C->>M: comfy_collect_texture
 M-->>C: Verified local texture path
 C->>C: Review diffs, document remaining work
```
## Decisions and compared technologies
| Choice | Alternative | Why selected |
|---|---|---|
| Codex IDE extension | Copilot, custom React/Electron agent | ChatGPT account and native code, MCP, skills, approvals; Copilot is a different service, not required |
| Optional Codex CLI | Terminal-only daily workflow | Same family of agent tooling; diagnostic, headless smoke and automation option; extension is sufficient for daily chat |
| Repository .codex/config.toml + .agents/skills | Global config and skill catalogue enabled everywhere | Each repo chooses capabilities; global servers may still inherit, must review |
| Python SDK stdio MCP | Node/TypeScript SDK, custom REST, LangGraph/PydanticAI | Lightweight, documented schemas; Codex already handles reasoning and routing; no duplicate agent |
| Blender fixed Python script & add-on | Generic arbitrary-Python MCP | Background reproducibility and smallest practical exposed action surface |
| Unity editor C# + verified job receipts | Generic arbitrary Editor automation | Editor-native asset import/GUIDs and explicit project match; manual import by design |
| ComfyUI HTTP scoped broker | Arbitrary workflow passthrough / custom LLM nodes | Stock graph, prompt/job isolation, no arbitrary execution; new recipes need review |
| Markdown + Git + file search | SQLite FTS5 optional, vector DB/RAG | Versioned durable context first; no embeddings inference or daemon necessary |
| Windows native | WSL2 / container / VM | Native GUI apps easiest on Windows; VM or separate identity for real isolation; WSL2 useful for Linux tooling but not a Windows GUI sandbox |
| Separate restricted OS identity | Codex instructions only | Instructions not enforcement; app processes may execute outside Codex sandbox |
## Project layout
```
Repo/
  AGENTS.md                  project contract
  .codex/config.toml          generated machine-local permissions + MCP
  .codex/bridge.local.json    root, id, paths, selected apps
  .agents/skills/*/SKILL.md  selected reusable skills
  Documentation/             requirements, decisions, context, creative specs
  Assets/Generated/          immutable generated asset versions
  Assets/GeneratedTextures/  collected texture versions
  UnityProject/              existing Unity project, if applicable
  ComfyUIWorkflows/           reviewed workflows
  Scripts/ Tests/ Builds/    ordinary project development
  .agent-runtime/            job records, audit, app-local work dirs (ignored)
  PROMPTS.md TOOL-REGISTRY.md README.agent.md .gitignore
```
Shared workstation files, Python env and trusted code live outside project roots. Reuse model weights with operator-approved read-only access; never share project queues/output directories. Context updates in Markdown are reviewed in Git. Use small summaries/ADRs, read relevant source on demand, and archive old decisions. For larger repos add a project-local SQLite FTS5 index (exclude secrets, ignore generated/cache, key by content hash); optional embeddings only if measured need, not implemented. Codex chat history is not the durable cross-session authority. Use context docs and Git; no cross-repo retrieval.

## Blender asset locations

A successful blender_create_asset call returns files.blend.absolutePath, files.glb.absolutePath and files.fbx.absolutePath. For asset ID mcp-cube, open Assets/Generated/mcp-cube/mcp-cube.blend in the target project. The adjacent manifest.json stores relative paths so it remains portable. After moving a project, resolve the relative paths from its new root. Existing asset directories are protected against overwrite. Choose a fresh ID for another export.
