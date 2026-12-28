# ADR-0006: Work carries the person's name, not Claude's

**Status:** accepted
**Date:** 2026-12-28

## The question

Claude Code adds a co-author line, a "Generated with" line and sometimes a session link to commits and pull requests. In cloud sessions it is also the author. The person answers for the work and wants their own name on it.

## The decision

Onboarding turns these lines off in `.claude/settings.json`. The guard stops a commit, pull request or comment that still has one, and a commit signed as noreply@anthropic.com. `devteam merge` refuses commits that got through another way. Only commits that dev doesn't have yet are looked at.

A repo whose team wants AI help named sets `"credit_claude": true`.

## Instead of

- Only the setting. Cloud sessions with several repos don't read it, and an agent can still type the line.
- Removing the lines while merging. The commit that lands would not be the one that was verified.

## What follows

`CLAUDE.md`, `.claude/` and the `Dev-Team-` lines in merge commits stay, because Claude Code and the release check read them. A task that was verified with such a line has to be committed and verified again.
