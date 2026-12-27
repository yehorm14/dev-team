---
name: start-lead
description: Start a lead session in a repo that uses dev-team. Reads where things stand and proposes today's tasks. Use when the person says "start the lead", "start a session" or "what should we work on today".
argument-hint: "[issue numbers or a theme]"
disable-model-invocation: true
---

# Start the lead

Read `${CLAUDE_PLUGIN_ROOT}/references/lead-playbook.md` and follow it for the whole session.

Focus: `$ARGUMENTS` (empty means you choose).

1. `devteam doctor`. If the settings are missing, suggest `/dev-team:onboard` and stop. Mention anything else that is broken in one line.
2. Read `CLAUDE.md`, `PROGRESS.md` and `docs/map.md`. Then `devteam task list`, `devteam held`, `git log --oneline -10 dev`, and the open issues if there is a GitHub remote.
3. Reply briefly: where the project stands, what is unfinished, and what waits for approval. Then two to five tasks as a table: task, criteria, risk, what can run at the same time.

Ask the person to change or accept the plan. When they accept, continue with the sprint skill. Build nothing before that.
