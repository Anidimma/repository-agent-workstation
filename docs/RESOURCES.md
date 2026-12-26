# Resource guidance
Codex's model inference is hosted; source/context is sent to the service as needed. It requires Internet and account allowance; not an offline agent. Local Python bridge uses CPU and RAM, starts on demand via stdio, no LLM loaded. Blender primitive creation and Unity compilation/import use CPU/RAM; viewport/render can use GPU. ComfyUI model weights/activations consume real memory. Do not load text-to-video models for coding or geometry.
| Hardware | Recommended workload (guidance, not measured) |
|---|---|
| CPU-only | Codex coding, diagrams, headless procedural Blender, moderate Unity scripts; ComfyUI CPU small image only if acceptable, often slow |
| 4 GB VRAM | modelling/low viewport, small texture models with lowvram and 512px, avoid concurrent GPU apps |
| 6 GB | 512px texture jobs, conservative models, one job; avoid heavy video |
| 8 GB | moderate real-time scenes, small image workflows, sequential workloads |
| 12 GB | bigger textures/viewport depending on model; still measure |
| 16 GB | larger image workloads, careful video experiments |
| 24 GB | more headroom for larger image/video models; no guarantee |
RAM suggestions: 16 GB practical starting point for coding+small Blender/Unity scenes, 32 GB preferable for multiple creative tools; Unity import caches and Comfy weights need disk; actual capacity depends on projects. One GPU-intensive task at a time; close unused apps, stop dedicated worker when idle, reuse model weights. Limit image broker to one 256–1024px image, 1–30 steps and approved checkpoint; 80 objects per Blender create; default Blender 180s, Unity 600s; HTTP request timeout 30s. No global GPU scheduler or automatic unloading is implemented. Run the included read-only Monitor-Resources.ps1, or watch Windows Task Manager GPU Dedicated Memory, CPU, RAM; NVIDIA users can run `nvidia-smi` (if installed). Abort queued work via owned ID or stop dedicated process. Prior long video-generation runs are not a benchmark for this workstation.
Measured evidence: Blender background export via MCP measured 2.23 seconds in final test, 15-test suite 10.09 seconds on Linux container; not a Windows GPU or Unity benchmark. No local VRAM benchmark available. See validation report for exact rerun results.
