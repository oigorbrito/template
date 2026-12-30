#!/usr/bin/env python3
"""Installs repository git hooks directly into .git/hooks."""
import argparse
import os
import stat
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from language import _  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
HOOKS_DIR = ROOT / ".git" / "hooks"


def install_pre_push():
    if not HOOKS_DIR.exists():
        print(_("Directory {} does not exist. Is this a Git repository?").format(HOOKS_DIR))
        return False

    pre_push_script = HOOKS_DIR / "pre-push"
    # The shell prints these as raw bytes, so the translations must be plain ASCII to be
    # readable on a Windows console. tests/test_language.py checks it.
    messages = {
        "@START@": _("Executing repository evidence harness before push..."),
        "@NO_PYTHON@": _("Python not found; cannot run the repository harness."),
        "@FAILED@": _("Harness verification failed! Resolve gaps before pushing."),
    }
    hook_content = """#!/usr/bin/env sh
# Automated repository harness pre-push check
echo "@START@"
# The interpreter name varies: python3 on most Linux systems, python or py on Windows.
# Run each candidate, because Windows may provide a "python3" that only opens the Store.
for PY in python3 python py; do
    if "$PY" -c "" >/dev/null 2>&1; then break; fi
    PY=""
done
if [ -z "$PY" ]; then
    echo "@NO_PYTHON@"
    exit 1
fi
"$PY" scripts/harness.py --strict
STATUS=$?
if [ $STATUS -ne 0 ]; then
    echo "@FAILED@"
    exit 1
fi
"""
    for mark, text in messages.items():
        hook_content = hook_content.replace(mark, text)
    # LF on every platform: not every shell accepts CRLF line endings.
    pre_push_script.write_bytes(hook_content.encode("utf-8"))

    # Make executable on unix
    current_stat = os.stat(pre_push_script)
    os.chmod(pre_push_script, current_stat.st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)  # noqa: S103 - Git runs the hook
    print(_("[OK] Pre-push hook installed at {}").format(pre_push_script))
    return True


if __name__ == "__main__":
    argparse.ArgumentParser(description=_("Install the Git hook that runs the harness before each push.")).parse_args()
    sys.exit(0 if install_pre_push() else 1)
