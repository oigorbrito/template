# Script reference

Run the commands from the repository root. They need only Python 3.11 or newer and Git, and none of them accesses the internet, unless your project's test commands do. A mistyped option ends with code 2.

## harness.py

Checks the repository and prints a report. It changes no file.

```bash
python scripts/harness.py
```

- `--run-tests`: first runs the commands in `verify_commands`; a failure always ends with code 1.
- `--strict`: ends with code 1 when there is any `GAP`. The same happens if `enforce_local_gaps` is `true`.

Input: `policy/project-state.json`, described in `policy/project-state.schema.json`, and the repository files.

Output: one line per result, with the label, the requirement code, and the explanation. Then come the totals `LOCAL_GAPS`, `NOT_VERIFIED_LOCALLY`, and `MATURITY_REASSESSMENT_SIGNALS`. The meaning of the labels is in `AGENTS.md`.

Exit codes:

- `0`: the report was produced. There may be a `GAP`, because the default is only to report.
- `1`: a project test failed, or there is a `GAP` in the mode that enforces them.
- `2`: `policy/project-state.json` is missing or does not follow the schema: an unknown, missing, or wrongly typed field. The message says which.

## bootstrap.py

Sets up a newly created project: language, name, description, and license. Then it runs `harness.py`, shows a summary of the result, and lists the next steps, including Git's name and e-mail settings if they are missing and the protection of the main branch on GitHub. It asks for whatever the options do not provide.

```bash
python scripts/bootstrap.py
```

- `--name`: project name; the question suggests the GitHub repository name or, without one, the folder name.
- `--description`: short description. If it is left empty, `README.md` keeps the `STATUS: UNDEFINED` notice.
- `--author`: name used in the MIT license; the default is Git's `user.name` or, without it, the owner of the GitHub repository.
- `--spdx`: license, such as `MIT` (default) or `Apache-2.0`. See `LICENSE-SELECT.md`.
- `--lang`: `pt-BR` (default) or `en`.

It changes `README.md`, `LICENSE`, `policy/project-state.json`, and the translated documents, and deletes `template-i18n/`. A license or document that you already changed is not overwritten. When you run it again, the title and description already in `README.md` also stay as they are, and the script says so.

Exit code: the `harness.py` code. If it fails, the full report is shown instead of the summary.

## install-hooks.py

Installs in the repository's hooks folder (`.git/hooks`) a `pre-push` hook that runs `harness.py --strict` before each push and stops it if there is any `GAP`. It does not run the project tests; CI does. To push anyway in a justified case, use `git push --no-verify`. Anyone who installed the hook before this version must install it again. An existing `pre-push` hook is kept as `pre-push.backup` and no longer runs. The script has no options.

```bash
python scripts/install-hooks.py
```

Exit codes: `0` if installed; `1` if the folder is not the root of a Git repository or if `core.hooksPath` points to another folder. In that case nothing is written, because that folder may serve other repositories, and the script shows the command to add there. To uninstall it, delete `.git/hooks/pre-push`.

## language.py

Only maintains the translations of the template itself. In a project that is already set up, there is nothing to check.

```bash
python scripts/language.py --check
```

- `--check`: lists the documents changed since the last confirmation and ends with code 1 if there is any.
- `--record`: confirms that both languages say the same and updates `template-i18n/manifest.json`.
