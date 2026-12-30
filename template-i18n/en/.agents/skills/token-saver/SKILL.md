---
name: token-saver
description: Compresses answers, diffs, and commit messages to save tokens. Use for refactoring, targeted edits, bug fixes, and quick reviews. Do not use for theoretical explanations, learning, or architectural planning.
---

# Token Saving Protocol

## 1. Output Compression (High-Signal Style)
- **No filler:** Omit greetings, confirmations ("Sure", "Got it"), obvious justifications, and closing summaries.
- **Telegraphic answers:** Use short, direct sentences. Keep 100% of the technical accuracy, variable names, commands, and code intact.
- **Minimal diffs:** Never reprint complete files. Show only the changed parts with at most 2 lines of context above and below, or apply the edit directly with the file tool and report only the file and the changed lines.

## 2. Context Window Savings (Surgical Reading)
- **Partial reading:** Never read large files in full. Use search (`grep`/semantic search) to find the exact line and read only the necessary range (at most 50-80 lines per read).
- **Scripts as black boxes:** Before inspecting the source of any helper script in `scripts/`, run it with `--help` to discover its arguments. Open the script's code only if the run fails.
- **Filtered terminal output:** When running tests or builds, filter the output (e.g. `--silent`, `tail -n 30`, or only the failing cases) so that long logs do not flood the context.

## 3. Quick Modes
- **Commits (`commit`):** Write Conventional Commits messages in a single line (`type(scope): short description`), without a long body.
- **Code Review (`review`):** List only real problems in the format `file:line - problem -> fix`. No praise or minor style comments.
