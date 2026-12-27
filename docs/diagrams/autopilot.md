# How autopilot keeps going

Claude Code asks the Stop hook every time the lead wants to end its turn. The hook lets it stop only when the run is over, when an agent or the waiting timer will wake it, or when three nudges in a row changed nothing.

```mermaid
sequenceDiagram
  participant Person
  participant Lead
  participant Autopilot
  participant StatusLine
  participant Hook
  Person->>Lead: /dev-team:autopilot with a goal
  Lead->>Autopilot: devteam run start
  Autopilot->>StatusLine: can I see usage?
  loop until the goal is done
    Lead->>Autopilot: devteam run next
    Autopilot-->>Lead: go, finish, wait or wrap up
    Lead->>Hook: wants to end its turn
    Hook->>Autopilot: may it stop?
    Autopilot-->>Hook: only if something will wake it
    Hook-->>Lead: carry on, or rest
  end
  Lead->>Autopilot: devteam run phase done
  Lead-->>Person: what works, what waits, what was parked
  %% Person = outside
  %% Lead = skills/autopilot/SKILL.md
  %% Autopilot = devteam/autopilot.py#on_stop
  %% StatusLine = extras/usage-statusline.sh
  %% Hook = devteam/hooks.py#_stop
```
