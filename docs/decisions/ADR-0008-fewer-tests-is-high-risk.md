# ADR-0008: A task whose tests check less is high risk

**Status:** accepted
**Date:** 2026-12-28

## The question

Every check runs the repo's own tests, so the tests are what the checks are worth. A builder that can't make a test pass can delete it, empty it or skip it, and every check stays green. Up to 1.2.0 nothing in the program looked.

## The decision

When merging, the program compares the test files a task changes with what they were where the task left dev. The task is high risk when, over all of those files together, there are fewer tests or more skipped ones, when a test file that had checks is left with none, or when a test file is taken away and its tests did not move somewhere else. It then needs a second review and the person's approval like any other high-risk work, and the reason names the files.

## Instead of

- Refusing the merge. Removing a test is sometimes right, for example when the feature goes. A person can tell, the program can't.
- Counting every lost assertion. Tidying tests changes those counts all the time, and work that is held for no reason teaches people to approve without reading.
- Mutation testing. It measures what the tests are really worth, but it needs a tool for each language and a lot of time.

## What follows

Tests and checks are found by how they are usually written in Python, JavaScript, Go, Java, Kotlin, Rust, C#, Ruby, Swift and Elixir, so an unusual test framework is not seen. A test that is changed to check something weaker, such as `assert True`, is not noticed either. That is still the verifier's and the reviewer's job.
