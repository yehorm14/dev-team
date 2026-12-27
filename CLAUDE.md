# dev-team

A Claude Code plugin whose main purpose is that you can trust the work agents do.

## Where to look

- [What exists and where](docs/map.md). Look here before writing anything new.
- [How to run it and what each feature does](docs/features.md)
- [What happens at runtime](docs/diagrams/)
- [How we write code here](docs/engineering.md)
- [Why it is built this way](docs/decisions/README.md)

## Commands

- Test one file: `python3 -m unittest tests.test_merge`
- Everything that must pass: `python3 bin/devteam check`
- Try it in Claude Code: `claude --plugin-dir .`

## Easy to get wrong here

- Python 3.9 is the oldest version we support, because Macs ship it. Standard library only.
- The program decides, the instructions explain. Something that must never happen belongs in `devteam/` with a test, not in a skill.
- `tests/test_plugin.py` compares every `devteam` command in the instructions with the real program, and keeps the instructions short.
- `devteam/approvals.py` may only be reached from the hook that fires when a person types `/dev-team:approve`.
