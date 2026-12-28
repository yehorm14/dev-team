---
name: help
description: Explain the dev-team plugin. Use when someone asks what dev-team is or does, which commands and agents it has, what it needs, how to start, update or remove it, or which command to use next.
argument-hint: "[question]"
---

# Explain dev-team

Question: `$ARGUMENTS`

1. Read `${CLAUDE_PLUGIN_ROOT}/README.md` and answer from it. For how something works inside, follow its links in `${CLAUDE_PLUGIN_ROOT}/docs/`. If neither says, say that it isn't documented.
2. Without a question, give a short tour: what it is for, how a task moves through the team, the commands, the agents.
3. In a git repo, run `devteam doctor` and end with the one command to use next: `/dev-team:onboard` if the settings are missing, otherwise `/dev-team:start-lead`.

You can't start these yourself, so ask the person to type them: `/dev-team:onboard`, `/dev-team:start-lead`, `/dev-team:autopilot`, `/dev-team:approve`.

Explain only. Change nothing.
