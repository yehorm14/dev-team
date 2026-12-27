---
name: sprint
description: Carry out an agreed list of tasks with the dev-team agents, from building to dev. Use after the person accepted a plan, or when they say "go", "run the sprint" or "build these".
argument-hint: "[task or issue numbers]"
---

# Sprint

Read `${CLAUDE_PLUGIN_ROOT}/references/lead-playbook.md` if you haven't this session. It has the steps for a task.

Work: `$ARGUMENTS`, or the plan the person just accepted. Without an agreed plan, use the start-lead skill first.

1. Make every task with `devteam task new`, then start the builders that can run together.
2. Move each task on as soon as its agent reports. Don't wait for the whole group.
3. Tell the person when something merged, was held, or is stuck. No updates in between.
4. When nothing is left to move, finish with the handoff skill, then report. Put held work last, with `devteam held` and your recommendation for each.
