# Testing

## Canonical local verification

```bash
python scripts/harness.py --run-tests
python -m unittest discover -s scripts/tests -v
```

## Project tests

Declare the commands that test your project in `verify_commands`, in `policy/project-state.json`. Each command is a list: the program and then each argument. Example for Node.js:

```json
"verify_commands": [
  ["npm", "ci"],
  ["npm", "test"]
]
```

Other examples: `["python", "-m", "unittest", "discover", "-s", "tests"]`, `["go", "test", "./..."]`, `["cargo", "test"]`, `["dotnet", "test"]`, `["./gradlew", "test"]`. The same commands work on Windows and Linux, because the harness finds `npm.cmd` or `gradlew.bat` when needed. Commands do not go through a shell; to use `&&` or `|`, put them in a script and declare the script.

`python scripts/harness.py --run-tests` runs the commands in order and stops at the first failure, which always makes the verification fail. Without `--run-tests` the result is `UNKNOWN_EXTERNAL`, because nothing was executed. `PASS` means that the commands succeeded; the harness does not judge whether the tests are sufficient.

The `project-tests` job runs the same commands on Linux and Windows and must pass before a merge. If the project needs something installed first, add the steps to that job. If it does not work on one of the systems, remove that system from the `os` list.

## Current test scope

The template's own tests are in `scripts/tests/` and need only Python. `tests/` is reserved for the project, in any language, so a missing project dependency cannot break the template checks.

In the template repository, `scripts/tests/test_copier.py` creates projects with Copier in both languages, runs the harness and the tests inside them, and checks that an update preserves the project changes. It needs Copier (`python -m pip install copier==9.19.3`) and does not go to the projects created.

The checks of the translations and of the Copier files apply only to the template itself. They run in its CI; to run them locally:

```bash
GITHUB_REPOSITORY=oigorbrito/template python -m unittest discover -s scripts/tests -v
```

In Windows PowerShell:

```powershell
$env:GITHUB_REPOSITORY = "oigorbrito/template"
python -m unittest discover -s scripts/tests -v
Remove-Item Env:GITHUB_REPOSITORY
```

CI runs the template tests on Linux and on Windows (Windows PowerShell 5.1). macOS is not tested.

CI runs on every pull request and on every push to the main branch (`main` or `master`). A branch without a pull request is not tested on GitHub: run the local verification or open a draft pull request. If the main branch has another name, add it to `.github/workflows/verify.yml`.

## Secret scanning

The `secrets` job in `.github/workflows/verify.yml` scans the whole Git history with gitleaks and must pass before a merge. It runs after the push, so it detects a secret but does not stop it from reaching GitHub; *Push protection* in the repository settings does that for the secret types GitHub recognizes. Revoke any secret that was pushed: deleting it from the files is not enough.

To run the same scan locally (requires Go):

```bash
go install github.com/zricethezav/gitleaks/v8@v8.30.1
gitleaks git --redact --verbose .
```

For a confirmed false positive, add the reported fingerprint to a `.gitleaksignore` file. Dependabot updates the pinned GitHub Actions but not the gitleaks, zizmor, Copier, jscpd, and Ruff versions, which are updated by hand in the workflow and here. The gitleaks version is also in `.pre-commit-config.yaml`.

To stop the secret before the commit, on your computer, install [pre-commit](https://pre-commit.com/) once per copy of the repository:

```bash
python -m pip install pre-commit
python -m pre_commit install
```

## Workflow security

The `workflow-security` job analyzes the workflows with [zizmor](https://docs.zizmor.sh/) and must pass before a merge. Only high-severity findings block. In `.github/zizmor.yml`, GitHub's own actions may use a tag, such as `actions/checkout@v7`; third-party ones need the commit SHA, because someone else can move a tag. To run it locally:

```bash
python -m pip install zizmor==1.34.0
zizmor --offline --min-severity high .
```

## Code style and security

The `lint` job runs Ruff on the template scripts at every change and must pass before a merge. It looks for likely errors, style deviations, and known insecure patterns (the `S` rules, equivalent to Bandit's). It is a pattern-based analysis: it does not follow data across functions, so the absence of warnings does not prove that the code is secure.

The job runs only in the template repository, and `scripts/ruff.toml` applies only to the `scripts/` folder, so none of this affects a project created from it, in any language. To run it locally:

```bash
python -m pip install ruff==0.17.8
python -m ruff check scripts
```

In your project, declare your language's linter in `verify_commands`. For security analysis in a public repository, enable *CodeQL analysis* in *Settings > Advanced Security*: the default setup detects the languages it supports.

## Duplicated code

The `duplication` job runs jscpd and writes the result to the job summary. It recognizes many languages, skips files it does not know, and never blocks a merge: studies found both faults caused by inconsistent copies and cases where duplication is a reasonable choice (see `docs/SOURCES.md`), so no percentage is a defensible universal limit. To run it locally (requires Node.js):

```bash
npx jscpd@5.4.4 . --ignore "**/*.md"
```

## Maturity trigger

- OSPS Level 2: automated tests must be run by CI before a change is accepted when required by the applicable control.
- OSPS Level 3: documentation must explain when/how tests run, and material changes must add or update tests according to documented policy.

The harness does not claim that a repository is at Level 2/3 merely because this file exists.
