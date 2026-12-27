# How we write code here

- One module, one job. `cli.py` and `hooks.py` only translate between the outside and the modules.
- Everything that refuses raises `Refused` with a sentence that says what to do next. The agent reading it has nothing else to go on.
- Decisions are made on commits, never on branch names, because a branch moves.
- Tests use real git repos through `tests/support.py`. Fake only what is outside: GitHub, the clock, usage numbers.
- A new safeguard starts with a test that plants the failure. If the safeguard is about order or timing, add it to the [model](models/integrator/Integrator.tla) with a version that breaks.
- Few comments. Names explain the code, [decision records](decisions/README.md) explain choices, [diagrams](diagrams/) explain what happens.
