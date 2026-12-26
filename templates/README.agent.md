# Agent-ready repository
Open only this Git root in VS Code. Read AGENTS.md and Documentation/ProjectContext.md. The operator reviews .codex/config.toml and bridge.local.json, trusts this project, and restarts Codex. Run the two-repository permission test before using external tools. See package docs/SETUP.md and SECURITY.md.

Native Codex is the reasoning engine; the optional trusted bridge exposes tightly defined project-scoped operations. All external tool calls use Codex's prompt approval policy. Native commands and third-party applications have separate trust boundaries.
