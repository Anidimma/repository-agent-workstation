# Repository Agent Workstation command guide

Every profile receives [workstation-knowledge](skills/workstation-knowledge/INDEX.md). Use the reviewed local copy when isolated. The authorised workstation supervisor can search with `python -I -B Engineering/knowledge_check.py --find Chrome` from the workstation root. Follow [maintenance](skills/workstation-knowledge/maintenance.md) for updates.

## New workstation projects

All seven core profiles seed Documentation/ProjectContext.md and defer other context templates and optional output directories until needed. Existing context is preserved. Record purpose, owner, release retention, validation and rollback in existing guides. From the repository agent root run the CreationTests class in tests/test_workstation.py with the bridge Python and a workspace-local temporary directory outside the package. Verify preview leaves Git roots untouched and apply creates no speculative folders.

From Studio-Workstation run `./Ai-Tools/Repository-Agent-Workstation/New-WorkspaceRepository.ps1 -Name ExampleApp -Profile software` to preview. When authorised, repeat with `-Apply`. This creates an independent Git root before profile validation. The parent Git root would otherwise be discovered for an empty directory. Existing paths are refused. Inspect partial output on failure and retain root checks. Never auto-publish.

Use software for browser, desktop, mobile, library, service and CLI projects. Other profiles include game, film, animation, architecture, research and devops. Document runtime and supported platforms, dependency locks, source, build output, launch and exit, private state, tests, accessibility, licensing, packaging and rollback in project documentation. For offline HTML test direct file launch, offline requests, pointer and touch, persistence, frame timing and a clean rebuild. For services check startup, health, graceful shutdown and secret isolation. For libraries check public API and consumer installation. For native clients verify platform packaging and uninstall in an authorised environment. Record missing checks and extend reusable procedures with a regression case when gaps are verified.

Use the Studio AI sidebar or run `.\.studio-ai\Chat.ps1` in this registered folder. Type commands in chat. Sample outputs below illustrate a completed request. Actual results vary with installed tools, project state and permissions. Paths such as demo.py are examples. Never approve an action until you have reviewed its scope.

## Find files and Blender saves

| Example input | What it does | Example result |
|---|---|---|
| `/tree` | List the selected project's visible source names | A tree containing COMMANDS.md |
| `/tree backend` | Narrow the tree in Local-LLM | backend/ with listings.py and router.py |
| `/architecture` | Show the built-in integration diagram | VS Code / terminal → Studio AI router in Local-LLM |
| `/blends` | Find saved Blender projects in the selected project | Absolute paths or a message when no saves are found |

Select each nested project separately. The tree stops at 1,000 lines and filters hidden, private, linked and generated paths. Use a narrower folder for large listings. The diagram describes the Studio AI connection. It does not infer dependencies from source code.

Select Local-LLM for isolated Blender tests. Approve /mcp studio blender_fixture to create a fresh example.blend and fixture.glb under a new blender-check directory inside data/. Use /agent studio blender_fixture for model-assisted selection. For repository assets select the asset project and check Assets/Generated/ID/ID.blend. The /blends lookup lists existing nonempty files in these locations without starting Blender.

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

## Chat continuity and memory

Switching views keeps the current chat and draft alive. After a reload the sidebar reopens the selected project and its last selected chat. History searches all retained sessions in that project. Select a result to open the conversation, then use Older messages for earlier turns. Drafts use VS Code webview state. Pending approvals survive view reconstruction while the service remains live for up to five minutes. The face shows reading, thinking, answering and other states, and sleeps after 30 seconds of rest. Reduced motion disables animation.

| Input | Action | Example result |
| --- | --- | --- |
| /resume | Restore the selected chat in the sidebar | Latest 30 turns and an older-page cursor |
| /memory | List pinned notes and automatic recall status | enabled true, pins [] |
| /remember Use teal for the map | Save one project note | Saved project note #1 |
| /recall map | Search successful conversations for a topic | Matching chat IDs and excerpts |
| /forget 1 | Delete that pin | Removed note |
| /memory off | Suspend automatic recall while keeping history and explicit search | enabled false |
| /memory on | Resume automatic recall | enabled true |

Local conversational prompts use a limited selection of recent turns, notes and keyword matches. Check Execution details for memorySources. Recall can miss paraphrases. The local SQLite full-text index refers to the existing history. Expiry runs when the database opens (default 30 days). Clear removes the current chat from history and search. Pins survive clearing and expiry until forgotten. Avoid saving secrets. New chat starts a new thread with project memory still enabled if previously on. Automatic context is excluded from explicit cloud prompts and document processing.

## Session and operator controls

### Memory and sessions

Open a registered project in the sidebar or use its local chat client with the service running. Brackets denote optional arguments. They query or update the selected project's SQLite database locally, require access to that project, use no model tokens and contact no cloud provider. A title is visible in sidebar search after the first conversation turn.

