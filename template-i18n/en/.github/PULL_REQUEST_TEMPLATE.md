## Summary

<!-- Explain the problem, why it matters, and the proposed solution. -->

Closes #

## Scope

- Included:
- Not included:

## Verification evidence

Report only checks executed against the current PR head (`PASS`, `GAP`, `UNKNOWN_EXTERNAL`, `NOT_APPLICABLE`).

| Check | Command / evidence | Result | Notes |
|---|---|---|---|
| Harness and project tests | `python scripts/harness.py --run-tests` | | |
| Template tests | `python -m unittest discover -s scripts/tests -v` | | |
| Validation in real use | Environment, steps, and result, or "not validated in real use" | | |

## Maturity and release impact

- [ ] No project-state, maturity, or release trigger changed.
- [ ] Release, maintainer, user-population, or OSPS target facts changed (harness rerun and reviewed).
- [ ] Documentation updated where needed (`docs/ARCHITECTURE.md`, `docs/TESTING.md`, `docs/RELEASE.md`).
- [ ] No credentials, tokens, or unintended generated artifacts committed.
