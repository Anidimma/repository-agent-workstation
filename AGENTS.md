# Workspace boundary

Never read, search, list, create, modify, move or delete files outside the
current VS Code workspace without the user's explicit permission for that
access. This includes other repositories, Codex sessions, user settings,
temporary directories and external targets of links or junctions. Apply this
rule to commands, scripts, tests and chat shortcuts too. Keep all task data
inside the workspace. If outside access is needed, identify the path, action
and reason and wait for explicit permission. Prior access and tool approval
alone do not grant permission for future tasks.

# Workstation chat shortcuts

For important changes in this workstation, verify the changes, commit the
relevant files and push them to the configured GitHub remote. Keep local
settings, generated media, secrets and unrelated work out of the commit.
Confirm the remote commit and report any failure.

When the user sends these prefixes as chat text, follow these instructions.
Use the issue supplied after the prefix or the immediately preceding issue.

- `/inspect [directory or question]` means conduct a thorough, read-only
  investigation. No problem or error is required. For a directory, inventory
  its contents recursively, including hidden and ignored entries. Explain
  what is there, how the parts interact, dependencies, configuration, data
  flows and significant findings. For a question, follow relevant evidence
  across the workspace and answer directly. With no argument, use the
  current workspace unless the conversation identifies a specific subject.
  Cite file locations, protect secrets, and identify uncertainties and
  anything skipped or inaccessible. Respect the workspace boundary above.
- `/repair` means perform the specific repair requested. Diagnose
  the cause, preserve unrelated changes, apply the targeted fix, test it and
  report the edits and verification. For repository relocation preview
  `Initialize-Repository.ps1 -Repository <path> -Repair` before using
  `-Repair -Apply`, then run the MCP probe. Keep root validation intact.
- `/trace` means investigate thoroughly. Inventory the whole repository,
  including hidden and ignored paths. Search across all relevant readable
  files, including scripts, templates, configuration, tests, logs and installed
  dependency sources. Protect secrets. Follow the failing call chain and
  reproduce safely. Search the internet using sanitized symptoms and version
  information, prioritizing primary sources. Never send private code, paths,
  identifiers or credentials to search engines. Cite sources and local file
  locations, distinguish evidence from hypotheses, and report any gaps.
  Diagnose without editing unless the user also requests a fix.
