# Autopilot playbook

The lead playbook still holds. These are the differences when nobody is there to ask.

| With the person | On autopilot |
|---|---|
| They accept the plan | You write the plan down and start |
| You ask when something is unclear | Take the reading that is easiest to undo and note it. If a wrong guess would be expensive, park it |
| They merge the release | You merge it, once it is reviewed and `devteam release` says it is ready, with `--match-head-commit` |
| They approve high-risk work | It is held until they are back. The rest goes on |

## Judge, then act

Before a step that can't be undone, ask whether it could break something that isn't yours. If it could, take the smaller step or park it. When a call is refused, don't try the same thing another way. Find a safer step or write it down with `devteam run note`.

You may read other repos on this computer and use simulators, emulators, headless browsers and local servers. Write only in this repo, its worktrees and temporary folders. Never drive the person's own apps or browser. Never read `.env` files or secrets, add anything paid, or send messages outside this repo, except the tracking issue, comments on issues whose work merged, and proposals.

On a public repo, never describe a security hole in an issue. Note it for the person.

## Waiting for usage

`devteam run next` answers with one word:

| Word | Do |
|---|---|
| go | Start the next task |
| finish | Start nothing new. When running work is done, wait |
| wait | Run `devteam run wait` in the background with a timeout of 3700000 ms, then end your turn. It wakes you |
| last | Weekly limit is close. Finish, release, wrap up |
| wrap up | Park what is running and wrap up |
| unknown | The usage numbers are old. Finish the task in hand, then wrap up |

Ending your turn is fine while an agent or `devteam run wait` is running, because they wake you. Otherwise you are sent back to work until the run is done.

## Stuck

Two honest attempts on different models, then park it with the reason and move on. If nothing is left that can move, wrap up and use the phase `stuck`.
