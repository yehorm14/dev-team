---
name: model
description: Prove a design with TLA+ before building it, or keep an existing model true. Use when several things happen at once, or steps can repeat, stop halfway or arrive out of order, and a mistake would cost money, data or access. Not for ordinary logic, where tests are better.
argument-hint: "[what must never go wrong]"
---

# Prove a design with TLA+

A model is a small copy of the design that a computer walks through in every possible order. Tests try the orders you thought of. This tries all of them.

What must hold: `$ARGUMENTS`

## 1. One sentence first

Write the rule in plain words: "An order is never charged twice, even if the browser retries and the server restarts." Show the person that sentence. A proof of the wrong rule is worth nothing.

## 2. Is it worth it?

Yes for retries, queues, locks, caches, payments, permissions that change, offline sync, and state shared by several workers. No for calculations and formatting: use property tests with the stack's own library.

## 3. Write it

Copy `${CLAUDE_PLUGIN_ROOT}/skills/model/example/` to `docs/models/<name>/`. A larger one is in `${CLAUDE_PLUGIN_ROOT}/docs/models/integrator/`.

- `<Name>.tla`: the state, and one action per thing that can happen. Always include the bad luck: a crash between two steps, a retry, two at once, a message that arrives late.
- `<Name>.cfg`: small numbers. Two of each thing finds nearly every mistake.
- `break-<safeguard>.cfg`: the same, with one safeguard switched off. The rule must then fail. This shows the model can fail at all.
- `model.json`: the rule, the files, and in `code` the `path#symbol` that carries each step.

## 4. Run it

`devteam model run <name>` checks the rule, then every broken version. It downloads the checker once and needs Java.

- **The rule fails**: it prints the steps that lead there. First make those steps happen in the real app or a test. If you can't, the model is wrong, not the code. Then fix the design.
- **A broken version passes**: the model misses that safeguard. Fix the model.
- **Too slow**: smaller numbers, or fewer details.

## 5. Keep it true

`devteam check` stops when code named in `code` changes. Read that code and the model again. Change the model if the design changed. Then run it with `--still-true "why it still matches"`; the verifier reads that sentence.

Each safeguard in the model also needs a test in the real code. The model proves the design, the test proves that the code follows it.
