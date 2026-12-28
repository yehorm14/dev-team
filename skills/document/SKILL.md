---
name: document
description: Write or refresh the documents and diagrams of a dev-team repo so agents and people can trust them. Use when onboarding, when devteam check reports missing or outdated documents, or when someone asks for a runtime diagram.
argument-hint: "[part or feature]"
---

# Document the codebase

The documents are what lets an agent do good work without asking. `devteam check` compares them with the code, so a page that no longer matches stops a merge.

| Page | Answers | Checked |
|---|---|---|
| `CLAUDE.md` | How to work here, in under 100 lines, with links | Length, links |
| `docs/map.md` | What parts exist, what already does the job | Every code folder is on it, every `path#symbol` exists |
| `docs/diagrams/*.md` | What happens at runtime, in what order | Every box points at real code, at least one sequence diagram |
| `docs/features.md` | How to start the app and see each feature work | Every feature has all its lines |
| `docs/decisions/` | Why it is built this way | Listed, with a status |
| `docs/engineering.md` | How code is written here | Links |

Templates are in `${CLAUDE_PLUGIN_ROOT}/templates/docs/`. Copy the shape, then replace every line.

## Which diagram

- **Sequence diagram** for each thing a user can do that crosses parts. This is the runtime view, and the most useful one. Show the failure path too when it matters.
- **State diagram** for anything that moves through stages.
- **Flowchart** for how the parts fit together. One is enough.
- **Entity diagram** for the database.

One question per diagram, at most about ten boxes. Two or three sentences above it say what to notice.

## Tie each box to code

```mermaid
sequenceDiagram
  participant Shopper
  participant Checkout
  participant Bank
  Shopper->>Checkout: pay
  Checkout->>Bank: charge once, with the order number
  Bank-->>Checkout: accepted
  %% Shopper = outside
  %% Checkout = src/checkout/pay.ts#payOrder
  %% Bank = outside
```

`outside` is for people and services that are not in the repo. In a state diagram, `%% * = src/order.ts` covers every state, and each state name must appear in that file.

## Write what is true

A page never says which agent or model wrote it. Follow the real calls, or better, run the feature and watch. Never draw a step you have not seen. If the code is confusing to draw, that is a finding: put it on the task list.

Put knowledge where it is checked: a rule in a check, a choice in a decision record, a step in a diagram. Prose is the last place for it, and a code comment is not a place for it at all.
