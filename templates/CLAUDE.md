# <Project>

<One sentence: what it is and who uses it.>

## Where to look

- [What exists and where](docs/map.md). Look here before writing anything new.
- [How to run it and what each feature does](docs/features.md)
- [What happens at runtime](docs/diagrams/)
- [How we write code here](docs/engineering.md)
- [Why it is built this way](docs/decisions/README.md)
- [Where things stand](PROGRESS.md)

## Commands

- Install: `<command>`
- Start: `<command>`
- Test one file: `<command>`
- Everything that must pass: `devteam check`

## How work reaches main

A builder works on `task/*`. A verifier runs it. The integrator tests it together with the newest dev and merges it. High-risk work waits for a person. `main` only takes a tested release. Nobody commits to `dev` or `main` directly.

## Easy to get wrong here

- <Something the code does not show, in one line.>
