#!/usr/bin/env python3
"""Languages of the template: script messages and translated documents.

Script messages are written in English in the code and looked up in
scripts/messages.pt-BR.json. A message without a translation is shown in English.

Documents exist in Portuguese at their final path and in English under
template-i18n/en/. scripts/bootstrap.py keeps one language and removes that folder,
so a new project never has two versions of a document to keep in sync.

Inside the template, template-i18n/manifest.json records both versions of each document
as they were when someone last confirmed that they say the same:

    python scripts/language.py --check    list documents changed since then
    python scripts/language.py --record   confirm that the translations are up to date
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = ("pt-BR", "en")
DEFAULT_LANGUAGE = "pt-BR"
CATALOG = Path(__file__).resolve().parent / "messages.pt-BR.json"
FOLDER = "template-i18n"

_chosen: str | None = None


def current() -> str:
    """Language set by use(), else the one in the state file, else the default."""
    if _chosen:
        return _chosen
    try:
        state = json.loads((ROOT / "policy" / "project-state.json").read_text(encoding="utf-8-sig"))
        found = state.get("language")
    except (OSError, ValueError, AttributeError):
        # An invalid state file is reported by harness.py, which still needs a language.
        return DEFAULT_LANGUAGE
    return found if found in LANGUAGES else DEFAULT_LANGUAGE


def use(lang: str | None) -> None:
    global _chosen
    _chosen = lang


@lru_cache(maxsize=None)
def catalog() -> dict[str, str]:
    try:
        return json.loads(CATALOG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _(message: str) -> str:
    return catalog().get(message, message) if current() == "pt-BR" else message


def digest(path: Path) -> str | None:
    """Content hash that ignores CRLF, which Git may add on Windows; None for a missing file."""
    if not path.is_file():
        return None
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def manifest(root: Path = ROOT) -> dict[str, dict[str, str]]:
    path = root / FOLDER / "manifest.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def translated_documents(root: Path = ROOT) -> list[str]:
    folder = root / FOLDER / "en"
    return sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file())


def versions(rel: str, root: Path = ROOT) -> dict[str, str | None]:
    return {"pt-BR": digest(root / rel), "en": digest(root / FOLDER / "en" / rel)}


def outdated(root: Path = ROOT) -> list[str]:
    """Documents where either language changed since --record."""
    recorded = manifest(root)
    return [rel for rel in sorted(set(recorded) | set(translated_documents(root)))
            if recorded.get(rel) != versions(rel, root)]


def apply(lang: str, root: Path = ROOT) -> list[str]:
    """Leave only the documents in `lang`; return status lines.

    A document that the project already changed is never overwritten, and its translation
    is kept so that it can be merged by hand.
    """
    recorded = manifest(root)
    if not recorded:
        return [_("[KEPT] Documents: this project's language was already chosen; only script messages use --lang.")]
    kept: list[str] = []
    for rel, known in recorded.items():
        target, english = root / rel, root / FOLDER / "en" / rel
        if lang == "en" and english.is_file():
            if digest(target) == known["pt-BR"]:
                target.write_bytes(english.read_bytes())
            elif target.is_file() and digest(target) != known["en"]:
                kept.append(rel)
                continue
        english.unlink(missing_ok=True)
    if kept:
        return [_("[ACTION REQUIRED] {} was already changed and stays as it is; its English version is in {}")
                .format(rel, f"{FOLDER}/en/{rel}") for rel in kept]
    for name in ("manifest.json", "README.md"):
        (root / FOLDER / name).unlink(missing_ok=True)
    # Remove only folders left empty, so a file added by the project survives.
    folders = [p for p in (root / FOLDER).rglob("*") if p.is_dir()]
    for path in [*sorted(folders, reverse=True), root / FOLDER]:
        if not any(path.iterdir()):
            path.rmdir()
    return [_("[OK] Documents and messages language: {}").format(lang)]


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description=_("Check the translations of the template documents."))
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true", help=_("list documents changed since the last --record"))
    group.add_argument("--record", action="store_true", help=_("confirm that both languages say the same"))
    args = parser.parse_args()
    if args.record:
        missing = [rel for rel in translated_documents() if not (ROOT / rel).is_file()]
        if missing:
            print(_("Portuguese version missing: {}").format(", ".join(missing)))
            return 1
        data = {rel: versions(rel) for rel in translated_documents()}
        (ROOT / FOLDER / "manifest.json").write_bytes((json.dumps(data, indent=2) + "\n").encode("utf-8"))
        print(_("[OK] {} documents recorded.").format(len(data)))
        return 0
    changed = outdated()
    for rel in changed:
        print(_("Changed: {}. Update the other language, then run: python scripts/language.py --record").format(rel))
    if not changed:
        print(_("[OK] No document changed since the last --record."))
    return 1 if changed else 0


if __name__ == "__main__":
    sys.exit(main())