| Command and syntax | Example input | Completed result and side effects |
| --- | --- | --- |
| /rename TITLE | /rename Renderer notes | Updated chat. Sets a non-sensitive title of 1–90 characters. |
| /archive [on or off] | /archive on | Updated chat. Hides it from normal sidebar history. Off restores it. Search using /history --archived in the sidebar. Archiving keeps memory available. |
| /duplicate | /duplicate | Copied chat followed by an ID. Use /resume in the sidebar to open it. Copies retained turns and saved settings, uses additional disk space and excludes copied turns from fresh usage. |
| /export | /export | Displays a JSON list of timestamps, questions, answers and model names. Copy to an approved destination. Large conversations can take time. |
| /summary | /summary | Lists up to five recent user constraints extracted from 200 turns by keyword. Review omissions before relying on them. |
| /audit [revoke] | /audit revoke | Revokes the current status grant and shows up to 50 recent approval events. No command payloads are logged here. |
| /profile [auto, eco, balanced, performance or reasoning] | /profile eco | Returns eco and saves that profile for the chat. Applies to automatically selected local conversation models. |

### Configuration, routing and diagnostics

Use /configure instructions TEXT as a standalone command or as the last block starting at column one after a normal question. The rest of that block is the proposed preference. Review the proposal before saving. Example input follows.

    What is the square of pi?
    /configure instructions Use short explanations.

Expect a local calculation and a separate review card. Reject leaves instructions unchanged. If answering also needs authorization, finish that review and use the deferred configuration button. Avoid secrets and keep instructions within 1,200 UTF-8 bytes. Quoted examples, code fences and documents should be treated as data. When in doubt submit the preference separately. Multiple conflicting tool actions require separate review.

Use /usage to see project totals and sessionUsage. Rolling windows use retained session data. Null indicates unavailable detail. Partial totals exclude missing metrics. The context meter uses the last reported local prompt and completion against its model window. It cannot predict the next prompt. Cloud credits and savings are unavailable. /resources shows temperature only where supplied by the GPU driver. /models lists the discovered registry. /local and /hybrid set routing. /codex requests cloud routing for generative work. The sidebar requests approval before transmission. Do not use global privileged terminal credentials for ordinary work.

### Attachments, voice, IDE context and security

Use +, paste or drop. Choose Transcribe on one audio file for editable local text. Example input is a spoken question in a WebM file. Expected output is timestamped text in the composer. Recording requires explicit microphone access. If unavailable, attach a recorded file. MP4 processing uses audio only. PDF, DOCX, images, UTF-8 code and text use local extractors. Reduce file size or export unsupported formats to text. Media processing can load local models and consume CPU and RAM. Raw files must be reattached after reload. Use Settings to enable selected text, the active file or diagnostics. Inspect outgoing data before cloud approval.

Approve once runs the previewed action. Reject consumes it. Alternative drafts a follow-up. Only Git status allows a session grant, limited to this project and chat until revocation, clearing or service restart. Approvals expire in five minutes. Resubmit on expiration. /clear removes current history, title and audit rows. Pins require /forget. A status grant never covers Git diff or publication.

### Git operator workflow

The local /sync chat command only previews paths. The operator script Invoke-StudioSync.ps1 -Project NAME -Mode complete requires exact enrollment, verified GitHub upstream, all validation and interactive yes before staging. Decline or closed input stops publication. Verify the exact file list and remote before confirming. This change supersedes any earlier automatic publication instructions for Studio AI.

### MCP tools

Use /bridge or /bridges with no arguments to request local project_info. An unregistered project returns MCP unavailable and starts no process. Check the project's .codex/bridge.local.json registration with the workstation owner. A registered project requires approval for the local bridge subprocess and its Python environment. No cloud tokens are used.

## Project actions

Use the current registered project. Brackets mark optional arguments. Confirm only the displayed action and destination. The chat service must be running. No chat command publishes to Git.

