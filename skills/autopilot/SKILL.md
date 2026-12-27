---
name: autopilot
description: Work on a goal alone for hours, within the person's usage limits, then report. Merges verified work, sets high-risk work aside for the person. Only the person can start it.
argument-hint: "<goal>"
disable-model-invocation: true
---

# Autopilot

Goal: `$ARGUMENTS`. If it is empty, ask for one and stop.

The person is away. Read `${CLAUDE_PLUGIN_ROOT}/references/lead-playbook.md` and `${CLAUDE_PLUGIN_ROOT}/references/autopilot-playbook.md`, then follow both.

## 1. Before you start

1. `devteam doctor`. Fix what you can. Without settings, suggest `/dev-team:onboard` and stop.
2. Start the run. If it refuses, tell the person why and stop:

```bash
devteam run start --goal "<the goal>" --never-touch "${user_config.never_touch}" --pause-at "${user_config.pause_at}" --weekly-stop-at "${user_config.weekly_stop_at}"
```

If a run is already going here, take it over with `devteam run resume` and read `devteam run show`.

3. Turn the goal into tasks with criteria. Write the plan into a tracking issue, or into `docs/runs/<date>.md` if there is no GitHub remote. Ask `dev-team:senior-advisor` if the goal needs a decision that is expensive to undo.

## 2. Work

Before each new task run `devteam run next` and do what it says. Then take the task through the playbook. After each task, one line with `devteam run note "..."` and one in the tracking issue.

Held work never stops you. Pick something that doesn't build on it.

## 3. When the goal is done

`devteam run phase improve`. Then, in this order, only while `devteam run next` says go: open issues by rank, missing tests for things that exist, failing checks, small dependency updates, documents that are no longer true. New features and redesigns are not yours to build: write them up as issues labelled `proposed-by-claude`, once each.

Release after the goal, after every three merged tasks, and before you stop.

## 4. Wrap up

`devteam run phase wrapup`, let running agents finish, release what is on dev, use the handoff skill, then `devteam run phase done`.

Report in this order: what works now, what waits for the person (`devteam held`, with your recommendation for each), what was parked and why, what you propose next, and how each thing was checked.
