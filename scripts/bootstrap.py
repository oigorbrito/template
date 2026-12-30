#!/usr/bin/env python3
"""Project bootstrap script for new repositories created from this template.

Configures the language (Portuguese or English) and project metadata, updates README.md, establishes policy/project-state.json,
and validates the repository harness.
"""
from __future__ import annotations

import argparse
import datetime
import json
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
    return _("[OK] LICENSE written: {}").format(spdx_id)


def update_project_state(name: str, maintainer: str, description: str, lang: str = language.DEFAULT_LANGUAGE) -> None:
    if not STATE_FILE.exists():
        return
    state = json.loads(STATE_FILE.read_text(encoding="utf-8-sig"))
    state["language"] = lang
    state["notes"] = f"{name}: {description}"
    write_text(STATE_FILE, json.dumps(state, indent=2, ensure_ascii=False) + "\n")


def update_readme(name: str, description: str) -> None:
    if not README_FILE.exists():
        return
    content = README_FILE.read_text(encoding="utf-8")
    content = content.replace(TEMPLATE_LANGUAGE_LINK, "")
    content = TEMPLATE_ONLY.sub("", content)
    for purpose in TEMPLATE_PURPOSES.values():
        content = content.replace(purpose, description)
    for title in TEMPLATE_TITLES.values():
        content = content.replace(title, f"# {name}")
    write_text(README_FILE, content)


def default_author() -> str:
    """Resolve default author from git config, falling back to a generic label."""
    try:
        cp = subprocess.run(
            ["git", "config", "user.name"], cwd=ROOT, check=False,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, encoding="utf-8", errors="replace",
        )
        name = cp.stdout.strip()
        if name:
            return name
    except OSError:
        pass
    return "Project Maintainers"


def github_settings_url() -> str:
    """Security settings page of the origin repository; empty when it is not on GitHub."""
    try:
        cp = subprocess.run(
            ["git", "remote", "get-url", "origin"], cwd=ROOT, check=False,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, encoding="utf-8", errors="replace",
        )
    except OSError:
        return ""
    match = re.search(r"github\.com[:/]([\w.-]+/[\w.-]+?)(?:\.git)?/?$", cp.stdout.strip())
    return f"https://github.com/{match.group(1)}/settings/security_analysis" if match else ""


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
    parser.add_argument("--author", required=False, default="", help=_("Author/Maintainer name (defaults to git user.name)"))
    parser.add_argument("--spdx", required=False, default="MIT", help=_("SPDX license identifier (e.g. MIT, Apache-2.0)"))
    parser.add_argument("--lang", choices=language.LANGUAGES,
                        help=_("Language of the documents and messages (default: {})").format(language.DEFAULT_LANGUAGE))

    args = parser.parse_args()

    # Ask for the language only when there are other questions, so scripted runs never wait for input.
    interactive = not (args.name.strip() and args.description.strip())
    lang = args.lang or (ask_language() if interactive else language.current())
    language.use(lang)

    name = args.name.strip() or input(_("Project name: ")).strip()
    description = args.description.strip() or input(_("Project description: ")).strip()
    author = args.author.strip() or default_author()
    spdx = args.spdx.strip()

    if not name:
        print(_("Error: project name is required."), file=sys.stderr)
        return 1

    year = datetime.date.today().year

    # 1. Documents in the chosen language, before the project name goes into them
    for line in language.apply(lang):
        print(line)

    # 2. License file
    print(update_license(spdx, author, year))

    # 3. Update state & docs
    update_project_state(name, author, description, lang)
    print(_("[OK] policy/project-state.json updated."))

    update_readme(name, description)
    print(_("[OK] README.md updated."))

    print(_("\nRunning repository harness:"), flush=True)
    res = subprocess.run([sys.executable, str(ROOT / "scripts" / "harness.py")])
    settings_url = github_settings_url()
    if settings_url:
        print(_("\n[ACTION REQUIRED] GitHub does not copy settings from the template. In a public repository, open"))
        print(f"  {settings_url}")
        print(_("  and enable: Private vulnerability reporting, Secret Protection, Push protection."))
        print(_("  In a private repository, put a contact e-mail in SECURITY.md instead of the reporting link."))
    return res.returncode


if __name__ == "__main__":
    sys.exit(main())
