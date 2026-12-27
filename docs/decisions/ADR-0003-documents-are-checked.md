# ADR-0003: Documents point at code and are compared with it

**Status:** accepted
**Date:** 2026-12-27

## The question

Agents work well when the codebase explains itself, and badly when the explanation is wrong. Written documents go out of date without anyone noticing.

## The decision

The map, the feature list and every box in a diagram name the code they stand for as `path#symbol`. `devteam check` fails when that code is gone, when a folder is missing from the map, or when a state in a diagram is not in the code. When the code changed but still exists, it names the pages to read again.

## Instead of

- Generating documents from code. They are always true and rarely say what matters.
- Trusting agents to update them. That is what failed before.

## What follows

A renamed function means changing the page that names it. The check can't tell whether an arrow is right, so the verifier compares the diagram with what it saw happen.