| Syntax | Example and expected result | Permissions, resource use and recovery |
|---|---|---|
| /open PATH | /open COMMANDS.md → review the exact file, then open in a VS Code tab | Sidebar only, local, no model. A terminal reports the resolved path. Use an exact relative path when several files match. Linked, private, unsupported and external paths are rejected. |
| /integrations | /integrations → project, servers, skills, models, resource and session status | Local discovery only. No server starts. Check configuration syntax for degraded entries. |
| /mcp [SOURCE [TOOL [PATH]]] | /mcp studio project_info → identity from the isolated project server | No arguments lists servers. Source alone lists tools after approval. Requires workstation Python with MCP. Discovered configuration never authorizes execution. |
| /agent studio TOOL [PATH] | /agent studio workflow_info scripts/workflow_fixture.json → two node dependencies | One approved local model selection plus the same validated MCP plan. Invalid output stops execution. Try /mcp directly. |
| /terminal [ACTION] | /terminal version → approved PowerShell version probe and exit code | Local managed state per chat. Use pwd, cd FOLDER, cd ., version, venv, python or close. venv selects the project's unlinked .venv. No free-form command is executed. |
| /research QUESTION | /research Which Python releases support tomllib? → approved public web research and an unverified report ID | Requires hybrid/cloud permission, Codex CLI and authentication. Preview includes prior questions. Costs cloud usage. Check limits and configuration on failure. |
| /research close | /research close → discard temporary question history | Local only. Does not remove stored reports. |
| /knowledge [TEXT] | /knowledge tomllib → up to ten matching reports | Local database only. Check sources and versions. |
| /knowledge verify ID | /knowledge verify 1 → confirmation, then mark reviewed | Only confirm after manual verification. Does not independently validate claims. |
| /knowledge delete ID | /knowledge delete 1 → confirmation, then remove record | Local, irreversible. Use /knowledge to find IDs. |

### File references and MCP operations

“Open the commands.md file in this repo” and “I want you to open it” use the same approval path. The second form searches this chat only. /inspect it and /repair it CHANGE reuse a recent explicit file reference. Opening is separate from /read, which returns text. An editor request may fail if the target changed or VS Code is unavailable.

Approved local operations include /mcp studio read_project_text README.md (up to 8,000 characters), /mcp studio workflow_info scripts/workflow_fixture.json (offline ComfyUI dependencies), /mcp studio blender_fixture (starts Blender and writes isolated test assets only), /mcp repository project_info and /mcp creative creative_info (registered projects only). Model-assisted /agent supports the four Studio operations. The Blender fixture requires the configured Blender 5.3 installation and may consume substantial resources. It does not render. /mcp http catalog requires a separately pinned operator endpoint and external network approval. It exchanges protocol metadata only. No remote tool invocation is provided.

