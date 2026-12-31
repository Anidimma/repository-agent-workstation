# Incremental delivery plan & acceptance gates
| Phase | Current delivery | Acceptance gate |
|---|---|---|
| 1 Codex foundation | native configuration generator, setup docs | sign in, one-folder session, current config accepted |
| 2 Project isolation | schema/path restrictions, per-profile allowlist, strict named profile, canary | Windows native deny test and OS identity/ACL test, inherited tool review |
| 3 Project intelligence | 101 skills, 7 profiles, tracked memory/context | explicit skill invocation and correct project context |
| 4 Blender | real MCP background export and inspect; headless live preview operator tested | actual local import of addon and manual preview on test file |
| 5 Unity | Editor C# job importer, batch path, hashed FBX handoff | compile on installed Unity, create prefab/scene, preserve GUIDs, inspect logs |
| 6 ComfyUI | bounded recipe, dedicated launcher, mock API tests | actual checkpoint/worker test, generated PNG and hash, no sibling job |
| 7 Orchestration | shared manifests, agent workflow, demo asset | user-run Blender→Unity→Comfy full flow, texture binding and playable controller separately validated |
| 8 More tools | integration matrix and workflow skills | authorize each new adapter, test with separate identity and specific app versions |
| 9 Production readiness | test framework, source, security docs, release package | Windows end-to-end, OS security review, resource benchmarks, dependency lock, error recovery |
No automatic multi-app unrestricted script execution, global scheduling, RAG service or production certification is delivered. Extend only after acceptance gates.
