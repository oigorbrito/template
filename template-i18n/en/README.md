# Evidence-Driven Repository Template

This repository is a **starter harness**, not a claim of maturity or compliance.

Its goal is to start any new repository (regardless of language or stack) with:

- versioned engineering instructions and evidence rules;
- a minimal executable verification command;
- machine-readable project state;
- explicit maturity/release triggers;
- reporting that never treats missing evidence as approval (`PASS`, `GAP`, `UNKNOWN_EXTERNAL`, `NOT_APPLICABLE`);
- a clear path to stronger controls as externally defined requirements become applicable.

<!-- template-only -->
## Getting it, giving feedback, and contributing

1. Open https://github.com/oigorbrito/template, click *Use this template*, and then *Create a new repository*.
2. Clone the new repository and follow the first-use checklist below. You need Git and Python 3.11 or newer.
3. Check the result with `python scripts/harness.py`.

The options, exit codes, and files used by each script are in `docs/SCRIPTS.md`.

To report a defect or suggest an improvement to the template, open an issue at https://github.com/oigorbrito/template/issues. To propose a change, follow `CONTRIBUTING.md`.
<!-- /template-only -->

## Canonical verification

```bash
python scripts/harness.py --run-tests
python -m unittest discover -s scripts/tests -v
```

Both commands work on Linux and Windows. If `python` is not found, use `python3` (Linux) or `py` (Windows). `make` is optional: every target only wraps a `python` command listed in the `Makefile`.

## First-use checklist

Run the interactive bootstrap script:

```bash
python scripts/bootstrap.py
```

It first asks for the language, Portuguese or English. To choose English without the question, use `--lang en`. Documents and script messages stay in the chosen language, and the other version is removed. Result labels (`PASS`, `GAP`, ...) and code are the same in both languages.

To change your mind before the first commit, undo the setup with `git restore .` and run the script again. That command discards every uncommitted change.

Or complete these steps manually (the documents then stay in Portuguese):
1. Replace the project name and purpose below.
2. Before the first release or before the project goes online, replace the template's MIT license in `LICENSE` with your own (see `LICENSE-SELECT.md`).
3. Update `policy/project-state.json` with observable facts only.
4. Implement the project (e.g., in `src/`, `app/`, or `lib/`) and stack-specific tests (in `tests/` or equivalent), and declare the test command in `verify_commands` (see `docs/TESTING.md`).
5. Protect the main branch on GitHub, in *Settings > Rules > Rulesets*; GitHub does not copy these rules from the template. Without them, a change can enter even with failing tests. Choose *New ruleset > Import a ruleset*, pick `.github/rulesets/protect-default-branch.json`, and click *Create*. `bootstrap.py` shows the link for your repository. In a private repository, GitHub enforces the rules only on paid plans.
6. In a public repository, open *Settings > Advanced Security*, enable *Private vulnerability reporting* (used by `SECURITY.md`), and confirm that *Secret Protection* and *Push protection* are on. GitHub does not copy these settings from the template. In a private repository, put a contact e-mail in `SECURITY.md` instead of the reporting link.
7. Optional: run `python -m pip install pre-commit` and then `python -m pre_commit install` to scan for secrets before each commit on this computer. The first time, it may download Go and takes a few minutes.
8. Optional, in a public repository: enable OpenSSF Scorecard with the official workflow, at https://github.com/ossf/scorecard-action.

## Project purpose

**STATUS: UNDEFINED**

Describe the project here before implementation is considered established.

## Basic usage

**STATUS: NOT_RELEASED**

Before the first official release, replace this section with installation, configuration, and basic usage instructions.

## Defect reporting

Use GitHub Issues for non-sensitive defects. Security vulnerabilities must follow `SECURITY.md`.

## Maturity semantics

`product_stage` in `policy/project-state.json` is informational only. Terms like `MVP` are **not** treated as proof of an OpenSSF maturity level.

The normative security maturity target is `osps_target_level`, and every promotion must be backed by observable evidence. See `docs/MATURITY.md`.
