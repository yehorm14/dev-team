# How an approval works

High-risk work is finished and tested before anyone is asked. The approval comes from a hook that Claude Code runs only when a person types the command, so an agent has no way to reach it, and the guard blocks the detours.

```mermaid
sequenceDiagram
  participant Person
  participant Lead
  participant Integrator
  participant Merge
  participant Reports
  participant Hook
  participant Approvals
  Integrator->>Merge: devteam merge
  Merge->>Merge: write down the exact commit that is held
  Merge-->>Integrator: held, exit code 3
  Integrator-->>Lead: what waits and why
  Lead->>Lead: carry on with other tasks
  Lead->>Reports: devteam held, at the end
  Lead-->>Person: the change, the risk, the proof, the review
  Person->>Hook: types /dev-team:approve
  Hook->>Approvals: record a yes for the commit that was held
  Approvals-->>Hook: refused if the branch has moved since
  Hook-->>Lead: the person approved it
  Lead->>Integrator: merge exactly that
  Integrator->>Merge: devteam merge
  Merge->>Approvals: is this commit approved?
  %% Person = outside
  %% Lead = references/lead-playbook.md
  %% Integrator = agents/integrator.md
  %% Merge = devteam/merge.py#integrate
  %% Reports = devteam/reports.py#waiting
  %% Hook = devteam/hooks.py#_approve
  %% Approvals = devteam/approvals.py#approve
```
