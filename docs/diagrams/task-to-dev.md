# From a task to dev

What happens to one normal task. Every arrow into Records is written by the program, not by an agent. The two places where things can go wrong unnoticed are covered by the last steps: the task is tested together with the newest dev, and dev must not have moved in the meantime.

```mermaid
sequenceDiagram
  participant Lead
  participant Tasks
  participant Builder
  participant Verifier
  participant Verdicts
  participant Integrator
  participant Merge
  participant Credit
  participant Weakened
  participant Combined
  participant Checks
  participant Landing
  participant Records
  participant Findings
  Lead->>Tasks: devteam task new
  Tasks->>Records: task, and a branch from the newest dev
  Lead->>Builder: build this task
  Builder->>Checks: devteam check
  Lead->>Verifier: verify this task
  Verifier->>Verdicts: devteam verdict, with proof
  Verdicts->>Records: a pass for this exact commit
  Verdicts-->>Lead: passed, small findings are kept, merge it
  Lead->>Integrator: merge this task
  Integrator->>Merge: devteam merge
  Merge->>Credit: no commit names Claude
  Merge->>Weakened: do its tests still check as much?
  Merge->>Records: take the lock
  Merge->>Verdicts: the verdict for this commit, or for what it was before git merged dev in
  Merge->>Combined: the task on top of the newest dev
  Merge->>Checks: run everything on the combination
  Merge->>Landing: land exactly this commit
  alt dev moved since the test
    Landing-->>Merge: start again from the new dev
  else dev is still the same
    Landing-->>Merge: dev is now the tested commit
    Merge->>Records: merged, give the lock back
  end
  Lead->>Findings: devteam findings, when the rest is merged
  Findings->>Tasks: one follow-up task for all of them
  %% Lead = references/lead-playbook.md
  %% Tasks = devteam/tasks.py#create
  %% Builder = agents/builder.md
  %% Verifier = agents/verifier.md
  %% Verdicts = devteam/verdicts.py#record
  %% Integrator = agents/integrator.md
  %% Merge = devteam/merge.py#integrate
  %% Credit = devteam/credit.py#problems
  %% Weakened = devteam/weakened.py#reasons
  %% Combined = devteam/combined.py#merge
  %% Checks = devteam/checks.py#run_all
  %% Landing = devteam/landing.py#land
  %% Records = devteam/store.py#Store
  %% Findings = devteam/findings.py#waiting
```

## Where a task can be

A fail with proof leaves a task in `building`, back with its builder. The third one parks it.

```mermaid
stateDiagram-v2
  [*] --> building
  building --> verified: a pass with proof
  building --> parked: a third fail
  verified --> building: a reviewer said no
  verified --> held: high risk, not approved
  held --> merged: the person approved
  verified --> merged: tested with dev
  merged --> [*]
  %% * = devteam/tasks.py#Task
  %% building = devteam/tasks.py#Task
  %% verified = devteam/verdicts.py#_record_pass
  %% parked = devteam/verdicts.py#_record_fail
  %% held = devteam/merge.py#_hold
  %% merged = devteam/merge.py#_attempt
```
