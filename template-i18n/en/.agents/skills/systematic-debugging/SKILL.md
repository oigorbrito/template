---
name: systematic-debugging
description: Four-step debugging protocol (Reproduce, Isolate the root cause, Fix at the source, Validate) for failures, bugs, and broken tests. Do not use for building new features from scratch or cosmetic refactoring without a defect.
---

# Systematic Debugging Protocol

Speculative changes in a loop are forbidden. Follow this strict order:

1. **Reproduce:** Run the failing command or test and record the exact error message and stack trace.
2. **Isolate the root cause:** Read only the relevant parts indicated by the error, inspect inputs/state, and form a testable hypothesis before editing.
3. **Fix at the source:** At the point where the failure originates, apply the fix that the evidence supports, whatever its size (avoid masking symptoms with a generic `try/except` or sleeps).
4. **Validate:** Rerun the case that failed and the related tests; if it fails again, stop, reassess the hypothesis, and repeat from step 2.
