---
name: help
description: Explain the dev-team plugin. Use when someone asks what dev-team is or does, which commands and agents it has, what it needs, how to start, update or remove it, or which command to use next.
argument-hint: "[question]"
---

# Explain dev-team

Question: `$ARGUMENTS`

Answer from this page. Without a question, give a short tour of it. For more, read `${CLAUDE_PLUGIN_ROOT}/README.md` and the pages it links to. If you may not read them, answer from here and give the link: https://github.com/yehorm14/dev-team. If neither has the answer, say that it isn't documented.

## What to know first

- The purpose is that you can trust the work agents do. One agent builds, a different one runs the result and tries to break it, and a program merges only what was tested.
- It merges to `dev` without asking a person. Only high-risk work waits for them, also on autopilot. A release to `main` is theirs to merge, except in an autopilot run.
- It needs macOS or Linux, Claude Code, git, and Python 3.9 or newer. The `devteam` command comes with the plugin.
- A git repo with an app you can start and tests you can run is needed too.
- Most tasks take at least three agents, so it uses a lot of a person's Claude limits. Suggest one small task first, to see what it costs.
- Commits and pull requests carry the person's name and no credit to Claude. `"credit_claude": true` in `.claude/dev-team.json` allows it.
- The first step in every repo is `/dev-team:onboard`. A normal day is `start-lead`, then `sprint`, then `handoff`.
- To update, open `/plugin`, then **Marketplaces**, dev-team, **Update marketplace**. To remove it: `/plugin uninstall dev-team@dev-team`.

## Commands

| You type | What happens |
|---|---|
| `/dev-team:help` | Explains the plugin and answers questions about it |
| `/dev-team:onboard` | Sets up a repo, once |
| `/dev-team:start-lead` | Reads where things stand and proposes today's tasks |
| `/dev-team:sprint` | Builds the plan you agreed to |
| `/dev-team:autopilot <goal>` | Works alone until the goal is done, within your usage limits |
| `/dev-team:approve <task>` | Approves one held change, at exactly that version |
| `/dev-team:model <rule>` | Proves a design with TLA+ before it is built |
| `/dev-team:document <part>` | Writes or refreshes documents and runtime diagrams |
| `/dev-team:handoff` | Leaves everything ready for the next session or a teammate |

Only a person can start `onboard`, `start-lead`, `autopilot` and `approve`. Ask them to type it.

## Agents

| Agent | What it does |
|---|---|
| Builder | Builds one task on its own branch, with tests, documents and diagrams |
| Verifier | Runs the result like a user and tries to prove it wrong |
| Reviewer | Reads high-risk work, and every release, a second time |
| Integrator | Starts the program that merges. Never edits code |
| Senior advisor | Judges decisions that are expensive to undo, before anything is built |
| Docs keeper | Updates the progress notes and fixes small document problems |
| Mapper | Reads one area of the code and reports what is there |

## What to do next

In a git repo, look for `.claude/dev-team.json`. If it is missing, end with `/dev-team:onboard`, otherwise with `/dev-team:start-lead`.

Explain only. Change nothing.
