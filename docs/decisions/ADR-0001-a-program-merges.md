# ADR-0001: A program merges, an agent only starts it

**Status:** accepted
**Date:** 2026-12-27

## The question

Version 0.x told the lead agent when it was allowed to merge. That is a request, and an agent under pressure can talk itself past a request. It also merged each task without testing it together with the others.

## The decision

`devteam merge` makes every decision that can be made by a rule: is there a verdict for this commit, is it risky, does the combination pass, did dev move. The integrator agent starts it and explains the answer. A guard stops every other way to move a shared branch.

## Instead of

- GitHub's merge queue. It does the same job well, but not for private repos on a free plan, and it knows nothing about verdicts or risk. Repos that have it can set `land` to `pr`.
- An integrator agent that resolves conflicts. Then the code that lands is code nobody verified.

## What follows

Every task pays for one more run of the checks. A conflict costs a round trip to the builder and a new verdict.
