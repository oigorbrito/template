#!/usr/bin/env python3
"""Project bootstrap script for new repositories created from this template.

Configures the language (Portuguese or English) and project metadata, updates README.md, establishes policy/project-state.json,
and validates the repository harness.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import language  # noqa: E402
from language import _  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
STATE_FILE = ROOT / "policy" / "project-state.json"
README_FILE = ROOT / "README.md"
LICENSE_FILE = ROOT / "LICENSE"

# Exact content shipped by the template. Bootstrap replaces only this content, so
# anything a project has already written is preserved.
TEMPLATE_TITLES = {
    "pt-BR": "# Template de repositório orientado por evidências",
    "en": "# Evidence-Driven Repository Template",
}
TEMPLATE_PURPOSES = {
    "pt-BR": ("**STATUS: UNDEFINED**\n\n"
              "Descreva o projeto aqui antes de considerar a implementação estabelecida."),
    "en": ("**STATUS: UNDEFINED**\n\n"
           "Describe the project here before implementation is considered established."),
}
# Points to a folder that bootstrap removes.
TEMPLATE_LANGUAGE_LINK = "*[Read this in English](template-i18n/en/README.md)*\n\n"
# README section about the template itself, which would be wrong in a new project.
TEMPLATE_ONLY = re.compile(r"<!-- template-only -->\n.*?<!-- /template-only -->\n\n", re.S)
TEMPLATE_LICENSE_HOLDER = "engfinecode"
TEMPLATE_LICENSE_YEAR = 2026
APACHE_FILE = ROOT / "scripts" / "licenses" / "Apache-2.0.txt"

# scripts/harness.py reports a GAP for this marker once the project is released or online.
LICENSE_PENDING_MARKER = "STATUS: LICENSE_TEXT_PENDING"

MIT_TEXT = """MIT License

Copyright (c) {year} {author}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


def write_text(path: Path, text: str) -> None:
    """Write UTF-8 with LF line endings on every platform."""
    path.write_bytes(text.encode("utf-8"))


def create_license_stub(spdx_id: str, author: str, year: int) -> str:
    return (
        f"{LICENSE_PENDING_MARKER}\n"
        f"SPDX-License-Identifier: {spdx_id}\n"
        f"Copyright (c) {year} {author}\n\n"
        f"Refer to https://spdx.org/licenses/{spdx_id}.html for full legal text.\n"
        "Replace this file with that text.\n"
    )


def license_text(spdx_id: str, author: str, year: int) -> str:
    """Full text for MIT and Apache-2.0; an explicitly pending stub for any other license."""
    if spdx_id.upper() == "MIT":
        return MIT_TEXT.format(year=year, author=author)
    if spdx_id.upper() == "APACHE-2.0":
        return APACHE_FILE.read_text(encoding="utf-8")  # Verbatim: this license names no holder.
    return create_license_stub(spdx_id, author, year)


def is_template_license(text: str) -> bool:
    return text == license_text("MIT", TEMPLATE_LICENSE_HOLDER, TEMPLATE_LICENSE_YEAR)


def update_license(spdx_id: str, author: str, year: int) -> str:
    """Write the chosen license unless the project already has its own; return a status line."""
    if LICENSE_FILE.exists() and not is_template_license(LICENSE_FILE.read_text(encoding="utf-8")):
        return _("[KEPT] LICENSE already differs from the template's; license and author options were not applied to it.")
    text = license_text(spdx_id, author, year)
    write_text(LICENSE_FILE, text)
    if LICENSE_PENDING_MARKER in text:
        return _("[INFO] LICENSE is a placeholder for {}. Only before publishing or releasing the project, replace it with the text from https://spdx.org/licenses/{}.html").format(spdx_id, spdx_id)
    if author not in text:  # Some licenses, such as Apache-2.0, name no holder.
        return _("[OK] LICENSE written: {}").format(spdx_id)
    return _("[OK] LICENSE written: {}, copyright holder: {}").format(spdx_id, author)


def update_project_state(name: str, maintainer: str, description: str, lang: str = language.DEFAULT_LANGUAGE) -> None:
    if not STATE_FILE.exists():
        return
    state = json.loads(STATE_FILE.read_text(encoding="utf-8-sig"))
    state["language"] = lang
    if description:  # Without one, keep the notes that are already there.
        state["notes"] = f"{name}: {description}"
    write_text(STATE_FILE, json.dumps(state, indent=2, ensure_ascii=False) + "\n")


