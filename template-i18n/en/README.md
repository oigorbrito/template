# Evidence-Driven Repository Template

This repository is a **starter harness**, not a claim of maturity or compliance.

Its goal is to start any new repository (regardless of language or stack) with:

- versioned engineering instructions and evidence rules;
- a minimal executable verification command;
- machine-readable project state;
- explicit maturity/release triggers;
- reporting that never treats missing evidence as approval (`PASS`, `GAP`, `UNKNOWN_EXTERNAL`, `NOT_APPLICABLE`);
- a clear path to stronger controls as externally defined requirements become applicable.

## Creating a project

You need [Git](https://git-scm.com/downloads) and [Python](https://www.python.org/downloads/) 3.11 or newer. Install [Copier](https://copier.readthedocs.io/) once per computer:

```bash
python -m pip install copier
```

Then, for each project:

1. If it goes to GitHub, create an empty repository at https://github.com/new, without a README or a license. For a local-only project, skip this step.
2. Open the terminal in the folder where you keep your projects and run the command below, replacing `meu-projeto` with the name of the new folder:

```bash
python -m copier copy https://github.com/oigorbrito/template.git meu-projeto
```

3. Answer the questions; Enter accepts the suggestion. The chosen language applies to the documents and to the script messages.
4. Follow the next steps shown at the end, which already have the links of your repository.

Do not use the *Use this template* button: it copies the repository without asking the questions, and the project receives no updates.

## Updating a project

In the folder of a project created with Copier, with everything committed:

```bash
python -m copier update
```

The template fixes reach the project, and the changes you made are kept. The project's `README.md` explains what to do when both changed the same line.

## Basic usage

**STATUS: NOT_RELEASED**

The template has no released versions. New projects and updates use the latest version of the main branch.

## Feedback and contributing

To report a defect or suggest an improvement to the template, open an issue at https://github.com/oigorbrito/template/issues. To propose a change, follow `CONTRIBUTING.md`. The script options and exit codes are in `docs/SCRIPTS.md`.

## Canonical verification

```bash
python scripts/harness.py --run-tests
python -m unittest discover -s scripts/tests -v
```

Both commands work on Linux and Windows. If `python` is not found, use `python3` (Linux) or `py` (Windows). `make` is optional: every target only wraps a `python` command listed in the `Makefile`.

## Defect reporting

Use GitHub Issues for non-sensitive defects. Security vulnerabilities must follow `SECURITY.md`.

## Maturity semantics

`product_stage` in `policy/project-state.json` is informational only. Terms like `MVP` are **not** treated as proof of an OpenSSF maturity level.

The normative security maturity target is `osps_target_level`, and every promotion must be backed by observable evidence. See `docs/MATURITY.md`.
