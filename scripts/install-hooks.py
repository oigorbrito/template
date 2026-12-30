#!/usr/bin/env python3
"""Installs the pre-push hook in the folder where Git looks for this repository's hooks."""
import argparse
import os
import stat
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from language import _  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
HOOK_MARKER = "# Automated repository harness pre-push check"


def git(*args: str) -> str | None:
    """Output of a Git command; None when Git is missing or the command fails."""
    try:
        cp = subprocess.run(["git", *args], cwd=ROOT, check=False, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, encoding="utf-8", errors="replace")
    except OSError:
        return None
    return cp.stdout.strip() if cp.returncode == 0 else None


def keep_previous(hook: Path) -> None:
    """Rename a hook that this script did not write, so nothing is lost."""
    if not hook.exists() or HOOK_MARKER in hook.read_text(encoding="utf-8", errors="replace"):
        return
    backup, number = hook.with_name("pre-push.backup"), 1
    while backup.exists():
        number += 1
        backup = hook.with_name(f"pre-push.backup{number}")
    hook.rename(backup)
    print(_("[ACTION REQUIRED] Another pre-push hook existed and no longer runs; it was kept at {}").format(backup))


def install_pre_push():
    top = git("rev-parse", "--show-toplevel")
    if not top or Path(top).resolve() != ROOT:
        print(_("{} is not the root of a Git repository; the hook was not installed.").format(ROOT))
        return False
    custom = git("config", "core.hooksPath")
    if custom:
        # That folder may serve every repository of this computer or belong to another tool.
        print(_("[ACTION REQUIRED] Hook not installed: Git uses the hooks in {} (core.hooksPath). Add this command to the pre-push hook there: python scripts/harness.py --strict").format(custom))
        return False

    # Asking Git also finds the folder in a worktree, where .git is a file.
    hooks_dir = ROOT / (git("rev-parse", "--git-path", "hooks") or ".git/hooks")
    hooks_dir.mkdir(parents=True, exist_ok=True)
    pre_push_script = hooks_dir / "pre-push"
    keep_previous(pre_push_script)
    # The shell prints these as raw bytes, so the translations must be plain ASCII to be
    # readable on a Windows console. tests/test_language.py checks it.
    messages = {
        "@MARKER@": HOOK_MARKER,
        "@START@": _("Executing repository evidence harness before push..."),
        "@NO_PYTHON@": _("Python not found; cannot run the repository harness."),
        "@FAILED@": _("Harness verification failed! Resolve gaps before pushing."),
    }
    hook_content = """#!/usr/bin/env sh
@MARKER@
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
