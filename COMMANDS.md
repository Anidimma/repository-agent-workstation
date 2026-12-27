# Repository Agent Workstation command guide

Use the Studio AI sidebar or run `.\.studio-ai\Chat.ps1` in this registered folder. Type commands in chat. Sample outputs below illustrate a completed request. Actual results vary with installed tools, project state and permissions. Paths such as demo.py are examples. Never approve an action until you have reviewed its scope.

## Studio AI commands

| Example input | Purpose | Illustrative result |
|---|---|---|
| `/help` | List supported commands | /help /status /test … |
| `/new` | Start a conversation | New chat, with a new chat ID |
| `/local` | Keep inference local | policy = local-only |
| `/hybrid` | Ask before using Codex | policy = hybrid-confirm |
| `/codex` | Explicitly select chargeable cloud for ordinary requests | policy = codex-only |
| `/auto` | Remove the model pin | model = null |
| `/default` | Restore the configured policy and model selection | hybrid-confirm, automatic |
| `/model qwen7b` | Pin a local model | model = qwen7b |
| `/models` | Read the discovered registry | tiny, chat, precision, qwen3b, qwen7b, qwen14b, oss |
| `/status` | Inspect the shared service | loaded = null, policy = hybrid-confirm |
| `/health` | Get the service health snapshot | CPU, available memory and model state |
| `/projects` | List accessible project names | This connection’s project |
| `/context` | Inspect selected project and index | Project root and indexed file count |
| `/agents` | Read profile and instructions | software or game, followed by AGENTS.md |
| `/resources` | Read memory and processor use | RAM, VRAM, CPU and GPU snapshot |
| `/usage` | Review project statistics | 12 tasks, 12 local, 0 cloud calls |
| `/history bridge` | Search recent conversations | Matching user and assistant messages |
| `/clear` | Remove current chat turns | Chat cleared |
| `/retry` | Repeat the latest ordinary objective | A new answer with current execution details |
| `/benchmark` | Load and measure local models individually | Timing, load and classification accuracy by model |
| `/unload` | Release the managed model | Unloaded |
| `/stop` | Cancel an active request | Stopping |
| `/inspect scripts` | Read a directory or investigate a question | Visible scripts and references, or a missing-path error |
| `/trace Why does startup fail?` | Analyse available evidence without edits | Findings based on project excerpts |
| `/repair demo.py correct the return value` | Request a one-file replacement | Diff, approval, then re-read and test report |
| `/fix demo.py correct the return value` | Alias for repair | Approved edit and validation report |
| `/configure` | Show preferences and limits | Model, policy, instructions, RAM and VRAM budgets |
| `/configure instructions Use British English.` | Replace project reply preferences after approval | Saved instructions for this project |
| `/configure Answer concisely.` | Natural-language shortcut for reply preferences | Approval followed by saved instructions |
| `/configure model qwen3b` | Choose the chat model after approval | Saved model |
| `/configure local` | Set local-only for this chat after approval | Saved local |
| `/configure hybrid` | Ask before cloud fallback after approval | Saved hybrid |
| `/configure reset` | Clear custom project instructions after approval | Saved reset |
| `/configure file app.json enable logging` | Propose an existing project file change | Reviewable diff followed by checks if accepted |
| `/read AGENTS.md` | Read eligible text inside the project | The current project instructions |
| `/list` | List entries at the project root | AGENTS.md and project directories |
| `/search startup` | Find source excerpts | Matching paths and text |
| `/test` | Run the registered project checks after approval | Pass, failed, skipped or blocked by check |
| `/regression` | Run the project regression suite | Per-check report |
| `/validate` | Run registered validation | Syntax, test and build results for this project |
| `/build` | Run registered checks including available build steps | Build result or explicit blocker |
| `/bridge` | Probe an initialised MCP project after approval | Project identity and enabled tools |
| `/bridges` | Alias for the repository probe | project_info or no marker |
| `/git status` | Request scoped Git state | M README.md |
| `/git diff` | Review an unstaged Git diff | Changed lines |
| `/changes` | Alias for scoped Git status | Changed paths |
| `/review` | Alias for scoped Git diff | Patch preview |
| `/checkpoint` | Preview pending paths only | Git status, no commit |
| `/sync` | Preview pending paths only | Git status, no push |
| `/run test` | Execute a configured allowlisted command after approval | Exit 0 on success, or not configured |
| `/verify` | Check the previous result | Python compiled, matchesProposal or content unverified |
| `/exit` | Exit the terminal client | Returns to PowerShell |

## Files and long text

Select **Attach**, drag files into the sidebar or paste an image. Put your question first, then the source on subsequent lines. For example, `Which invoice numbers changed? Quote the relevant lines.` A completed response can show a comparison and original excerpts. These inputs stay local. PDF extraction, image OCR and speech transcription are not full visual or video understanding. Reattach source files when retrying. A file request does not execute embedded commands.

`/configure` shows settings. Free text following it replaces project reply preferences after approval. These preferences apply to generated local answers across conversations. They do not grant new permissions. Use `/configure file` for an actual project file and `/configure reset` to clear preferences.

## Workstation scripts

Use only approved application and repository paths. The examples use variables for those paths.

| Example input | Purpose | Illustrative result |
|---|---|---|
| `.\Discover-Environment.ps1` | Inspect installed tools when authorised | Tool availability |
| `.\Monitor-Resources.ps1` | Inspect active resource use | Process and RAM table |
| `.\Install-Bridge.ps1` | Preview installation | Setup plan |
| `.\Initialize-Repository.ps1 -Repository $repo -Profile game` | Preview a game profile | Capabilities and skill count |
| `.\Initialize-Repository.ps1 -Repository $repo -Repair` | Preview root corrections | Old and target paths |
| `.\Initialize-Repository.ps1 -Repository $repo -Repair -Apply` | Apply reviewed corrections | Backup path, preserved ID |
| `.\Install-Unity-Bridge.ps1 -Repository $repo` | Preview Unity integration | Setup plan |
| `. .\Set-CurseBreakerPaths.ps1` | Load the local game path variables | Variables set for this terminal |
| `.\Start-Comfy-Worker.ps1 -Repository $repo -ComfyRoot $app -ComfyPython $py` | Preview a dedicated worker | Worker launch plan |
| `.\.venv\Scripts\python.exe tools\mcp_probe.py $repo` | Test local MCP discovery | project_info and tool names |
| `.\.venv\Scripts\python.exe -m unittest discover -s tests` | Run bridge checks | Test report including skips |
