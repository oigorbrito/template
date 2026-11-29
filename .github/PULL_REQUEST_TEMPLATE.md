## Summary

<!-- Explain the problem, why it matters, and the proposed solution. Keep this focused on the reviewer-facing change. -->

## Related issue

<!-- Optional for small changes; recommended for non-trivial changes. -->
Closes #

## Change type

- [ ] Feature
- [ ] Bug fix
- [ ] Refactoring
- [ ] Documentation
- [ ] Tests
- [ ] Build / CI
- [ ] Security
- [ ] Repository template / configuration

## Scope

### Included
<!-- List the concrete changes in this PR. -->
-

### Explicitly not included
<!-- Mention relevant follow-up work or boundaries to prevent scope ambiguity. -->
-

## Verification evidence

Report only checks executed against the current PR head. Do not mark planned, skipped, or previously executed checks as passing.

| Check | Command / evidence link | Result | Notes |
|---|---|---|---|
| Repository harness | `python scripts/harness.py` | | |
| Unit tests | `python -m unittest discover -s tests -v` | | |
| Other relevant checks | | | |

Use the repository's evidence states consistently:

- `PASS` — the check was executed against this PR head and passed.
- `GAP` — an expected check is missing or failed; explain the gap.
- `UNKNOWN_EXTERNAL` — the result depends on external/platform evidence that is not available locally.
- `NOT_APPLICABLE` — the check does not apply; explain why.

For commands, include the exact command and exit code where practical. Link logs or attach concise output when it helps reviewers reproduce the result. A successful command does not prove platform-only controls.

## Evidence and behavior

<!-- Link the relevant tests, reports, specifications, benchmarks, screenshots, or other artifacts. Explain observable behavior changes. -->
-

## Impact and risk assessment

- [ ] No known breaking changes.
- [ ] Public interfaces or documented behavior changed.
- [ ] Dependencies added, removed, or updated.
- [ ] Configuration, environment, permissions, or secrets handling changed.
- [ ] Security-sensitive behavior changed.
- [ ] Generated files or binary artifacts changed.

### Risks, limitations, and migration notes

<!-- Describe known risks and required follow-up. Write "None known" when assessed and applicable. -->
-

## Maturity and release impact

- [ ] No project-state, maturity, or release trigger changed.
- [ ] A release-related condition changed; the harness was rerun and its output reviewed.
- [ ] Maintainer, user-population, project-kind, or OSPS target facts changed; reassessment is documented.
- [ ] A maturity-related control changed; supporting evidence is linked above.

<!-- Do not claim an OSPS level, compliance, or maturity promotion from this PR alone. The harness reports only the controls it can assess. -->

## Reviewer checklist

- [ ] The implementation matches the stated scope and preserves documented invariants.
- [ ] Tests were added or updated when behavior changed, or the reason is explained.
- [ ] Verification results reflect execution against this PR head.
- [ ] Documentation was updated where needed.
- [ ] No credentials, tokens, personal data, or unintended generated artifacts were committed.
- [ ] Remaining gaps, external checks, and non-applicable items are explicit.

## Additional context

<!-- Anything else reviewers need to make a sound decision. -->
