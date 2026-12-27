# How we write code here

The parts a program can check are checks. This page holds the rest. Change it to fit this project.

## Reuse first

- Look on [the map](map.md) before writing something new. A second way of doing the same thing is a bug.
- Follow the pattern of the nearest similar code. If that pattern is bad, change it everywhere in its own task.
- A new dependency needs a decision record.

## Code explains itself

- Names say what a thing means to the user or the business. Functions do one thing.
- Few comments: licences, tool directives, public API text, and links to an outside bug or spec. `devteam check` blocks the rest.
- Why something is built a certain way goes in a [decision record](decisions/README.md). What happens at runtime goes in a [diagram](diagrams/).

## No shortcuts

- Fix the cause, not the place where it shows.
- Errors are handled where something can be done about them, and are never swallowed.
- No special cases that exist only to make a test pass. No code that nothing uses.

## Tests

- A test fails when the feature is taken out. Otherwise it is not a test.
- Test what a user or caller sees, not how it works inside.
- Rules that hold for any input get a property test.
- Something that can go wrong only when things happen at once gets a TLA+ model in `docs/models/`.

## Mistakes

The second time the same mistake is found, it becomes a check, listed in `docs/rules.json`.
