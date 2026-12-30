---
name: verify-before-done
description: Requires running lint, typecheck, and the affected tests after the last edit before finishing any code task. Do not use for purely theoretical questions or read-only audits without changes.
---

# Mandatory Verification Protocol

1. **Identify the project's checks:** Look in `Makefile`, `package.json`, `pyproject.toml`, or CI for the real lint, typecheck, and test commands.
2. **Run them after the last edit:** Run the relevant checks (never reuse results from before the last change).
3. **Fix before answering:** If any check fails, fix the cause and rerun until it passes.
4. **Report only observed evidence:** State exactly the commands run, the scope, and the real pass/fail counts. If a check does not exist or cannot run, explicitly declare it as not verified.