def update_readme(name: str, description: str) -> list[str]:
    """Fill in the template's placeholders; return status lines that say what was and was not written."""
    if not README_FILE.exists():
        return [_("[KEPT] README.md does not exist and was not created.")]
    before = README_FILE.read_text(encoding="utf-8")
    content = before.replace(TEMPLATE_LANGUAGE_LINK, "")
    content = TEMPLATE_ONLY.sub("", content)
    if description:  # Without one, the "STATUS: UNDEFINED" notice stays, because it is still true.
        for purpose in TEMPLATE_PURPOSES.values():
            content = content.replace(purpose, description)
    for title in TEMPLATE_TITLES.values():
        content = content.replace(title, f"# {name}")
    lines = []
    if content != before:
        write_text(README_FILE, content)
        lines.append(_("[OK] README.md updated."))
    if f"# {name}" not in content.splitlines():
        lines.append(_("[KEPT] README.md already has its own title; to use the name {}, edit the first line.").format(name))
    if description and description not in content:
        lines.append(_("[KEPT] README.md already describes the project; the new description was not applied to it."))
    return lines or [_("[KEPT] README.md had nothing to change.")]


def purpose_is_missing() -> bool:
    return README_FILE.exists() and any(
        purpose in README_FILE.read_text(encoding="utf-8") for purpose in TEMPLATE_PURPOSES.values())


def git(*args: str) -> str | None:
    """Output of a Git command; None when Git is missing or the command fails."""
    try:
        cp = subprocess.run(
            ["git", *args], cwd=ROOT, check=False,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, encoding="utf-8", errors="replace",
        )
    except OSError:
        return None
    return cp.stdout.strip() if cp.returncode == 0 else None


def default_author(url: str | None) -> str:
    """Name in the Git settings, else the owner of the GitHub repository, else a generic label."""
    return git("config", "user.name") or github_repository(url).partition("/")[0] or "Project Maintainers"


def commit_identity_is_missing() -> bool:
    """Whether Git lacks the name and e-mail that a commit needs.

    useConfigOnly stops Git from making up an address from the computer's name.
    """
    return git("-c", "user.useConfigOnly=true", "var", "GIT_AUTHOR_IDENT") is None


def origin_url() -> str | None:
    """Address of the origin remote; empty without one, None outside a Git repository."""
    if git("rev-parse", "--git-dir") is None:
        return None
    return git("remote", "get-url", "origin") or ""


def github_repository(url: str | None) -> str:
    """owner/name of a GitHub address; empty for any other."""
    match = re.search(r"github\.com[:/]([\w.-]+/[\w.-]+?)(?:\.git)?/?$", url or "")
    return match.group(1) if match else ""


def run_harness() -> int:
    """Run the harness and show only its conclusion; show everything when it fails."""
    res = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "harness.py")], check=False,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )
    totals = {key: re.search(rf"^{key}=(\d+)", res.stdout, re.M) for key in ("LOCAL_GAPS", "NOT_VERIFIED_LOCALLY")}
    print(_("\nRepository check:"))
    if res.returncode or not all(totals.values()):
        print(res.stdout)
        print(_("[ACTION REQUIRED] The check failed; the lines above say why."))
        return res.returncode or 1
    gaps, unknown = (int(match.group(1)) for match in totals.values())
    if gaps:
        print(_("  Problems found in the files (LOCAL_GAPS={}):").format(gaps))
    else:
        print(_("  No problem found in the files (LOCAL_GAPS=0)."))
    for line in res.stdout.splitlines():
        if line.startswith(("GAP ", "MATURITY_REASSESSMENT_REQUIRED ")):
            print(f"  {line}")
    print(_("  {} items were not confirmed (UNKNOWN_EXTERNAL). They are not failures, but they are not approved either.").format(unknown))
    print(_("  Full report: python scripts/harness.py"))
    return 0


