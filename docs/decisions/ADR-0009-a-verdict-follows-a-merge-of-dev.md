# ADR-0009: A verdict follows git's own merge of dev, an approval does not

**Status:** accepted
**Date:** 2026-12-28

## The question

A verdict counts for one exact commit. In the first real project, GitHub wanted every branch up to date before merging. So each time dev moved, a builder merged dev into the task, that made a new commit, and a new verifier ran for 6 to 40 minutes. Five of fourteen verifier runs were such repeats after a pass, and four of them found nothing. High-risk work was worse: the lead kept dev still for hours, so that one approved task would not need a second approval.

Landing by push never had this problem. It lands the task merged with the newest dev, on the verdict for the task.

## The decision

A verdict and a second review also count for a commit that is only git's own merge of dev into the commit they were given for. The program checks that itself: the commit has two parents, the second is already part of dev, and its files are exactly what git produces when it merges the two alone. One line changed by hand on the way, or a merge of work that dev does not have, and the verdict is gone. A newer verdict or review always wins over an older one.

When landing through a pull request, the program now does that merge itself if GitHub refuses the task as it is. It puts the task with the newest dev in it on the pull request, holding exactly the files it just tested, and merges that. The task's own branch stays where it was, so its verdict, review and approval still fit. If GitHub is still running its checks, the next try uses the same commit again.

A person's approval is not carried along. It stays with the exact commit that was held ([ADR-0007](ADR-0007-a-yes-is-for-what-was-held.md)).

## Instead of

- Rebasing the task. That rewrites the verified commits, so nothing can be compared.
- Trusting any merge commit. A conflict solved by hand is new code.
- Carrying the approval too. The person said yes to something they were shown, and what a builder did afterwards is not that.

## What follows

Nothing lands that landing by push would not already land, because the combination is tested with the newest dev either way. Comparing the files needs git 2.38 or newer. With an older git the verdict simply does not carry.

The pull request path was tested against a stand-in for GitHub, not yet against GitHub itself. If GitHub refuses the bare task, the program now tries once more with dev brought in, where it used to stop.
