---
name: handoff
description: Leave a dev-team repo so that a fresh session, or a teammate, can carry on from the files alone. Use at the end of a session, or when the person says "wrap up" or "hand off".
---

# Hand off

1. `devteam task list`. Every task is merged, held, parked with a reason, or named as unfinished. Commit and push unfinished branches.
2. `devteam task new "Session notes <date>" --kind docs`. Give `dev-team:docs-keeper` the id and the facts: what merged, what waits and for whom, decisions, and the next one to three tasks. A docs task that changes only prose needs no verifier.
3. `dev-team:integrator` merges it.
4. Remove the worktrees of merged tasks.
5. Tell the person where things stand in a few lines, with `devteam held` last if anything waits.
