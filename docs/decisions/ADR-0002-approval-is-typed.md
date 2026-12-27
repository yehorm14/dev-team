# ADR-0002: Only a typed command counts as approval, for one commit

**Status:** accepted
**Date:** 2026-12-27

## The question

High-risk work needs a person's yes. An agent that reads "looks good" somewhere can take it for approval, or run the approving command itself.

## The decision

Claude Code runs the `UserPromptExpansion` hook only when a person types a slash command. That hook is the only way to `approvals.approve`. There is no `devteam approve` command, and the guard blocks agents from calling the hook or writing the records. The yes is tied to the commit, so any later change needs a new one.

The work waits outside dev, not on it. The rest can be released meanwhile.

## Instead of

- Asking in chat. The answer has to be interpreted, and that is the weak spot.
- Asking before the work starts. The person would approve a plan, not what was built.

## What follows

Approving takes one typed line per change. Work that builds on held work has to wait too. An agent that sets out to forge a record could still find a way, so protected branches on GitHub stay a good idea.
