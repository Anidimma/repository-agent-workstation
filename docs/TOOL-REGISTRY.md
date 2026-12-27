# Authorized bridge tools
Discover exact current schemas through MCP list_tools. Availability depends on this repository's initialized capability list. Configured tools require native Codex prompt approval; operator can also review live jobs in application menus.

| Tool | Capability | Input/output | Approval / timeout |
|---|---|---|---|
| project_info | project | no args → identity and capability summary | prompt / short |
| list_project_files | project | relative directory → bounded file list | prompt / short |
| read_project_text | project | relative UTF-8 path → text <=200 KB | prompt / short |
| blender_create_asset | blender | asset_id, objects, optional camera → manifest plus BLEND/FBX/GLB | prompt / 180s default |
| blender_inspect_asset | blender | generated asset_id → mesh metrics | prompt / 120s |
| blender_queue_preview | blender | asset_id, objects → owned job ID | prompt + manual Blender menu |
| blender_job_status | blender | owned job_id → status | prompt |
| unity_import_asset | unity | generated asset_id, queue or batch → job/result | prompt + manual Editor menu for queue; batch <=600s default |
| unity_job_status | unity | owned job_id → status | prompt |
| comfy_approved_models | comfy | no args → approved available checkpoints | prompt / 30s HTTP |
| comfy_generate_texture | comfy | checkpoint, prompts, dimensions, steps, seed → owned job | prompt; GPU expensive; one bounded image |
| comfy_job_status | comfy | owned job_id → scoped outputs | prompt |
| comfy_collect_texture | comfy | owned job_id → fresh texture manifest | prompt |
| comfy_cancel_queued | comfy | owned job_id → queue deletion request | prompt; running jobs not globally interrupted |

No generic shell/eval, arbitrary filesystem writes, script execution tools, global queue access, Git push, delete or external network destinations are exposed by this bridge. Use approved Codex project-local commands separately. See docs/SECURITY.md for residual risks.

## Schema, health and limits
See tool-schemas.json for live SDK-discovered input schemas, available output schemas and annotations. Group availability enforced by server and configured allowlist. All connections local stdio; Comfy broker HTTP loopback. Project info and list_tools are baseline probes; Blender inspect proves read-only execution on generated asset; Unity menu/receipt proves actual Editor import only after operator runs; Comfy approved models checks dedicated server. Missing binary/config/capability causes tool failure. Blender CPU/RAM moderate (GPU render not invoked); Unity import CPU/RAM; Comfy GPU/CPU heavy. Never claim a queued operation is complete. Broker logs action details/receipts, not private raw prompt text in audit. Codex's client tool timeline also records invocations. Non-tool native shell actions are not covered by bridge audit.

## Blender asset locations

A successful blender_create_asset call returns files.blend.absolutePath, files.glb.absolutePath and files.fbx.absolutePath. For asset ID mcp-cube, open Assets/Generated/mcp-cube/mcp-cube.blend in the target project. The adjacent manifest.json stores relative paths so it remains portable. After moving a project, resolve the relative paths from its new root. Existing asset directories are protected against overwrite. Choose a fresh ID for another export.
