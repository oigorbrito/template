#!/usr/bin/env python3
"""Minimal repository maturity/evidence harness.

This is a repository-specific adapter. It does not claim full OSPS/NIST/DORA
conformance. It checks only evidence that can be determined safely from local
repository state and labels platform-dependent controls UNKNOWN_EXTERNAL.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from language import DEFAULT_LANGUAGE, LANGUAGES, _  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
STATE_FILE = ROOT / "policy" / "project-state.json"

PASS = "PASS"  # noqa: S105 - a result label, not a password
GAP = "GAP"
UNKNOWN = "UNKNOWN_EXTERNAL"
NA = "NOT_APPLICABLE"
INFO = "INFO"
REASSESS = "MATURITY_REASSESSMENT_REQUIRED"

@dataclass
class Finding:
    status: str
    control: str
    message: str


def load_state(path: Path = STATE_FILE) -> dict:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    required = {
        "schema_version": int,
        "product_stage": str,
        "osps_baseline_version": str,
        "osps_target_level": int,
        "project_kind": str,
        "maintainers_count": int,
        "consistent_users": str,
        "release": dict,
        "production_deployed": bool,
        "enforce_local_gaps": bool,
    }
    # Optional, so state files written before the template had languages stay valid.
    if data.get("language", DEFAULT_LANGUAGE) not in LANGUAGES:
        raise ValueError(_("language must be one of: {}").format(", ".join(LANGUAGES)))
    for key, typ in required.items():
        if key not in data or not isinstance(data[key], typ):
            raise ValueError(_("invalid project state: {} missing or wrong type").format(repr(key)))
    if type(data["osps_target_level"]) is not int or data["osps_target_level"] not in (1, 2, 3):
        raise ValueError(_("osps_target_level must be 1, 2, or 3"))
    if data["osps_baseline_version"] != "2026.08.28":
        raise ValueError(_("template mappings are pinned to OSPS Baseline 2026.08.28"))
    if data["consistent_users"] not in {"unknown", "none", "small", "large"}:
        raise ValueError(_("consistent_users must be unknown|none|small|large"))
    # Optional, so state files written before this field existed stay valid.
    commands = data.get("verify_commands", [])
    if not (isinstance(commands, list) and all(
            isinstance(c, list) and c and all(isinstance(x, str) and x for x in c) for c in commands)):
        raise ValueError(_('verify_commands must be a list of commands, each one a list of texts, e.g. [["npm", "test"]]'))
    return data


def git_output(root: Path, *args: str) -> str | None:
    """Output of a Git command; None when Git is missing or the command fails."""
    try:
        cp = subprocess.run(
            ["git", *args], cwd=root, check=False,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, encoding="utf-8", errors="replace",
        )
    except OSError:
        return None
    return cp.stdout if cp.returncode == 0 else None


def tags_may_be_missing(root: Path = ROOT) -> bool:
    """True when the absence of tags here does not show that the project has none."""
    shallow = git_output(root, "rev-parse", "--is-shallow-repository")
    options = git_output(root, "config", "--get-regexp", r"^remote\..*\.tagopt$") or ""
    return shallow is None or shallow.strip() == "true" or "--no-tags" in options


def has_release(state: dict, root: Path = ROOT) -> tuple[bool | None, str]:
    """Whether a release was observed; None when this copy cannot tell."""
    if state["release"].get("made") is True:
        return True, _("policy/project-state.json declares a release")
    tags = (git_output(root, "tag", "--list") or "").split()
    if tags:
        return True, _("Git tags observed: {}").format(', '.join(tags[:3]))
    if tags_may_be_missing(root):
        return None, _("This copy may lack Git tags, so a release cannot be ruled out; run: git fetch --tags --unshallow (or --tags alone in a full clone)")
    return False, _("no declared release and no Git tags observed")


def contains_placeholder(path: Path, tokens=("TBD", "STATUS: NOT_RELEASED", "STATUS: NOT_APPLICABLE_UNTIL_FIRST_RELEASE")) -> bool:
    if not path.exists():
        return True
    text = path.read_text(encoding="utf-8", errors="replace")
    return any(t in text for t in tokens)


# Section title in each language of the template.
DEFECT_HEADINGS = ("defect reporting", "relato de defeitos")


def mentions_defect_reporting(path: Path) -> bool:
    text = path.read_text(encoding="utf-8", errors="replace").lower() if path.is_file() else ""
    return any(heading in text for heading in DEFECT_HEADINGS)


SOURCE_DIRS = ("src", "app", "lib", "pkg", "cmd", "internal", "packages")
TEST_DIRS = ("tests", "test", "spec", "__tests__")
COLOCATED_TEST_PATTERNS = ("*_test.*", "*.test.*", "*.spec.*", "*Test.*", "*Tests.*")
HARNESS_TEST_FILES = frozenset({"test_agent_harness_config.py", "test_bootstrap.py", "test_harness.py", "test_language.py"})


def source_files_present(root: Path = ROOT) -> bool:
    for dirname in SOURCE_DIRS:
        src = root / dirname
        if src.exists() and any(p.is_file() and p.name != ".gitkeep" for p in src.rglob("*")):
            return True
    return False


LICENSE_PENDING_MARKER = "STATUS: LICENSE_TEXT_PENDING"


def license_text_pending(root: Path = ROOT) -> bool:
    path = root / "LICENSE"
    return path.is_file() and LICENSE_PENDING_MARKER in path.read_text(encoding="utf-8", errors="replace")


def recognized_license(root: Path = ROOT) -> bool:
    return any((root / name).exists() for name in ("LICENSE", "COPYING", "LICENSES"))


def project_test_files(root: Path = ROOT) -> list[Path]:
    found: list[Path] = []
    for dirname in TEST_DIRS:
        tests_dir = root / dirname
        if tests_dir.exists():
            found.extend(p for p in tests_dir.rglob("*") if p.is_file() and p.name != ".gitkeep" and p.name not in HARNESS_TEST_FILES)
    for dirname in SOURCE_DIRS:
        src_dir = root / dirname
        if src_dir.exists():
            for pat in COLOCATED_TEST_PATTERNS:
                found.extend(p for p in src_dir.rglob(pat) if p.is_file())
    seen: set[Path] = set()
    result: list[Path] = []
    for p in found:
        if p.name not in HARNESS_TEST_FILES and p not in seen:
            seen.add(p)
            result.append(p)
    return result


def resolve_program(program: str, root: Path = ROOT) -> str | None:
    """Full path of a command's program; None when it does not exist.

    Windows does not start `npm` or `./gradlew` by those names, because the real files are
    npm.cmd and gradlew.bat, so the same declared command needs this lookup to work there.
    """
    if program in ("python", "python3", "py"):
        return sys.executable  # The available name varies by system.
    if "/" not in program and "\\" not in program:
        return shutil.which(program)
    base = root / program
    if os.name == "nt":
        for suffix in (".exe", ".bat", ".cmd"):
            candidate = base.with_name(base.name + suffix)
            if candidate.is_file():
                return str(candidate)
    return str(base) if base.is_file() else None


def run_project_tests(commands: list[list[str]], root: Path = ROOT) -> str:
    """Run the declared commands in order; return the first failure, or "" when all succeed."""
    for command in commands:
        shown = " ".join(command)
        print(f"$ {shown}", flush=True)
        program = resolve_program(command[0], root)
        if program is None:
            return _("Program not found: {}").format(command[0])
        try:
            code = subprocess.run([program, *command[1:]], cwd=root, check=False).returncode
        except OSError as exc:
            return _("Could not run: {} ({})").format(shown, exc)
        if code != 0:
            return _("Command failed with exit code {}: {}").format(code, shown)
    return ""


def project_test_finding(state: dict, root: Path, failure: str | None) -> Finding:
    """`failure` is the result of run_project_tests, or None when the tests were not run."""
    control = "DORA-CI-ADAPTER"
    commands = state.get("verify_commands", [])
    if commands and failure is None:
        return Finding(UNKNOWN, control, _("Project tests were not run now; use: python scripts/harness.py --run-tests"))
    if commands and failure:
        return Finding(GAP, control, failure)
    if commands:
        return Finding(PASS, control, _("Project test commands ran and succeeded: {}").format(
            "; ".join(" ".join(c) for c in commands)))
    if not source_files_present(root):
        return Finding(NA, control, _("No project implementation observed yet."))
    if project_test_files(root):
        return Finding(GAP, control, _("Files in the test folders are not run by this harness; declare the test command in verify_commands (see docs/TESTING.md)."))
    return Finding(GAP, control, _("Implementation exists but no project tests were found; add them and declare the command in verify_commands (see docs/TESTING.md)."))


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def repository_files(root: Path = ROOT) -> list[Path] | None:
    """Files Git tracks or would add (ignored files excluded); None when Git cannot tell."""
    try:
        cp = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=root,
            check=False, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        )
    except OSError:
        return None
    if cp.returncode != 0:
        return None
    names = {n for n in cp.stdout.decode("utf-8", errors="surrogateescape").split("\0") if n}
    return [path for path in (root / n for n in sorted(names)) if path.is_file()]


def listed(paths: list[Path], root: Path) -> str:
    names = [p.relative_to(root).as_posix() for p in paths]
    return ", ".join(names[:3]) + (_(" (+{} more)").format(len(names) - 3) if len(names) > 3 else "")


# Every assessment requirement that OSPS Baseline v2026.08.28 lists for Maturity Level 1.
# Each one must appear in the report, so a requirement this harness cannot check is
# reported as such instead of being silently absent from LOCAL_GAPS.
LEVEL_1_REQUIREMENTS = frozenset({
    "OSPS-AC-01.01", "OSPS-AC-02.01", "OSPS-AC-03.01", "OSPS-AC-03.02",
    "OSPS-BR-01.01", "OSPS-BR-01.03", "OSPS-BR-03.01", "OSPS-BR-03.02", "OSPS-BR-07.01",
    "OSPS-DO-01.01", "OSPS-DO-02.01",
    "OSPS-GV-02.01", "OSPS-GV-03.01",
    "OSPS-LE-02.01", "OSPS-LE-02.02", "OSPS-LE-03.01", "OSPS-LE-03.02",
    "OSPS-QA-01.01", "OSPS-QA-01.02", "OSPS-QA-02.01", "OSPS-QA-04.01", "OSPS-QA-05.01", "OSPS-QA-05.02",
    "OSPS-VM-02.01",
})

# Values an outside contributor controls (branch names, titles, messages, ...).
UNTRUSTED_CONTEXT = re.compile(
    r"\$\{\{[^}]*\b(?:github\.head_ref|github\.ref_name"
    r"|github\.event\.[\w.*\[\]-]*\b(?:title|body|message|name|email|ref|label|page_name|default_branch))\b")
PRIVILEGED_TRIGGER = re.compile(r"\b(?:pull_request_target|workflow_run)\b")
UNTRUSTED_CHECKOUT = re.compile(r"github\.event\.(?:pull_request\.head|workflow_run\.head_)|github\.head_ref")
SECRET_SCANNERS = re.compile(r"\b(?:gitleaks|betterleaks|trufflehog|detect-secrets|ggshield)\b", re.I)


def workflow_lines(path: Path) -> list[str]:
    return [line for line in read_text(path).splitlines() if not line.lstrip().startswith("#")]


def script_lines(lines: list[str]) -> list[str]:
    """Lines of `run:` and `script:` values, found by indentation (no YAML parser in stdlib)."""
    found: list[str] = []
    indent = None
    for line in lines:
        if indent is not None and (not line.strip() or len(line) - len(line.lstrip()) > indent):
            found.append(line)
            continue
        match = re.match(r"^(\s*(?:-\s+)?)(?:run|script):", line)
        indent = len(match.group(1)) if match else None
        if match:
            found.append(line)
    return found


def workflow_findings(root: Path) -> list[Finding]:
    folder = root / ".github" / "workflows"
    workflows = {p: workflow_lines(p) for p in sorted(folder.glob("*.y*ml"))} if folder.is_dir() else {}
    if not workflows:
        return [Finding(NA, "OSPS-BR-01.01", _("No GitHub Actions workflow found.")),
                Finding(NA, "OSPS-BR-01.03", _("No GitHub Actions workflow found."))]
    injected = [p for p, lines in workflows.items() if any(UNTRUSTED_CONTEXT.search(x) for x in script_lines(lines))]
    privileged = [p for p, lines in workflows.items() if PRIVILEGED_TRIGGER.search("\n".join(lines))]
    exposed = [p for p in privileged if UNTRUSTED_CHECKOUT.search("\n".join(workflows[p]))]
    result = [Finding(GAP, "OSPS-BR-01.01", _("Untrusted input is expanded inside a script; pass it through env: instead: {}").format(listed(injected, root)))
              if injected else Finding(PASS, "OSPS-BR-01.01", _("No known untrusted input is expanded inside workflow scripts."))]
    if exposed:
        result.append(Finding(GAP, "OSPS-BR-01.03", _("A privileged trigger uses contributor-controlled code: {}").format(listed(exposed, root))))
    elif privileged:
        result.append(Finding(UNKNOWN, "OSPS-BR-01.03", _("Review that privileged triggers never run contributor code: {}").format(listed(privileged, root))))
    else:
        result.append(Finding(PASS, "OSPS-BR-01.03", _("No workflow uses a trigger that exposes credentials to contributor code.")))
    return result


def is_sensitive_file(path: Path) -> bool:
    name = path.name.lower()
    if name == ".env" or name.startswith(".env."):
        return not name.endswith((".example", ".sample", ".template"))
    if name in {"id_rsa", "id_dsa", "id_ecdsa", "id_ed25519"} or name.endswith((".pfx", ".p12")):
        return True
    return name.endswith((".pem", ".key")) and "PRIVATE KEY-----" in read_text(path)


def secret_finding(root: Path, files: list[Path] | None) -> Finding:
    control = "OSPS-BR-07.01"
    if files is None:
        return Finding(UNKNOWN, control, _("Not a Git repository; versioned files cannot be listed."))
    sensitive = [p for p in files if is_sensitive_file(p)]
    if sensitive:
        return Finding(GAP, control, _("Files that usually hold secrets are not ignored by Git: {}").format(listed(sensitive, root)))
    folder = root / ".github" / "workflows"
    text = "\n".join("\n".join(workflow_lines(p)) for p in folder.glob("*.y*ml")) if folder.is_dir() else ""
    if not SECRET_SCANNERS.search(text):
        return Finding(GAP, control, _("No secret scanner runs in CI."))
    return Finding(UNKNOWN, control, _("No secret-bearing files found and a workflow mentions a secret scanner; confirm in GitHub Actions that the scan ran and passed."))


EXECUTABLE_MAGIC = (b"\x7fELF", b"MZ", b"\xcf\xfa\xed\xfe", b"\xce\xfa\xed\xfe", b"\xca\xfe\xba\xbe", b"\0asm")
BINARY_LIBRARY_SUFFIXES = (".a", ".o", ".obj", ".lib", ".jar", ".war", ".pyc", ".whl", ".nupkg",
                           ".zip", ".tar", ".gz", ".tgz", ".bz2", ".xz", ".7z", ".rar")


def starts_with(path: Path, prefixes: tuple[bytes, ...]) -> bool:
    try:
        with path.open("rb") as handle:
            return handle.read(4).startswith(prefixes)
    except OSError:
        return False


def binary_findings(root: Path, files: list[Path] | None) -> list[Finding]:
    if files is None:
        return [Finding(UNKNOWN, c, _("Not a Git repository; versioned files cannot be listed."))
                for c in ("OSPS-QA-05.01", "OSPS-QA-05.02")]
    executables = [p for p in files if starts_with(p, EXECUTABLE_MAGIC)]
    opaque = [p for p in files if p not in executables and p.name.lower().endswith(BINARY_LIBRARY_SUFFIXES)]
    return [
        Finding(GAP, "OSPS-QA-05.01", _("Generated executables are versioned: {}").format(listed(executables, root))) if executables
        else Finding(PASS, "OSPS-QA-05.01", _("No compiled executable is versioned.")),
        Finding(GAP, "OSPS-QA-05.02", _("Binary files that cannot be reviewed are versioned: {}").format(listed(opaque, root))) if opaque
        else Finding(PASS, "OSPS-QA-05.02", _("No binary library or archive is versioned.")),
    ]


# Distinctive wording of common licenses approved by OSI or FSF.
FREE_LICENSE_TEXT = (
    "permission is hereby granted, free of charge, to any person obtaining a copy",
    "apache license version 2.0, january 2004",
    "gnu general public license version", "gnu lesser general public license version",
    "gnu affero general public license version",
    "mozilla public license version 2.0", "eclipse public license - v 2.0",
    "redistribution and use in source and binary forms, with or without modification, are permitted",
    "permission to use, copy, modify, and/or distribute this software for any purpose",
    "this is free and unencumbered software released into the public domain",
)


def free_license_recognized(root: Path) -> bool:
    text = " ".join((read_text(root / "LICENSE") or read_text(root / "COPYING")).lower().split())
    return "commons clause" not in text and any(t in text for t in FREE_LICENSE_TEXT)


INSECURE_URL = re.compile(r"\b(?:http|git|ftp)://(?!localhost\b|127\.|0\.0\.0\.0|\[::1\]|example\.)", re.I)
MANIFESTS = ("package.json", "pyproject.toml", "requirements*.txt", "setup.py", "Pipfile", "go.mod", "Cargo.toml",
             "Gemfile", "composer.json", "pom.xml", "build.gradle*", "*.csproj", "*.fsproj", "packages.config",
             "Package.swift", "pubspec.yaml", "mix.exs", "CMakeLists.txt", "conanfile.*", "vcpkg.json")

SECURITY_PLACEHOLDER = "PRIVATE_REPORTING_CHANNEL_NOT_CONFIGURED"
GITHUB_PRIVATE_REPORT = "/security/advisories/new"
CONTACT = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+|https://\S+")


def security_contact(root: Path) -> tuple[str, str]:
    """Status of the contact in SECURITY.md, used by the Level 1 and Level 2 requirements."""
    text = next((t for t in (read_text(root / d / "SECURITY.md") for d in ("", ".github", "docs")) if t), "")
    if not text:
        return GAP, _("SECURITY.md is missing.")
    if SECURITY_PLACEHOLDER in text:
        return GAP, _("SECURITY.md has no security contact yet.")
    if GITHUB_PRIVATE_REPORT in text:
        return UNKNOWN, _("SECURITY.md uses GitHub private reporting; confirm it is enabled in Settings > Advanced Security.")
    if CONTACT.search(text):
        return PASS, _("SECURITY.md names a security contact.")
    return GAP, _("SECURITY.md names no e-mail address or reporting link.")


def findings(state: dict, root: Path = ROOT, test_failure: str | None = None) -> list[Finding]:
    f: list[Finding] = []
    level = state["osps_target_level"]
    released, release_evidence = has_release(state, root)

    # Local Level 1 evidence.
    f.append(Finding(PASS if (root/"CONTRIBUTING.md").exists() else GAP,
                     "OSPS-GV-03.01", _("Contribution process is versioned.") if (root/"CONTRIBUTING.md").exists() else _("CONTRIBUTING.md is missing.")))
    # Local adapter: a license is demanded only once other people can get the project.
    license_required = released or state["production_deployed"]
    license_incomplete = not recognized_license(root) or license_text_pending(root)
    if license_incomplete and released is None and not license_required:
        license_status, license_msg = UNKNOWN, _("No complete license yet; confirm that the project has no release, which would require one.")
    elif license_incomplete and not license_required:
        license_status, license_msg = NA, _("No complete license yet; required at the first release or when production_deployed is true.")
    elif not recognized_license(root):
        license_status, license_msg = GAP, _("Select and commit the project license in a recognized location.")
    elif license_text_pending(root):
        license_status, license_msg = GAP, _("LICENSE is a bootstrap placeholder; replace it with the full license text.")
    else:
        license_status, license_msg = PASS, _("Recognized license location exists.")
    f.append(Finding(license_status, "OSPS-LE-03.01", license_msg))
    if license_incomplete:
        f.append(Finding(license_status, "OSPS-LE-02.01", _("No complete license text to evaluate.")))
    elif free_license_recognized(root):
        f.append(Finding(PASS, "OSPS-LE-02.01", _("License text matches a common OSI/FSF-approved license.")))
    else:
        f.append(Finding(UNKNOWN, "OSPS-LE-02.01", _("License text not recognized; confirm that it is OSI or FSF approved.")))

    files = repository_files(root)
    contact_status, contact_msg = security_contact(root)
    f.append(Finding(contact_status, "OSPS-VM-02.01", contact_msg))
    f.append(secret_finding(root, files))
    f.extend(binary_findings(root, files))
    f.extend(workflow_findings(root))
    insecure = [p for p in (root/"README.md", root/"SECURITY.md", root/"CONTRIBUTING.md", root/"docs"/"RELEASE.md")
                if INSECURE_URL.search(read_text(p))]
    f.append(Finding(GAP if insecure else PASS, "OSPS-BR-03.01",
                     _("Unencrypted links found; use https: {}").format(listed(insecure, root)) if insecure else _("Project documents link only to encrypted addresses.")))
    if not source_files_present(root):
        f.append(Finding(NA, "OSPS-QA-02.01", _("No project implementation observed yet.")))
    elif any(p.match(pattern) for p in files or [] for pattern in MANIFESTS):
        f.append(Finding(PASS, "OSPS-QA-02.01", _("Dependency manifest found.")))
    else:
        f.append(Finding(UNKNOWN, "OSPS-QA-02.01", _("No known dependency manifest found; add one or confirm there are no direct dependencies.")))

    # Platform facts cannot be proved locally.
    for control, msg in [
        ("OSPS-AC-01.01", _("MFA enforcement must be verified on the authoritative repository/platform.")),
        ("OSPS-AC-02.01", _("Collaborator least-privilege defaults must be verified on the platform.")),
        ("OSPS-AC-03.01", _("Primary-branch direct-commit protection must be verified via repository rules/branch protection.")),
        ("OSPS-AC-03.02", _("Primary-branch deletion protection must be verified on the platform.")),
        ("OSPS-GV-02.01", _("Confirm that Issues or Discussions are open to the public.")),
        ("OSPS-QA-01.01", _("Confirm that the repository is publicly readable.")),
        ("OSPS-QA-01.02", _("Confirm that the change history is publicly readable.")),
        ("OSPS-QA-04.01", _("If the project spans several repositories, confirm that the documentation lists them.")),
    ]:
        f.append(Finding(UNKNOWN, control, msg))

    # Only running the project's own tests proves that they pass.
    f.append(project_test_finding(state, root, test_failure))

    # Release-conditioned documentation.
    f.append(Finding(UNKNOWN if released is None else INFO, "RELEASE-TRIGGER", release_evidence))
    release_doc = root/"docs"/"RELEASE.md"
    readme = root/"README.md"
    if released:
        basic_usage_ok = readme.exists() and "STATUS: NOT_RELEASED" not in readme.read_text(encoding="utf-8", errors="replace")
        f.append(Finding(PASS if basic_usage_ok else GAP, "OSPS-DO-01.01", _("Basic user guidance updated.") if basic_usage_ok else _("First release observed: replace bootstrap usage placeholder with real basic user guidance.")))
        f.append(Finding(PASS if not contains_placeholder(release_doc) else GAP, "RELEASE-DOC-ADAPTER", _("Release documentation placeholders cleared.") if not contains_placeholder(release_doc) else _("First release observed: complete docs/RELEASE.md for applicable release-conditioned controls.")))
        defects_ok = mentions_defect_reporting(readme) or (
            mentions_defect_reporting(release_doc) and not contains_placeholder(release_doc))
        f.append(Finding(PASS if defects_ok else GAP, "OSPS-DO-02.01", _("Defect-reporting guide found.") if defects_ok else _("First release observed: document how to report defects under a 'Defect reporting' heading.")))
        f.append(Finding(license_status, "OSPS-LE-03.02", _("The released source includes the license file.") if license_status == PASS else license_msg))
        f.append(Finding(UNKNOWN, "OSPS-LE-02.02", _("Confirm that released assets use an OSI or FSF approved license.")))
        f.append(Finding(UNKNOWN, "OSPS-BR-03.02", _("Confirm that releases are distributed only over authenticated channels.")))
    else:
        # Without the tags, "not applicable" would hide a release that this copy cannot see.
        status = UNKNOWN if released is None else NA
        for control in ("OSPS-DO-01.01", "OSPS-DO-02.01", "OSPS-LE-02.02", "OSPS-LE-03.02", "OSPS-BR-03.02"):
            f.append(Finding(status, control, _("Applies when the project has made a release.")))
        f.append(Finding(status, "RELEASE-DOC-ADAPTER", _("Applies when the project has made a release.")))

    # Level 2/3 local checks.
    if level >= 2:
        workflow = root/".github"/"workflows"/"verify.yml"
        f.append(Finding(UNKNOWN if workflow.exists() else GAP, "OSPS-QA-06.01", _("A verification workflow exists; confirm in GitHub Actions that it runs the project tests and passes before a change is accepted.") if workflow.exists() else _("Level 2 target requires an automated test suite in CI before acceptance.")))
        f.append(Finding(contact_status, "OSPS-VM-03.01", contact_msg))
    else:
        f.append(Finding(NA, "OSPS-QA-06.01", _("Local adapter activates this check at OSPS target Level 2+.")))
        f.append(Finding(NA, "OSPS-VM-03.01", _("Control applies to OSPS Level 2+.")))

    if level >= 3:
        testing = (root/"docs"/"TESTING.md").read_text(encoding="utf-8", errors="replace") if (root/"docs"/"TESTING.md").exists() else ""
        has_testing_doc = any(marker in testing for marker in ("Canonical local verification", "Verificação local canônica"))
        f.append(Finding(PASS if has_testing_doc else GAP,
                         "OSPS-QA-06.02", _("Test execution documentation found.") if has_testing_doc else _("Document when and how tests run.")))
        f.append(Finding(UNKNOWN, "OSPS-VM-05.*", _("Level 3 SCA policy/enforcement requires technology-specific configuration and hosted evidence.")))
        f.append(Finding(UNKNOWN, "OSPS-VM-06.*", _("Level 3 SAST policy/enforcement requires technology-specific configuration and hosted evidence.")))
        if released:
            f.append(Finding(UNKNOWN, "OSPS-QA-02.02", _("For compiled released assets, verify that an SBOM is produced and delivered.")))
        else:
            f.append(Finding(UNKNOWN if released is None else NA, "OSPS-QA-02.02", _("SBOM release condition not activated.")))
    else:
        f.append(Finding(NA, "OSPS-QA-06.02", _("Control applies to OSPS Level 3.")))

    # Maturity reassessment signal; never auto-promotes.
    if state["project_kind"] == "code" and state["maintainers_count"] >= 2 and state["consistent_users"] in {"small", "large"} and level < 2:
        f.append(Finding(REASSESS, "OSPS-MATURITY", _("Recorded facts now match the OSPS Level 2 audience description; reassess target level rather than auto-promoting.")))
    if state["project_kind"] == "code" and state["consistent_users"] == "large" and level < 3:
        f.append(Finding(REASSESS, "OSPS-MATURITY", _("Recorded user population is 'large'; reassess Level 3 applicability rather than auto-promoting.")))

    f.append(Finding(INFO, "PRODUCT-STAGE", _("product_stage={} is descriptive only and has no normative effect.").format(state['product_stage'])))
    return f


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true", help=_("return non-zero when applicable local GAPs exist"))
    ap.add_argument("--run-tests", action="store_true",
                    help=_("run the project test commands declared in verify_commands; a failure always returns non-zero"))
    args = ap.parse_args(argv)
    # A legacy Windows code page must not abort the report over a character it lacks.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    try:
        state = load_state()
    except Exception as exc:
        print(f"GAP STATE {exc}")
        return 2

    # Run first, so the report below reflects this execution.
    commands = state.get("verify_commands", [])
    test_failure = run_project_tests(commands) if args.run_tests and commands else None
    fs = findings(state, test_failure=test_failure)
    print(f"OSPS_BASELINE={state['osps_baseline_version']}")
    print(f"OSPS_TARGET_LEVEL={state['osps_target_level']}")
    print(f"PRODUCT_STAGE={state['product_stage']}", _("(non-normative)"))
    print("---")
    for x in fs:
        print(f"{x.status:30} {x.control:20} {x.message}")

    gaps = [x for x in fs if x.status == GAP]
    reassess = [x for x in fs if x.status == REASSESS]
    print("---")
    print(f"LOCAL_GAPS={len(gaps)}")
    print(_("NOT_VERIFIED_LOCALLY={} (UNKNOWN_EXTERNAL findings; confirm each one as its message says)").format(sum(x.status == UNKNOWN for x in fs)))
    print(f"MATURITY_REASSESSMENT_SIGNALS={len(reassess)}")
    if not state["enforce_local_gaps"]:
        print(_("ENFORCEMENT=REPORT_ONLY (set policy/project-state.json enforce_local_gaps=true when bootstrap gates are ready)"))
    else:
        print("ENFORCEMENT=ENABLED")

    # A failed test is a fact, not a pending gap, so report-only mode does not hide it.
    if test_failure:
        return 1
    if (args.strict or state["enforce_local_gaps"]) and gaps:
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
