---
name: approve
description: The person approves high-risk work that is held. Only the person can type this.
argument-hint: "<task> [task ...] | release"
disable-model-invocation: true
---

# Approve

The person typed this. A hook has already written down what they approved, and the result is in your context as "The person approved ..." or "Nothing was approved ...".

- Approved: start `dev-team:integrator` with those task ids, or go on with the release. The approval covers that exact commit. If the branch changes, it needs a new one.
- Nothing approved: tell the person why, and show `devteam held`.
- No such message at all: the hook did not run. Say so, and suggest `/reload-plugins`. Do not merge.
