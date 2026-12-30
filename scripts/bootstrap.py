#!/usr/bin/env python3
"""Project bootstrap script for new repositories created from this template.

Configures project metadata, updates README.md, establishes policy/project-state.json,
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

ROOT = Path(__file__).resolve().parents[1]
STATE_FILE = ROOT / "policy" / "project-state.json"
README_FILE = ROOT / "README.md"
LICENSE_FILE = ROOT / "LICENSE"

# Exact content shipped by the template. Bootstrap replaces only this content, so
# anything a project has already written is preserved.
TEMPLATE_TITLE = "# Evidence-Driven Repository Template"
TEMPLATE_PURPOSE = (
    "**STATUS: UNDEFINED**\n\n"
    "Describe the project here before implementation is considered established."
)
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
        return ("[KEPT] LICENSE already differs from the template's; "
                "license and author options were not applied to it.")
    text = license_text(spdx_id, author, year)
    write_text(LICENSE_FILE, text)
    if LICENSE_PENDING_MARKER in text:
        return (f"[INFO] LICENSE is a placeholder for {spdx_id}. Only before publishing or releasing the project, "
                f"replace it with the text from https://spdx.org/licenses/{spdx_id}.html")
    return f"[OK] LICENSE written: {spdx_id}"


def update_project_state(name: str, maintainer: str, description: str) -> None:
    if not STATE_FILE.exists():
        return
    state = json.loads(STATE_FILE.read_text(encoding="utf-8-sig"))
    state["notes"] = f"{name}: {description}"
    write_text(STATE_FILE, json.dumps(state, indent=2) + "\n")


def update_readme(name: str, description: str) -> None:
    if not README_FILE.exists():
        return
    content = README_FILE.read_text(encoding="utf-8")
    content = content.replace(TEMPLATE_PURPOSE, description)
    content = content.replace(TEMPLATE_TITLE, f"# {name}")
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


def main() -> int:
    # A legacy Windows code page must not abort the run over a character it lacks.
    sys.stdout.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description="Bootstrap a repository initialized from this template.")
    parser.add_argument("--name", required=False, default="", help="Project name")
    parser.add_argument("--description", required=False, default="", help="Brief project description")
    parser.add_argument("--author", required=False, default="", help="Author/Maintainer name (defaults to git user.name)")
    parser.add_argument("--spdx", required=False, default="MIT", help="SPDX license identifier (e.g. MIT, Apache-2.0)")

    args = parser.parse_args()

    name = args.name.strip() or input("Project name: ").strip()
    description = args.description.strip() or input("Project description: ").strip()
    author = args.author.strip() or default_author()
    spdx = args.spdx.strip()

    if not name:
        print("Error: project name is required.", file=sys.stderr)
        return 1

    year = datetime.date.today().year

    # 1. License file
    print(update_license(spdx, author, year))

    # 2. Update state & docs
    update_project_state(name, author, description)
    print("[OK] policy/project-state.json updated.")

    update_readme(name, description)
    print("[OK] README.md updated.")

    print("\nRunning repository harness:", flush=True)
    res = subprocess.run([sys.executable, str(ROOT / "scripts" / "harness.py")])
    settings_url = github_settings_url()
    if settings_url:
        print("\n[ACTION REQUIRED] GitHub does not copy settings from the template. In a public repository, open")
        print(f"  {settings_url}")
        print("  and enable: Private vulnerability reporting, Secret Protection, Push protection.")
        print("  In a private repository, put a contact e-mail in SECURITY.md instead of the reporting link.")
    return res.returncode


if __name__ == "__main__":
    sys.exit(main())
