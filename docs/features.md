# Features

## Run the app

- Start: `python3 bin/devteam doctor` in a repo, or `claude --plugin-dir .` for the whole plugin
- Ready when: doctor prints one line per check, or `/dev-team:` lists the skills in Claude Code
- Stop: it ends by itself, or `/exit` in Claude Code

## What it does

### Merge a verified task

- Open: a repo with `.claude/dev-team.json` and a verified task
- Do: `devteam merge <task>`
- Expect: the checks run on the task together with dev, then "merged as" and a commit that is now the tip of dev
- Also try: a second task that only fails together with the first, a commit after the verdict, two merges at once, `git merge dev` on the task after the verdict, the same with one line changed by hand
- Code: `devteam/merge.py#integrate`
- Diagram: [From a task to dev](diagrams/task-to-dev.md)

### Hold high-risk work

- Open: a repo with a verified and reviewed task that touches a risky path
- Do: `devteam merge <task>`, type `/dev-team:approve <task>` in Claude Code, then merge again
- Expect: exit code 3 and what the person needs to decide, dev unchanged, then a normal merge after the approval
- Also try: a new commit after it was held, a new commit after the approval, an agent running `devteam approve`
- Code: `devteam/approvals.py#approve`
- Diagram: [How an approval works](diagrams/approval.md)

### Keep small findings without sending work back

- Open: a repo with a task that passed with findings that don't block
- Do: `devteam merge <task>`, `devteam findings`, then `devteam task new "Follow-ups" --findings`
- Expect: the task merges, the findings are listed with their proof, and one new task has a criterion for each
- Also try: `devteam findings` again, `devteam release` before the follow-up has merged
- Code: `devteam/findings.py#follow_up`
- Diagram: [From a task to dev](diagrams/task-to-dev.md)

### Land through a pull request on a branch GitHub wants up to date

- Open: a repo with `"land": "pr"`, a verified task, and a dev that moved since the task started
- Do: `devteam merge <task>`
- Expect: when GitHub refuses the task as it is, the program puts the task with the newest dev in it on the pull request and merges that, with exactly the files it tested
- Also try: GitHub checks that are still running, a task the person approved before dev moved
- Code: `devteam/landing.py#land`
- Diagram: [From a task to dev](diagrams/task-to-dev.md)

### Notice tests that check less

- Open: a task branch that deletes a test, leaves a test file without checks, or adds a skip
- Do: `devteam merge <task>`
- Expect: it is refused until it has a second review, then held for the person, with what was taken away
- Also try: move tests to another file, rename a test file, delete test data
- Code: `devteam/weakened.py#reasons`
- Diagram: [From a task to dev](diagrams/task-to-dev.md)

### Check a repo

- Open: a task branch with everything committed
- Do: `devteam check`
- Expect: one line per check, each problem with the file and what to do, and pages to read again
- Also try: rename a function that a diagram names, add a comment, leave a folder off the map
- Code: `devteam/checks.py#run_all`
- Diagram: [From a task to dev](diagrams/task-to-dev.md)

### Keep Claude's name off the work

- Open: a task branch in an onboarded repo
- Do: let an agent commit with a "Co-Authored-By: Claude" line, or as noreply@anthropic.com
- Expect: the guard stops the command and says what to leave out. `devteam check` and `devteam merge` refuse a commit that got through
- Also try: a pull request text from a file, `"credit_claude": true` in the settings, old commits on dev that have the line
- Code: `devteam/credit.py#problems`
- Diagram: [From a task to dev](diagrams/task-to-dev.md)

### Prove a design

- Open: a repo with a model in `docs/models/`
- Do: `devteam model run <name>`
- Expect: the rule holds in all states, and each broken version breaks
- Also try: a rule that is false, a model with a typing mistake, a change to the code it describes
- Code: `devteam/models.py#run`
- Diagram: none, because it is one program that calls another and reads the answer

### Release

- Open: a repo where dev is ahead of main and a reviewer looked at the whole difference
- Do: `devteam release`
- Expect: "ready", the commit, and a text that lists each task with what was checked
- Also try: a commit made straight on dev, a broken dev
- Code: `devteam/release.py#prepare`
- Diagram: none, because it takes the same steps as a merge, without the landing

### Run alone

- Open: Claude Code in an onboarded repo, with the usage status line on
- Do: `/dev-team:autopilot <goal>`
- Expect: tasks move without questions, it waits when usage is full, and it ends with a report
- Also try: no `never_touch` setting, `devteam run stop` in a terminal
- Code: `devteam/autopilot.py#on_stop`
- Diagram: [How autopilot keeps going](diagrams/autopilot.md)
