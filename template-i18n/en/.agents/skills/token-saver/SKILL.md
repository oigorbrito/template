---
name: token-saver
description: Compresses answers, diffs, and commit messages to save tokens. Use for refactoring, targeted edits, bug fixes, and quick reviews. Do not use for theoretical explanations, learning, or architectural planning.
---

# Token Saving Protocol

This is a style preference of this template, with no study that proves the gain. If saving tokens harms understanding or verification, prefer understanding.

## 1. Answers
- **No filler:** Omit greetings, obvious justifications, and repeated summaries.
- **Short sentences:** Keep the technical accuracy, names, commands, and code intact.
- **Only what changed:** Show the changed parts instead of reprinting complete files.

## 2. Reading
- **Search before reading:** In large files, find the relevant part with a search and read enough to understand the context, including who uses the code that will change.
- **Understand before running:** Read what a script does before running it if it can change files, data, or services. The scripts of this template are described in `docs/SCRIPTS.md`.
- **Filtered output:** When running tests or builds, reduce the logs, but keep the exit code, the totals, and the complete failures.

## 3. Quick modes
- **Commits (`commit`):** Use Conventional Commits (`type(scope): short description`). Add a body when the reason is not clear.
- **Review (`review`):** List only real problems in the format `file:line - problem -> fix`.
