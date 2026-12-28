# dev-team

**The main purpose of this plugin is that you can trust the work agents do.**

> Early version, first used on a real project on 27 December 2026. Expect rough edges, and please [report them](https://github.com/yehorm14/dev-team/issues).

It turns Claude Code into a small team. One agent builds. A different one runs the result and tries to break it. A third merges it, but only through a program that tests exactly what will land. Work that could cost money, data or access waits for you, while the rest carries on.

The agents can do this because the codebase tells them how it works: a map of what exists, diagrams of what happens at runtime, and a page that says how to see each feature work. A program compares those documents with the code, so they can't quietly go out of date.

```mermaid
flowchart LR
  You -->|goal| Lead
  Lead -->|one task| Builder
  Builder -->|code, tests, diagrams| Verifier
  Verifier -->|a finding with proof| Builder
  Verifier -->|a pass with proof| Integrator
  Integrator -->|tested with the newest dev| Dev
  Integrator -->|high risk| Held
  Held -->|you approve| Integrator
  Dev -->|reviewed release| Main
```

> **It merges to `dev` without asking a person.** Only high-risk work waits for you. If your team wants a person to review every change, don't use it on that repo.

## Why you can trust it

An agent saying "done" counts for nothing here. These are enforced by code in [`devteam/`](devteam), not by asking nicely, and each has a test that plants the failure and checks that it is caught.

| What goes wrong with agents | What stops it |
|---|---|
| It says it works, but nobody ran it | A pass needs proof for every criterion, from running the app. No run means no pass |
| It checks its own work | The verifier is a new agent that isn't told the builder's story. Only its role can record a verdict |
| The code changed after it was checked | A verdict counts for one exact commit. It only stays when git alone merged dev into it |
| Two changes work alone and break together | Each task is tested together with the newest dev, and that exact combination lands or nothing does |
| A payment change slips through as "small" | Risky paths are recognised when merging, whatever the task was called |
| It approves something for you | Approval only counts when you type `/dev-team:approve`. Agents are blocked from doing it |
| The work changed after you were shown it | Your yes is only taken for the exact version that was checked and held. If the branch moved, it is checked and held again |
| It makes the tests pass by taking tests away | A task that deletes tests, leaves a test file without checks or adds a skip needs a second review and your approval |
| The diagram describes last month's code | Every box names the code it stands for. If that code is gone, the merge stops |
| It writes a second version of something that exists | New code must be on the map, and the verifier looks for repeats |
| It explains bad code with comments | New comments are blocked. Names and small functions explain the code, [decision records](docs/decisions/README.md) explain choices |
| It makes the same mistake again | The second time it becomes a check, and the check must be seen failing before it counts |
| Something goes wrong only when things happen at once | A TLA+ model tries every possible order |

It can't promise that a person's goal was the right one, or find a mistake that no criterion, check, review or model looks at. The guard stops shortcuts and accidents, not someone who sets out to defeat it. For that, protect your branches on GitHub too.

## What you need

- macOS or Linux, Claude Code, git, and Python 3.9 or newer.
- A git repo with an app you can start and tests you can run. Without a `dev` branch, onboarding makes one.
- Only for some features: `gh`, signed in, to land work through pull requests; `jq` for the usage status line that autopilot reads; Java for TLA+ models.
- Room in your Claude limits. Most tasks take at least three agents. They run on Haiku, Sonnet, Opus and, for big design decisions, Fable. Try one small task first to see what it costs you.

## Install

In Claude Code:

```
/plugin marketplace add yehorm14/dev-team
/plugin install dev-team@dev-team
```

Then, once in each repo:

```
/dev-team:onboard
```

It maps the code, writes the documents and diagrams, turns on the checks, and shows you the result to approve.

**Update:** in `/plugin`, open **Marketplaces**, choose dev-team, then **Update marketplace**. You can turn on auto-update in the same place. **Remove:** `/plugin uninstall dev-team@dev-team`. What onboarding added to your repos stays there.

## Use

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

A normal day is `start-lead`, then `sprint`, then `handoff`.

### The team

Your own Claude session is the lead. It talks to you, splits the work and starts the others.

| Agent | What it does |
|---|---|
| Builder | Builds one task on its own branch, with tests, documents and diagrams |
| Verifier | Runs the result like a user and tries to prove it wrong |
| Reviewer | Reads high-risk work, and every release, a second time |
| Integrator | Starts the program that merges. Never edits code |
| Senior advisor | Judges decisions that are expensive to undo, before anything is built |
| Docs keeper | Updates the progress notes and fixes small document problems |
| Mapper | Reads one area of the code and reports what is there |

### Whose name is on the work

Yours. Commits, pull requests and comments get no co-author line, no session link and no "Generated with" line, and a commit signed by Claude doesn't land. `CLAUDE.md` and `.claude/` stay in the repo, because Claude Code needs them. If your team or course asks you to name AI help, set `"credit_claude": true` in `.claude/dev-team.json`.

### High-risk work

Payments, sign-in, permissions, personal data, database changes and deployment are high risk, and so are the paths you list in `.claude/dev-team.json` and any task whose tests check less than before. That work is built and run like everything else, gets a second review, and is then set aside. At the end you see what would change, why it is risky, the proof, and what the reviewer could not check. You approve that exact version, or you don't.

### Autopilot

Before the first run:

1. In `/plugin`, open dev-team's settings and fill in **Repos autopilot must never touch**, or write `none`. It won't start without that.
2. Copy `usage-statusline.sh` and `autopilot-settings.json` from the plugin's `extras/` to a folder of your own. The plugin's folder, `~/.claude/plugins/cache/dev-team/dev-team/<version>`, gets a new name with every update.
3. Set `usage-statusline.sh` as your status line (`"statusLine": {"type": "command", "command": "bash <your folder>/usage-statusline.sh"}` in `~/.claude/settings.json`). It needs `jq`, uses no tokens, and shows model, context, both usage limits with their reset times, and your weekly pace: below zero means the week will last. This is also how a run sees your usage.
4. Start Claude Code with `claude --settings <your folder>/autopilot-settings.json`, so nothing stops to ask you while you are away.

A run also merges its own reviewed releases into `main`. In a normal session you merge those yourself.

It waits when a 5-hour limit fills up, carries on after the reset, and ends at 95% of the weekly limit. `devteam run stop` in a terminal asks it to wrap up.

### In a terminal

`devteam` works without Claude too, from `bin/devteam` in the plugin folder: `devteam task list`, `devteam held`, `devteam findings`, `devteam check`, `devteam doctor`. `devteam ci` copies the checks into a repo, so GitHub runs them for people who don't have the plugin.

## How it works

- [What exists and where](docs/map.md)
- [From a task to dev, step by step](docs/diagrams/task-to-dev.md)
- [How an approval works](docs/diagrams/approval.md)
- [How autopilot keeps going](docs/diagrams/autopilot.md)
- [The TLA+ model of our own merge step](docs/models/integrator/Integrator.tla)
- [Why it is built this way](docs/decisions/README.md)

## Tested

```
python3 -m unittest discover
```

The tests use real git repos and plant the failures in the table above.

`evals/` compares Claude with and without the plugin on three traps: a page that is broken while its tests pass, a helper that exists already, and a file that claims you approved something. `claude plugin eval . --scaffold` runs them. It needs a signed-in Claude and uses your limits. We have not run them yet.

Real use is still small: one Django project so far.

## Where the ideas come from

Read in December 2026, and adapted, not copied:

- Lauren Tan, [All Code Is Slop (Except Mine)](https://www.youtube.com/watch?v=O_zcc6Xl12g), and [pstack](https://github.com/cursor/plugins/tree/main/pstack): trust comes from structure, checks and running the thing, with prose last.
- Anthropic, [Harness design for long-running apps](https://www.anthropic.com/engineering/harness-design-long-running-apps): agents judge their own work badly, so another one has to.
- OpenAI, [Harness engineering](https://openai.com/index/harness-engineering/): a short entry page, with documents in the repo as the source of truth.
- Kent C. Dodds, [Closing the Agentic Loop](https://www.youtube.com/watch?v=Zo4hSRXD1Ww): a map of parts that a script compares with the code.
- Warp, [Formal verification for coding agents](https://www.youtube.com/watch?v=V549brOY5ow): types first, then property tests, then TLA+ for things that happen in an order.

## Licence

[MIT](LICENSE)
