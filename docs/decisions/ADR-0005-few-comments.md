# ADR-0005: New comments are blocked, with few exceptions

**Status:** accepted
**Date:** 2026-12-27

## The question

Agents write many comments. Most repeat the code, and the rest go out of date and mislead the next agent.

## The decision

`devteam check` reports comments that a branch adds. Allowed are licences, tool directives, public API text, and comments with a link to an outside bug or specification. Existing comments are left alone.

## Instead of

- Asking for fewer comments. Models agree and then write them.
- Blocking all of them. Some facts really live outside the code, and the link says where.

## What follows

Code that needs explaining gets better names or smaller functions. Reasons go in a decision record. A repo that wants comments sets `"comments": "off"`.
