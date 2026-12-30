# Testing

## Canonical local verification

```bash
python scripts/harness.py
python -m unittest discover -s scripts/tests -v
```

## Current test scope

The template's own tests are in `scripts/tests/` and need only Python. `tests/` is reserved for the project, in any language, so a missing project dependency cannot break the template checks. Add your stack-specific tests and verification commands (e.g., `pytest`, `npm test`, `go test`, `dotnet test`, `cargo test`) as implementation emerges.

`scripts/tests/test_bootstrap.py` also bootstraps a fresh copy of the repository and runs the harness and the template tests inside it, so a new project cannot start with a failing suite unnoticed.

The checks that compare the real `README.md`, `LICENSE`, and translations with what `scripts/bootstrap.py` expects apply only to the template itself. They run in its CI; to run them locally:

```bash
GITHUB_REPOSITORY=oigorbrito/template python -m unittest discover -s scripts/tests -v
```

In Windows PowerShell:

```powershell
$env:GITHUB_REPOSITORY = "oigorbrito/template"
python -m unittest discover -s scripts/tests -v
Remove-Item Env:GITHUB_REPOSITORY
```

CI runs the same commands on Linux and on Windows (Windows PowerShell 5.1). macOS is not tested.

## Secret scanning

The `secrets` job in `.github/workflows/verify.yml` scans the whole Git history with gitleaks and must pass before a merge. It runs after the push, so it detects a secret but does not stop it from reaching GitHub; *Push protection* in the repository settings does that for the secret types GitHub recognizes. Revoke any secret that was pushed: deleting it from the files is not enough.

To run the same scan locally (requires Go):

```bash
go install github.com/zricethezav/gitleaks/v8@v8.30.1
gitleaks git --redact --verbose .
```

For a confirmed false positive, add the reported fingerprint to a `.gitleaksignore` file. Dependabot updates the pinned GitHub Actions but not the gitleaks and jscpd versions, which are updated by hand in the workflow and here.

## Duplicated code

The `duplication` job runs jscpd and writes the result to the job summary. It recognizes many languages, skips files it does not know, and never blocks a merge: studies found both faults caused by inconsistent copies and cases where duplication is a reasonable choice (see `docs/SOURCES.md`), so no percentage is a defensible universal limit. To run it locally (requires Node.js):

```bash
npx jscpd@5.4.4 . --ignore "**/*.md"
```

## Maturity trigger

- OSPS Level 2: automated tests must be run by CI before a change is accepted when required by the applicable control.
- OSPS Level 3: documentation must explain when/how tests run, and material changes must add or update tests according to documented policy.

The harness does not claim that a repository is at Level 2/3 merely because this file exists.
