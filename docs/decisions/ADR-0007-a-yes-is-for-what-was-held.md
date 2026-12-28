# ADR-0007: A yes is only taken for the version that was held

**Status:** accepted
**Date:** 2026-12-28

## The question

[ADR-0002](ADR-0002-approval-is-typed.md) ties a person's yes to one commit. Up to 1.2.0 that commit was wherever the task's branch stood when the person typed the command. If the branch moved after the work was held and shown, the yes went to a commit that nobody had checked and the person had never seen. A verdict and a review from agents were then enough to land it.

## The decision

When the integrator holds a task, it writes down the commit it held. `/dev-team:approve` is only taken while the branch is still at that commit. Otherwise nothing is approved, and the answer says to merge again, so that the new version is verified, reviewed, tested with dev and held before the person is asked. `devteam held` shows the held commit, and says so when the branch has moved.

The [model](../models/integrator/Integrator.tla) has the same rule, and a version without it that breaks.

## Instead of

- Checking only that the branch has a verdict and a review when the person types. That closes the hole, but the person could still approve a commit that was never tested together with dev or shown to them.
- Approving the held commit even though the branch moved. The merge needs a yes for the newest commit, so that yes would be worth nothing and would look like it worked.

## What follows

A task that was held by 1.2.0 or older has no held commit on record. It has to be merged once more before it can be approved.
