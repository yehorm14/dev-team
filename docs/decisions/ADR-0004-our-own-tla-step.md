# ADR-0004: We run TLA+ ourselves

**Status:** accepted
**Date:** 2026-12-27

## The question

Some mistakes only show when things happen in an unlucky order. Tests rarely hit that order. We wanted formal checking that works for a teammate without extra setup.

## The decision

`devteam model run` downloads the official TLA+ checker, compares its checksum, and runs it. A model must come with broken versions that fail, because a model that can't fail proves nothing. It names the code it describes, and goes stale when that code changes.

## Instead of

- An existing plugin for formal checking. It is good, but its licence means we can't build on its code, and requiring it would stop ours from loading where it is missing.
- Lean. It proves more, about the code itself, and costs far more effort. Worth it for a single hard algorithm, and nothing here prevents that.

## What follows

It needs Java, but only on the computer that runs a model. A model proves the design, so each safeguard still needs a test in the code.