def print_next_steps(url: str | None) -> None:
    steps = []
    if purpose_is_missing():
        steps.append([_("Describe the project in README.md, where it says STATUS: UNDEFINED.")])
    repository = github_repository(url)
    if url is not None and commit_identity_is_missing():
        step = [
            _("Tell Git who you are, once per computer, with your own name and e-mail:"),
            '     git config --global user.name "' + _("Your Name") + '"',
            '     git config --global user.email "' + _("you@example.com") + '"',
            _("     Both are recorded in every commit, and anyone can see them in a public repository."),
        ]
        if repository:
            step.append(_("     To keep your e-mail private, use the noreply address shown at https://github.com/settings/emails"))
        steps.append(step)
    if url is not None:
        commands = ["     git add -A", '     git commit -m "' + _("Set up the project from the template") + '"']
        if url:
            steps.append([_("Send the setup to the remote repository, one command at a time:"), *commands, "     git push"])
        else:
            steps.append([_("Save the setup in Git, one command at a time:"), *commands])
    if repository:
        steps.append([
            _("Check the security settings, which GitHub does not copy from the template:"),
            f"     https://github.com/{repository}/settings/security_analysis",
            _("     Public repository: enable Private vulnerability reporting and confirm that Secret Protection and Push protection are on."),
            _("     Private repository: put a contact e-mail in SECURITY.md instead of the reporting link."),
        ])
        steps.append([
            _("Protect the main branch after the first push; without this, a change can enter it even with failing tests:"),
            f"     https://github.com/{repository}/settings/rules",
            _("     Choose New ruleset > New branch ruleset, type a name, and set Enforcement status to Active."),
            _("     In Target branches, add a target and include the default branch."),
            _("     Select Restrict deletions, Block force pushes, Require a pull request before merging, and Require status checks to pass before merging; in the last one, add the check named verify. Then click Create."),
            _("     Private repository: GitHub enforces these rules only on paid plans."),
        ])
    if steps:
        print(_("\nNext steps:"))
    for number, (first, *rest) in enumerate(steps, 1):
        print(f"  {number}. {first}")
        for line in rest:
            print(line)


def ask_language() -> str:
    """Written in both languages, because the answer is not known yet. Enter keeps the current one."""
    options = {"1": "pt-BR", "2": "en"}
    default = language.current()
    while True:
        answer = input(f"Idioma / Language: 1 = Português, 2 = English [{default}]: ").strip()
        if not answer:
            return default
        chosen = options.get(answer) or next((x for x in language.LANGUAGES if x.lower() == answer.lower()), None)
        if chosen:
            return chosen


def main() -> int:
    # A legacy Windows code page must not abort the run over a character it lacks.
    sys.stdout.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description=_("Bootstrap a repository initialized from this template."))
    parser.add_argument("--name", required=False, default="", help=_("Project name"))
    parser.add_argument("--description", required=False, default="", help=_("Brief project description"))
    parser.add_argument("--author", required=False, default="", help=_("Author/Maintainer name (defaults to git user.name, then to the GitHub repository owner)"))
    parser.add_argument("--spdx", required=False, default="MIT", help=_("SPDX license identifier (e.g. MIT, Apache-2.0)"))
    parser.add_argument("--lang", choices=language.LANGUAGES,
                        help=_("Language of the documents and messages (default: {})").format(language.DEFAULT_LANGUAGE))

    args = parser.parse_args()

    # Ask for the language only when there are other questions, so scripted runs never wait for input.
    interactive = not (args.name.strip() and args.description.strip())
    lang = args.lang or (ask_language() if interactive else language.current())
    language.use(lang)

    url = origin_url()
    default_name = github_repository(url).rpartition("/")[2] or ROOT.name
    name = args.name.strip() or input(_("Project name [{}]: ").format(default_name)).strip() or default_name
    description = args.description.strip() or input(_("Project description (Enter to leave it for later): ")).strip()
    author = args.author.strip() or default_author(url)
    spdx = args.spdx.strip()

    year = datetime.date.today().year

    # 1. Documents in the chosen language, before the project name goes into them
    for line in language.apply(lang):
        print(line)

    # 2. License file
    print(update_license(spdx, author, year))

    # 3. Update state & docs
    update_project_state(name, author, description, lang)
    print(_("[OK] policy/project-state.json updated."))

    for line in update_readme(name, description):
        print(line)

    returncode = run_harness()
    if returncode == 0:
        print(_("\n[OK] Project set up: {}").format(name))
        print_next_steps(url)
    return returncode


if __name__ == "__main__":
    sys.exit(main())
