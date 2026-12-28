# ADR-0010: Work that passed is not sent back for small findings

**Status:** accepted
**Date:** 2026-12-28

## The question

A verifier may pass a task and still report findings that don't block. In the first real project the lead sent such findings back to the builder each time. Every fix made a new commit, and every new commit needed a new verifier. Eleven passes carried about thirty small findings.

## The decision

A pass means merge. The program says so when it records the pass, and keeps the findings. `devteam findings` lists the ones nobody was asked to fix, with their proof. `devteam task new "..." --findings` makes one follow-up task with a criterion for each, which is built and verified like any other task. The person sees them when approving held work, and a release names every one that is not fixed in it.

## Instead of

- Fixing before merging. One extra verifier run per round, for things the verifier itself judged small.
- Dropping them. Then the verifier's work is lost and nobody decides.
- A follow-up task for each finding. Thirty tasks cost more than the faults.

## What follows

Dev can hold small faults that are known and written down, until the follow-up lands. Whether something is small is still the verifier's call: if it should not reach dev, it blocks, and the task fails.
