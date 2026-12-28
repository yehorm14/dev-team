---
name: onboard
description: Set up a repo for dev-team, or upgrade one set up with version 0.x. Maps the code, writes the documents and diagrams, and turns on the checks. Use once per repo.
argument-hint: "[anything the team should know]"
disable-model-invocation: true
---

# Onboard this repo

Notes from the person: `$ARGUMENTS`

## 1. Look

- `git status` must be clean. Note the default branch, whether `dev` exists, the remote, and who else works here.
- Read `CONTRIBUTING.md` and any team rules on agents. Where they are stricter than this plugin, they win. If a person must review every change before it merges, stop and say so: the integrator merges without one.
- If `.claude/dev-team.env` exists, this repo used version 0.x. Keep its documents, carry `TEST_COMMAND` over, and delete that file and `.claude/autopilot/` in this change.
- Run the app, the tests, the linter and the type checker yourself. Write down the exact commands and what fails today.

## 2. Ask once

Ask the person in one message, with your best guess for each:

- What are the one to three parts where a mistake would hurt most?
- How should work land: `push` (the integrator pushes dev), `pr` (through pull requests, for protected branches) or `local` (no remote)?
- Is there anything the code doesn't show, such as a deployment that follows a branch?

## 3. Map

Start one `dev-team:mapper` per area, together. In a large repo, begin with the areas that matter most and set `source_dirs` to what you covered. Widen it later.

## 4. Set up

Create `dev` from the default branch if it is missing, and push it if there is a remote. Then `devteam task new "Onboard dev-team" --criterion "The app starts and stops as docs/features.md says" --criterion "Each diagram matches what happens when the feature runs"`, and switch to the task branch in a worktree.

- `.claude/dev-team.json` from `${CLAUDE_PLUGIN_ROOT}/templates/dev-team.json`. `checks` are the commands that must pass before anything merges, quickest first. `high_risk_paths` come from the person's answer.
- Documents with the document skill. Keep a `CLAUDE.md` that exists and add what is missing. If `docs/map.md` is already about something else, rename it first.
- Checks for structure, using the stack's own tools: strict types, a linter, and rules for which part may use which (dependency-cruiser, import-linter, ArchUnit or similar). Start with rules that pass today. Existing problems become tasks, not a wall of errors.
- `devteam ci` if the repo is on GitHub, so people without the plugin get the same checks. Add the language setup to the workflow it writes.
- `.claude/worktrees/` in `.gitignore`.
- In `.claude/settings.json`: `"attribution": {"commit": "", "pr": "", "sessionUrl": false}`, so work carries no credit to Claude. If the team's rules want AI help named, leave that out and set `"credit_claude": true` in `.claude/dev-team.json`.

## 5. Prove it

`devteam check` and `devteam doctor` until both are clean. Then `dev-team:verifier`, `dev-team:reviewer` and `dev-team:integrator` as for any task. It is held because it changes how agents work here, so show the person what will change and let them type `/dev-team:approve onboard-dev-team`.

When it has merged, switch this checkout to `dev`, where the settings now are.

Then report: what the project is, the three worst problems you found, and what you would do first.
