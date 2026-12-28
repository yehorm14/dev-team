# Map

| Part | What it does | Code | Tests |
|---|---|---|---|
| Command line | Turns `devteam ...` into calls to the parts below | `devteam/cli.py#main`, `devteam/__main__.py`, `bin/devteam` | `tests/test_cli.py` |
| Hooks | Answers Claude Code: before a command, on a typed approval, when a turn ends | `devteam/hooks.py#answer` | `tests/test_cli.py` |
| Guard | Which commands are never allowed, and which role may do what | `devteam/guard.py#reason_to_block` | `tests/test_guard.py` |
| Command parser | Finds every command inside a shell line | `devteam/commandline.py#simple_commands` | `tests/test_guard.py` |
| Tasks | A piece of work, its branch, criteria and risk | `devteam/tasks.py#create` | `tests/test_verdicts.py` |
| Verdicts | Accepts a pass only with proof for that commit. Second reviews. Which verdict counts after dev was merged in | `devteam/verdicts.py#record`, `devteam/verdicts.py#verdict_of` | `tests/test_verdicts.py`, `tests/test_merge.py` |
| Findings | Keeps what a verifier found and let pass, for one follow-up task | `devteam/findings.py#waiting` | `tests/test_findings.py` |
| Approvals | A person's yes to the exact commit that was held | `devteam/approvals.py#approve` | `tests/test_merge.py` |
| Weakened tests | Notices a task whose tests check less than before | `devteam/weakened.py#reasons` | `tests/test_weakened.py` |
| Merge | Decides whether a task may land, is held or is refused | `devteam/merge.py#integrate` | `tests/test_merge.py` |
| Combined code | The one folder where a task and the newest dev are tested together | `devteam/combined.py#merge` | `tests/test_merge.py` |
| Landing | Moves the shared branch, only if nobody moved it since the test | `devteam/landing.py#land`, `devteam/integration.py#tip` | `tests/test_merge.py` |
| Release | Decides whether dev may go to main | `devteam/release.py#prepare` | `tests/test_release.py` |
| Reports | What the person reads about held work and releases | `devteam/reports.py#waiting` | `tests/test_release.py` |
| Checks | Runs all checks, quick ones first | `devteam/checks.py#run_all`, `devteam/shell.py#run` | `tests/test_cli.py` |
| Documents | Compares the map, diagrams, features and decisions with the code | `devteam/docs.py#problems` | `tests/test_docs.py` |
| Diagrams | Reads Mermaid | `devteam/mermaid.py#diagrams_in` | `tests/test_docs.py` |
| Code references | Finds `path#symbol`, and notices when it changed | `devteam/coderefs.py#problem_with` | `tests/test_docs.py` |
| Comments | Finds new comments that the code should say by itself | `devteam/comments.py#problems` | `tests/test_comments.py` |
| Credit | Finds commits and texts that name Claude as an author | `devteam/credit.py#problems` | `tests/test_credit.py` |
| Rules | Checks made from past mistakes, each seen failing once | `devteam/rules.py#prove` | `tests/test_rules.py` |
| Models | TLA+ models, their broken versions, and the code they describe | `devteam/models.py#run`, `devteam/tlc.py#check` | `tests/test_models.py` |
| Autopilot | What a run may do now, given usage and progress | `devteam/autopilot.py#advice` | `tests/test_autopilot.py` |
| Settings | Reads `.claude/dev-team.json` | `devteam/config.py#load`, `devteam/paths.py#matches` | `tests/test_merge.py` |
| Records | Saves tasks, verdicts and approvals in `.git/devteam`. The merge lock | `devteam/store.py#Store` | `tests/test_merge.py` |
| Git | Runs git | `devteam/git.py#Git`, `devteam/errors.py#Refused` | `tests/test_merge.py` |
| Health check | Says what is missing in a repo | `devteam/doctor.py#examine` | `tests/test_cli.py` |
| GitHub checks | Copies the checks into a repo | `devteam/ci.py#install` | `tests/test_cli.py` |
| Usage status line | Shows usage, and saves it for autopilot | `extras/usage-statusline.sh` | `tests/test_autopilot.py` |

The instructions for Claude are in `agents/`, `skills/` and `references/`. What onboarding copies into a repo is in `templates/`.
