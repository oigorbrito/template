# Contributing

## Contribution process

1. Open or reference an issue when a change is non-trivial.
2. Work in a branch rather than committing directly to the primary branch.
3. Keep changes scoped and reviewable.
4. Add or update tests when behavior changes.
5. Run the canonical verification locally; it includes the project tests declared in `verify_commands`:

```bash
python scripts/harness.py --run-tests
python -m unittest discover -s scripts/tests -v
```

6. Open a pull request describing the change and the executed evidence.
7. Do not report any check as passing unless it was executed against the current change.

## Acceptable contributions

Changes must preserve documented interfaces and invariants, avoid committing generated binaries into version control, and keep dependency changes explicit and reviewable.

## Coding standard for the scripts

In the template itself, the scripts in `scripts/` must pass Ruff without warnings, as set in `scripts/ruff.toml`. A warning may be disabled only on its own line and with a written reason. See `docs/TESTING.md`. Your project's code follows the standard of the language it uses.

## Testing policy

At repository bootstrap, tests may be minimal. As the project matures, the applicable OSPS target level determines whether automated CI tests, documented test execution, and a test-update policy become mandatory. See `docs/MATURITY.md`.
