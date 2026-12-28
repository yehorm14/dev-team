---
name: help
description: Explain the dev-team plugin. Use when someone asks what dev-team is or does, which commands and agents it has, what it needs, how to start, update or remove it, or which command to use next.
argument-hint: "[question]"
allowed-tools: Bash(cat "${CLAUDE_PLUGIN_ROOT}/README.md") Bash(devteam doctor)
---

# Explain dev-team

Question: `$ARGUMENTS`

1. Run `cat "${CLAUDE_PLUGIN_ROOT}/README.md"`, exactly like that, and answer from it. For how something works inside, follow its links in `${CLAUDE_PLUGIN_ROOT}/docs/`. If neither says, say that it isn't documented.
2. Without a question, give a short tour: what it is for, how a task moves through the team, the commands, the agents.
3. In a git repo, run `devteam doctor` and end with the one command to use next: `/dev-team:onboard` if the settings are missing, otherwise `/dev-team:start-lead`.

When someone is new to dev-team, always tell them this:

- It merges to `dev` without asking a person. Only high-risk work waits for them. A release to `main` is theirs to merge, except in an autopilot run.
- It needs macOS or Linux, Claude Code, git, and Python 3.9 or newer. The `devteam` command comes with the plugin.
- The first step in every repo is `/dev-team:onboard`.

You can't start these yourself, so ask the person to type them: `/dev-team:onboard`, `/dev-team:start-lead`, `/dev-team:autopilot`, `/dev-team:approve`.

Explain only. Change nothing.
