# Maintaining knowledge

Version 1 · 2026-12-30

The canonical directory is Ai-Tools/Repository-Agent-Workstation/skills/workstation-knowledge. Studio AI integrations.skills discovers shared SKILL.md directories. The repository initializer selects the quality group for every profile and copies this folder into .agents/skills. A generated copy never grants access to its source repository.

For each assignment the supervisor retrieves the relevant reviewed facts, provides scoped context to the assigned model, checks its result against independent acceptance criteria and records missing access. Model access through a brief works even if the client cannot read files. This is retrieval and handoff. It does not train weights or guarantee an independent client will obey.

For project-only changes use Documentation/Knowledge.md for new findings. Promote authorised material to the shared directory from the workstation, update INDEX.md and add new portable files to Engineering/recovery.py. Check version, evidence, links, permissions, rollback and test outcomes. Run python -I -B Engineering/knowledge_check.py. Do not rewrite existing project copies automatically. Compare their versions and deliver current guidance through the supervisor. Retain local amendments.

For skill metadata changes use templates/skill-data.tsv and tools/build_skills.py in the repository agent. Generate in a fresh workspace-local staging directory mirroring tools and templates. The generator rewrites every listed SKILL.md and the catalogue. Review differences before copying only approved files. Preserve supporting Markdown and JSON. Update profile tests with any intentional catalogue change. Test actual provisioning in isolated workspace fixtures. Never use a browser profile or raw prompt as a skill.

## /appendtostudio · 31 December 2026

Use the Studio root procedure command/appendtostudio.md when recording new methods from any authorized project. Search first, revise existing records in place and verify the handoff. The Blender example in blender-character.md links the measured workflow to its reproducible source, checks and limits.