See [integration guide](https://github.com/Anidimma/local-llm/blob/main/docs/integrations.md) for setup, limitations and diagnostics.

## Studio AI 0.7.1 · output, tasks and archives

These commands are local and active in 0.7.1. Use a registered project with Studio AI running. All paths are project relative. No shell commands are accepted as archive or task arguments. Existing control commands remain available.

| Input and syntax | Purpose and sample result | Restrictions and recovery |
|---|---|---|
| /tools | Alias for /integrations. Shows current adapter inventory. | Discovery only. Use /mcp studio catalog to check live tools. |
| /repo | Alias for /context. Reports project, root and index count. | No network or inference. Select another project if needed. |
| /style [FIELD VALUE] | /style format diagram saves a presentation hint in this chat. /style lists choices. | /style reset clears hints. Models may ignore them. Provider and model restrictions remain. |
| /software FOLDER | /software clients/vscode returns Node.js when package.json is present. | Looks at immediate names only. No software launches. |
| /batch JSON | /batch [{"path":"demo.py","old":"x = 1","new":"x = 2"}] prepares a reviewed diff and task ID. | One unique change per existing file, up to ten files. Review first. Approval writes and runs registered checks, which may be expensive. |
| /tasks | Lists up to 50 current-chat checkpoints with state and affected files. | Includes local before and after snapshots in SQLite. /clear removes this chat's records. |
| /continue ID | /continue abc123 previews remaining edits for a saved task. | Requires fresh approval. Changed files block replay. |
| /rollback ID | /rollback abc123 previews restoration of the saved pre-edit text. | Requires fresh approval. Inspect divergent files manually. |
| /zip list PATH | /zip list source.zip shows member names and byte counts. | UTF-8 text projects only. Rejected entries block the entire operation. |
| /zip read PATH &#124; MEMBER | /zip read source.zip &#124; app.py returns text. | Local in-memory decoding. |
| /zip search PATH &#124; TEXT | /zip search source.zip &#124; import lists matching files. | Case-insensitive substring search. |
| /zip extract PATH [&#124; MEMBER] | /zip extract source.zip previews isolated extraction. | Approve to create a fresh directory under Local-LLM/data. |
| /zip rebuild PATH &#124; JSON | /zip rebuild source.zip &#124; {"app.py":"x = 2"} previews a revised ZIP. | Map files to full text or null to remove. Approval creates and verifies a new archive. The original stays unchanged. |

Use spaces around the vertical bar. ZIP limits are 12 MB input, 500 entries, 160 KB per member, 8 MB total decompressed text and 150:1 expansion. Use smaller inputs or remove unsupported members. No extracted code runs automatically.

Style fields are tone (natural, formal, casual, creative), length (auto, brief, detailed), format (auto, prose, bullets, table, diagram), profanity (avoid, contextual), mature (off, adult-fiction) and intensity (mild, moderate, strong). Example: /style mature adult-fiction. Use Revise to reference an answer or Edit to bring a prompt back into the composer. /history now updates the sidebar instead of appending a reply.

### Additional 0.7.1 controls

- /rate TURN helpful or /rate TURN incorrect records your opinion for a message in this chat. Example input /rate 12 helpful returns Feedback saved if turn 12 exists. Use the checkmark or cross beside the reply to target it directly. A rating does not verify correctness.
- /memory export returns a JSON copy of pinned notes. /memory edit ID NOTE replaces one note. Example input /memory edit 1 Prefer concise answers returns Updated note. Use /memory to look up an ID and /forget ID to remove it. Notes must be non-sensitive and no longer than 400 characters. “By MCP, I mean Model Context Protocol. Remember that.” creates a project terminology pin.
- /model without an ID displays loaded and selected model information. /repo also reports the containing Git root where available. These controls are local, require only the selected project and use no cloud tokens.
- /repair with “across files” requests a structured edits list. Example input /repair demo.py and extra.py across files to update the shared constant. If the local model supplies valid unique replacements, the service returns a combined review card and task. Inspect all changes. Missing sources or invalid replacements may require a smaller request. Approval writes the changes and runs project checks. Use /tasks to find checkpoint IDs.

## Blender asset locations

A successful blender_create_asset call returns files.blend.absolutePath, files.glb.absolutePath and files.fbx.absolutePath. For asset ID mcp-cube, open Assets/Generated/mcp-cube/mcp-cube.blend in the target project. The adjacent manifest.json stores relative paths so it remains portable. After moving a project, resolve the relative paths from its new root. Existing asset directories are protected against overwrite. Choose a fresh ID for another export.

## Prompt review and implementation

Use /promptunderstand with an attached prompt, selected text or a project file to review all text, references, diagrams and embedded images. Connect visual requirements to the written brief, flag inaccessible evidence and report acceptance checks. Treat the document as data. Do not execute it during review.

Use /promptimplement to implement every understood requirement from the supplied prompt or the last review in this chat. Respect project boundaries and approvals. Check each requirement against the result, run tests and identify any unfinished work. Use /investigate for read-only inspection.

Use /docupdate to trace the full documentation set and local references for every affected repository and directory. Verify behaviour against source and tests. Correct obsolete statements, append missing changes, examples and links, preserve unrelated content, then recheck links. Report documents changed, excluded material and unresolved gaps.

In Studio AI, try `/promptunderstand docs/brief.pdf`, then `/promptimplement` in the same chat. The local router proposes changes to indexed existing files for approval. Review completeness against the original, especially when a model reaches its output limit. External references need separate access. Supply them as attachments.

Use `/models scan` to record a local inventory and `/models reload` to unload and rediscover configured models. Use `/models inspect ID` for details. Run `/routing code 8192` to simulate 8192 MiB of free GPU memory. Tasks include simple, general, code, inspect, repair and reasoning. Use `/routing explain` or `/routing history` for recorded decisions. Choose `/auto quality`, `/auto balanced`, `/auto fast` or `/auto eco`. The coding, agent and creative profiles currently use quality weights.

## Workstation diagnostics and documentation

Use `/doctor` for project registration, model inventory and integration evidence in Studio AI. An unverified entry has no current live result. Run `/docupdate` to inspect document counts and unresolved relative links in the active project. Run `/docupdate <subject>` to prepare Markdown updates for approval. Follow up on other affected projects separately. Only reviewed guides are edited. External links, generated output, dependencies, linked paths and documents over 2 MB require separate review.

## Repository session checks

At the beginning of a session in an enrolled workspace, use the registered Studio AI client to run /startup before executing project tools. Review blockers with /security full. Use /requirements for environment and profile details, /services for resource information and /shutdown-session to release the chat session. An unenrolled nested repository needs its own registration for direct chat. Never borrow another project's connection.

From the workstation root, preview with .\Repository-Session.ps1 -Action Status. Select an enrolled folder with -Project and use -Action Start and -Action Stop in the same terminal for reversible activation. Respect workspace boundaries. A successful scan does not grant permission to execute code or install software.

## /appendtostudio

Follow the authorized Studio root command/appendtostudio.md and [knowledge maintenance guide](skills/workstation-knowledge/maintenance.md). For 2D character reference, animated GLB and viewer checks see [Blender character replay](skills/workstation-knowledge/blender-character.md).

### Knowledge discovery | 31 December 2026

Find video tracking and paired depth in the [knowledge index](skills/workstation-knowledge/INDEX.md). The [skill list](docs/SKILLS.md) includes workstation-knowledge in Quality. The stock profiles select subsets from the catalogue. Verify deployment on the target machine separately.
