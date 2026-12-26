# Creative Bridge companion — instructions to review and merge
- Scope: this one repository only. No access to sibling data; external app installations are operator-approved resources, not extra workspaces.
- Use original bridge for Blender, Unity and dedicated ComfyUI. Use companion for Resolve status/bounded import, Houdini geometry, MuJoCo pendulum and operator handoffs. Discover enabled tools and do not invent tool names.
- Never modify the local MCP config, permissions, app install files or credentials. Ask for per-operation approval. External app processes are not guaranteed sandboxed.
- All new work goes in this repository, with fresh job IDs under CreativeWorkspace/Jobs/<application>/<job-id>/out. Record sources, licenses, hashes and inspection.
- For advanced workflows generate reviewable scripts/test plans in the repo; operator remains responsible for application execution where there is no bounded API tool. Do not treat manual job creation as completion.
