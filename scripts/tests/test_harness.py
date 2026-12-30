import json
import subprocess
import tempfile
import unittest
from pathlib import Path
import importlib.util
import sys

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("harness", ROOT / "scripts" / "harness.py")
h = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = h
spec.loader.exec_module(h)

class HarnessTests(unittest.TestCase):
    def base_state(self):
        return json.loads((ROOT / "policy" / "project-state.json").read_text(encoding="utf-8"))

    def test_bootstrap_does_not_treat_product_stage_as_maturity(self):
        s = self.base_state()
        s["product_stage"] = "MVP"
        s["osps_target_level"] = 1
        fs = h.findings(s, ROOT)
        self.assertTrue(any(x.control == "PRODUCT-STAGE" and x.status == h.INFO for x in fs))

    def test_release_activates_release_conditioned_checks(self):
        s = self.base_state()
        s["release"]["made"] = True
        with tempfile.TemporaryDirectory() as tmpdir:
            readme = Path(tmpdir) / "README.md"
            for text, expected in (("**STATUS: NOT_RELEASED**", h.GAP), ("Run `app --help`.", h.PASS)):
                with self.subTest(readme=text):
                    readme.write_text(text, encoding="utf-8")
                    finding = next(x for x in h.findings(s, Path(tmpdir)) if x.control == "OSPS-DO-01.01")
                    self.assertEqual(finding.status, expected)

    def test_level_two_reassessment_is_signal_not_auto_promotion(self):
        s = self.base_state()
        s["maintainers_count"] = 2
        s["consistent_users"] = "small"
        s["osps_target_level"] = 1
        fs = h.findings(s, ROOT)
        self.assertTrue(any(x.control == "OSPS-MATURITY" and x.status == h.REASSESS for x in fs))
        self.assertEqual(s["osps_target_level"], 1)

    def test_external_controls_remain_unknown(self):
        s = self.base_state()
        fs = h.findings(s, ROOT)
        self.assertTrue(any(x.control == "OSPS-AC-03.01" and x.status == h.UNKNOWN for x in fs))

    def status(self, root, control, **changes):
        state = {**self.base_state(), **changes}
        found = [x.status for x in h.findings(state, Path(root)) if x.control == control]
        self.assertEqual(len(found), 1, f"{control} must be reported exactly once")
        return found[0]

    def git_project(self, tmpdir, files):
        subprocess.run(["git", "init", "-q", tmpdir], check=True)
        for name, content in files.items():
            path = Path(tmpdir) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
        return Path(tmpdir)

    def test_missing_tags_never_look_like_no_release(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            origin, copies = Path(tmpdir) / "origin", Path(tmpdir)
            origin.mkdir()

            def git(*args):
                subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid", *args],
                               cwd=origin, check=True, capture_output=True)

            git("init", "-q")
            git("commit", "-qm", "init", "--allow-empty")
            self.assertEqual(self.status(origin, "OSPS-DO-01.01"), h.NA)
            git("commit", "-qm", "second", "--allow-empty")
            git("tag", "v1.0.0", "HEAD~1")
            cases = (("full", [], h.GAP, h.INFO), ("shallow", ["--depth", "1"], h.UNKNOWN, h.UNKNOWN),
                     ("no-tags", ["--no-tags"], h.UNKNOWN, h.UNKNOWN))
            for name, options, usage, trigger in cases:
                with self.subTest(clone=name):
                    git("clone", "-q", *options, origin.as_uri(), str(copies / name))
                    self.assertEqual(self.status(copies / name, "OSPS-DO-01.01"), usage)
                    self.assertEqual(self.status(copies / name, "OSPS-LE-03.01"), usage)
                    self.assertEqual(self.status(copies / name, "RELEASE-TRIGGER"), trigger)
            (copies / "no-git").mkdir()
            self.assertEqual(self.status(copies / "no-git", "OSPS-DO-01.01"), h.UNKNOWN)

    def test_every_level_one_requirement_is_reported_once(self):
        self.assertEqual(len(h.LEVEL_1_REQUIREMENTS), 24)
        with tempfile.TemporaryDirectory() as empty:
            for root in (ROOT, Path(empty)):
                for level in (1, 2, 3):
                    for released in (False, True):
                        with self.subTest(root=root, level=level, released=released):
                            state = self.base_state()
                            state["osps_target_level"] = level
                            state["release"]["made"] = released
                            controls = [x.control for x in h.findings(state, root)]
                            for control in h.LEVEL_1_REQUIREMENTS:
                                self.assertEqual(controls.count(control), 1, control)

    def test_security_contact(self):
        cases = (
            (None, h.GAP),
            ("**STATUS: PRIVATE_REPORTING_CHANNEL_NOT_CONFIGURED**", h.GAP),
            ("Please be careful.", h.GAP),
            ("[Report](../../security/advisories/new)", h.UNKNOWN),
            ("Write to security@example.org.", h.PASS),
            ("See https://example.org/logo.png", h.UNKNOWN),
        )
        for text, expected in cases:
            with self.subTest(text=text), tempfile.TemporaryDirectory() as tmpdir:
                if text is not None:
                    (Path(tmpdir) / "SECURITY.md").write_text(text, encoding="utf-8")
                self.assertEqual(self.status(tmpdir, "OSPS-VM-02.01"), expected)
                self.assertEqual(self.status(tmpdir, "OSPS-VM-03.01", osps_target_level=2), expected)

    def test_secret_bearing_files(self):
        scan = {".github/workflows/ci.yml": "jobs:\n  s:\n    steps:\n      - run: gitleaks git .\n"}
        key = "-----BEGIN PRIVATE KEY-----\n"
        cases = (
            # The scanner's name in a workflow does not prove that the scan ran.
            ({**scan, ".env.example": "A=1"}, h.UNKNOWN),
            ({**scan, "cert.pem": "-----BEGIN CERTIFICATE-----"}, h.UNKNOWN),
            ({**scan, ".env": "A=1", ".gitignore": ".env\n"}, h.UNKNOWN),
            ({**scan, ".env": "A=1"}, h.GAP),
            ({**scan, "config/.env.production": "A=1"}, h.GAP),
            ({**scan, "deploy/server.pem": key}, h.GAP),
            ({".github/workflows/ci.yml": "# gitleaks\non: push\n"}, h.GAP),
        )
        for files, expected in cases:
            with self.subTest(files=list(files)), tempfile.TemporaryDirectory() as tmpdir:
                self.assertEqual(self.status(self.git_project(tmpdir, files), "OSPS-BR-07.01"), expected)
        with tempfile.TemporaryDirectory() as tmpdir:
            self.assertEqual(self.status(tmpdir, "OSPS-BR-07.01"), h.UNKNOWN)

    def test_versioned_binaries(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = self.git_project(tmpdir, {"logo.png": b"\x89PNG\r\n", "src/main.c": "int main;"})
            self.assertEqual(self.status(root, "OSPS-QA-05.01"), h.PASS)
            self.assertEqual(self.status(root, "OSPS-QA-05.02"), h.PASS)
            (root / "tool.exe").write_bytes(b"MZ\x90\x00")
            (root / "vendor.jar").write_bytes(b"PK\x03\x04")
            self.assertEqual(self.status(root, "OSPS-QA-05.01"), h.GAP)
            self.assertEqual(self.status(root, "OSPS-QA-05.02"), h.GAP)

    def test_workflow_risks(self):
        step = "jobs:\n  a:\n    steps:\n"
        head = "        with:\n          ref: ${{ github.event.pull_request.head.sha }}\n"
        cases = (
            ("on: push\n" + step + "      - run: echo ok\n", h.PASS, h.PASS),
            ("on: push\n" + step + '      - run: echo "${{ github.event.pull_request.title }}"\n', h.GAP, h.PASS),
            ("on: push\n" + step + "      - run: echo ${{ github.event.issue['title'] }}\n", h.GAP, h.PASS),
            ("on: push\n" + step + '      - run: echo ${{ github["head_ref"] }}\n', h.GAP, h.PASS),
            ("on: push\n" + step + "      - run: |\n          echo one\n          echo ${{ github.head_ref }}\n", h.GAP, h.PASS),
            ("on: push\n" + step + "      - env:\n          T: ${{ github.event.issue.title }}\n        run: echo \"$T\"\n", h.PASS, h.PASS),
            ("on: push\n" + step + "      - run: echo ${{ github.event.pull_request.number }}\n", h.PASS, h.PASS),
            ("# never use pull_request_target\non: push\n", h.PASS, h.PASS),
            ("on: pull_request_target\n" + step + "      - run: echo ok\n", h.PASS, h.UNKNOWN),
            ("on: pull_request_target\n" + step + "      - uses: actions/checkout@v4\n" + head, h.PASS, h.GAP),
        )
        for text, injection, privilege in cases:
            with self.subTest(text=text), tempfile.TemporaryDirectory() as tmpdir:
                root = self.git_project(tmpdir, {".github/workflows/ci.yml": text})
                self.assertEqual(self.status(root, "OSPS-BR-01.01"), injection)
                self.assertEqual(self.status(root, "OSPS-BR-01.03"), privilege)

    def test_injection_in_a_local_action(self):
        action = "runs:\n  using: composite\n  steps:\n    - run: echo {}\n      shell: bash\n"
        workflow = {".github/workflows/ci.yml": "on: push\njobs: {}\n"}
        for name in (".github/actions/x/action.yml", "action.yaml"):
            for others in ({}, workflow):
                for value, expected in (("${{ github.event.issue.title }}", h.GAP), ("ok", h.PASS)):
                    with self.subTest(name=name, value=value, others=others), tempfile.TemporaryDirectory() as tmpdir:
                        root = self.git_project(tmpdir, {**others, name: action.format(value)})
                        self.assertEqual(self.status(root, "OSPS-BR-01.01"), expected)

    def test_license_links_and_dependencies(self):
        cases = (
            ("OSPS-LE-02.01", {"LICENSE": "MIT License\n\nPermission is hereby granted, free of charge, to any person obtaining a\ncopy of"}, h.PASS),
            ("OSPS-LE-02.01", {"LICENSE": "All rights reserved."}, h.UNKNOWN),
            ("OSPS-BR-03.01", {"README.md": "https://example.org http://localhost:8000"}, h.PASS),
            ("OSPS-BR-03.01", {"README.md": "Download from http://downloads.test/app"}, h.GAP),
            ("OSPS-QA-02.01", {"README.md": "x"}, h.NA),
            ("OSPS-QA-02.01", {"src/a.js": "1", "package.json": "{}"}, h.PASS),
            ("OSPS-QA-02.01", {"src/a.sh": "1"}, h.UNKNOWN),
        )
        for control, files, expected in cases:
            with self.subTest(control=control, files=list(files)), tempfile.TemporaryDirectory() as tmpdir:
                self.assertEqual(self.status(self.git_project(tmpdir, files), control), expected)

    def test_license_is_demanded_only_at_release_or_when_online(self):
        released = {"made": True, "version": "1.0.0", "evidence": None}
        for files in ({}, {"LICENSE": h.LICENSE_PENDING_MARKER}):
            with self.subTest(files=files), tempfile.TemporaryDirectory() as tmpdir:
                root = self.git_project(tmpdir, files)
                for control in ("OSPS-LE-03.01", "OSPS-LE-02.01"):
                    self.assertEqual(self.status(root, control), h.NA)
                    self.assertEqual(self.status(root, control, release=released), h.GAP)
                    self.assertEqual(self.status(root, control, production_deployed=True), h.GAP)

    def test_multistack_test_detection(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            (tmp / "tests").mkdir()
            (tmp / "tests" / "AppTests.cs").write_text("// test", encoding="utf-8")
            (tmp / "tests" / "test_harness.py").write_text("# harness", encoding="utf-8")
            (tmp / "spec").mkdir()
            (tmp / "spec" / "user_spec.rb").write_text("# spec", encoding="utf-8")
            (tmp / "src").mkdir()
            (tmp / "src" / "app.test.ts").write_text("// colocated", encoding="utf-8")
            (tmp / "src" / "main.ts").write_text("// source", encoding="utf-8")
            found = h.project_test_files(tmp)
            names = {p.name for p in found}
            self.assertIn("AppTests.cs", names)
            self.assertIn("user_spec.rb", names)
            self.assertIn("app.test.ts", names)
            self.assertNotIn("main.ts", names)
            self.assertNotIn("test_harness.py", names)

    def test_project_tests_pass_only_when_they_run_and_succeed(self):
        def finding(root, commands, failure=None):
            state = {**self.base_state(), "verify_commands": commands}
            return next(x for x in h.findings(state, root, failure) if x.control == "DORA-CI-ADAPTER")

        ok = [["python", "-c", "pass"]]
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            self.assertEqual(finding(root, []).status, h.NA)
            (root / "src").mkdir()
            (root / "src" / "main.go").write_text("package main", encoding="utf-8")
            (root / "tests").mkdir()
            for name in h.HARNESS_TEST_FILES:
                (root / "tests" / name).write_text("# template test", encoding="utf-8")
            self.assertEqual(h.project_test_files(root), [])
            without_tests = finding(root, [])
            (root / "tests" / "notes.txt").write_text("not a test", encoding="utf-8")
            undeclared = finding(root, [])
            self.assertEqual((without_tests.status, undeclared.status), (h.GAP, h.GAP))
            self.assertNotEqual(without_tests.message, undeclared.message)
            self.assertEqual(finding(root, ok).status, h.UNKNOWN)
            self.assertEqual(finding(root, ok, h.run_project_tests(ok, root)).status, h.PASS)
            failed = [["python", "-c", "raise SystemExit(3)"]]
            self.assertEqual(finding(root, failed, h.run_project_tests(failed, root)).status, h.GAP)

    def test_project_commands_run_in_order_and_stop_at_the_first_failure(self):
        def touch(name):
            return ["python", "-c", f"open({name!r}, 'w').close()"]

        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            failure = h.run_project_tests([touch("a"), ["python", "-c", "raise SystemExit(3)"], touch("b")], root)
            self.assertIn("3", failure)
            self.assertTrue((root / "a").exists())
            self.assertFalse((root / "b").exists())
            self.assertIn("no-such-program", h.run_project_tests([["no-such-program"]], root))

    def test_a_script_of_the_project_runs_by_the_same_name_on_every_system(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            script = root / "check"
            script.write_bytes(b"#!/bin/sh\nexit $1\n")
            script.chmod(0o755)
            (root / "check.bat").write_bytes(b"@exit /b %1\r\n")
            self.assertEqual(h.run_project_tests([["./check", "0"]], root), "")
            self.assertIn("7", h.run_project_tests([["./check", "7"]], root))

    def test_a_failing_project_test_fails_the_verification_in_report_only_mode(self):
        for code in (0, 5):
            with self.subTest(code=code), tempfile.TemporaryDirectory() as tmpdir:
                scripts = Path(tmpdir) / "scripts"
                scripts.mkdir()
                for path in (ROOT / "scripts").glob("*.*"):
                    if path.is_file():
                        (scripts / path.name).write_bytes(path.read_bytes())
                state = {**self.base_state(), "enforce_local_gaps": False,
                         "verify_commands": [["python", "-c", f"raise SystemExit({code})"]]}
                (Path(tmpdir) / "policy").mkdir()
                (Path(tmpdir) / "policy" / h.SCHEMA_FILE.name).write_bytes(h.SCHEMA_FILE.read_bytes())
                (Path(tmpdir) / "policy" / "project-state.json").write_text(json.dumps(state), encoding="utf-8")

                def run(*args, scripts=scripts):
                    return subprocess.run([sys.executable, str(scripts / "harness.py"), *args], capture_output=True).returncode

                self.assertEqual(run(), 0)
                self.assertEqual(run("--run-tests"), 1 if code else 0)

    def test_verify_commands_format(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "state.json"
            state = self.base_state()
            for value in ("npm test", ["npm test"], [[]], [[""]], [["npm", 1]], None):
                with self.subTest(value=value):
                    path.write_text(json.dumps({**state, "verify_commands": value}), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        h.load_state(path)
            state.pop("verify_commands", None)
            path.write_text(json.dumps(state), encoding="utf-8")
            h.load_state(path)

    def test_a_workflow_file_does_not_prove_that_ci_runs_tests(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = self.git_project(tmpdir, {"README.md": "x"})
            self.assertEqual(self.status(root, "OSPS-QA-06.01", osps_target_level=2), h.GAP)
            self.git_project(tmpdir, {".github/workflows/verify.yml": "name: x\n"})
            self.assertEqual(self.status(root, "OSPS-QA-06.01", osps_target_level=2), h.UNKNOWN)

    def test_code_is_found_in_any_folder_and_language(self):
        cases = (
            *((name, h.GAP) for name in (
                "src/index.js", "main.go", "index.js", "Program.cs", "myapp/__init__.py", "backend/main.py",
                "Sources/App/main.swift", "cmd/main.go", "src/data.xyz", "scripts/job.py", "Main.PY")),
            # Too ambiguous to demand tests, but never reported as "nothing here yet".
            *((name, h.UNKNOWN) for name in ("index.html", "deploy.sh", "main.unknownlang", "tool")),
            *((name, h.NA) for name in (
                "README.md", "package.json", "Makefile", "docs/conf.py", ".github/x.js", "vite.config.js",
                "scripts/harness.py", "scripts/tests/test_harness.py", "tests/a.py", "backend/tests/a.py")),
        )
        for git in (True, False):
            for name, expected in cases:
                with self.subTest(name=name, git=git), tempfile.TemporaryDirectory() as tmpdir:
                    root = self.git_project(tmpdir, {name: "x"})
                    if not git:
                        (root / ".git").rename(root / ".not-git")
                    self.assertEqual(self.status(root, "DORA-CI-ADAPTER"), expected)
                    if expected == h.NA:
                        self.assertEqual(self.status(root, "OSPS-QA-02.01"), h.NA)
                    else:
                        self.assertNotEqual(self.status(root, "OSPS-QA-02.01"), h.NA)

    def test_ignored_files_are_not_the_project(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = self.git_project(tmpdir, {"build/out.js": "1", ".gitignore": "build/\n", "node_modules/a/a.js": "1"})
            self.assertEqual(self.status(root, "DORA-CI-ADAPTER"), h.NA)

    def test_the_template_alone_has_no_implementation(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            for name in h.TEMPLATE_SCRIPTS:
                self.assertTrue((ROOT / name).is_file(), name)
            root = self.git_project(tmpdir, {name: "x" for name in h.TEMPLATE_SCRIPTS})
            self.assertEqual(h.implementation_files(root), ([], []))

    def test_state_file_must_follow_the_schema(self):
        def change(**changes):
            return {**self.base_state(), **changes}

        release = self.base_state()["release"]
        missing = self.base_state()
        del missing["product_stage"]
        cases = (
            (change(release={**release, "made": "true"}), "release.made"),
            (change(release={"made": True}), "release.version"),
            (change(verify_comands=[["false"]]), "verify_comands"),
            (change(maintainers_count=True), "maintainers_count"),
            (change(maintainers_count=-1), "maintainers_count"),
            (change(project_kind="other"), "project_kind"),
            (change(schema_version=2), "schema_version"),
            (missing, "product_stage"),
            ([], "project-state.json"),
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "state.json"
            for state, field in cases:
                with self.subTest(field=field):
                    path.write_text(json.dumps(state), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, field.replace(".", r"\.")):
                        h.load_state(path)
            path.write_text(json.dumps(self.base_state()), encoding="utf-8")
            h.load_state(path)

    def test_the_schema_uses_only_keywords_that_the_harness_checks(self):
        checked = {"type", "const", "enum", "minimum", "maximum", "minLength", "minItems", "items", "required",
                   "properties", "additionalProperties", "description", "title", "$schema"}

        def walk(schema):
            self.assertLessEqual(set(schema), checked)
            for child in (*schema.get("properties", {}).values(), *([schema["items"]] if "items" in schema else [])):
                walk(child)

        walk(json.loads(h.SCHEMA_FILE.read_text(encoding="utf-8")))

    def test_level_three_testing_doc_check(self):
        s = self.base_state()
        s["osps_target_level"] = 3
        fs = h.findings(s, ROOT)
        self.assertTrue(any(x.control == "OSPS-QA-06.02" and x.status == h.PASS for x in fs))

    def test_osps_target_level_requires_non_boolean_integer_in_range(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            state_path = Path(tmpdir) / "state.json"
            for value in (1, 2, 3):
                with self.subTest(value=value):
                    state = self.base_state()
                    state["osps_target_level"] = value
                    state_path.write_text(json.dumps(state), encoding="utf-8")
                    self.assertEqual(h.load_state(state_path)["osps_target_level"], value)

            for value in (True, False, 0, 4, 1.0, "1"):
                with self.subTest(value=value):
                    state = self.base_state()
                    state["osps_target_level"] = value
                    state_path.write_text(json.dumps(state), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        h.load_state(state_path)

if __name__ == "__main__":
    unittest.main()
