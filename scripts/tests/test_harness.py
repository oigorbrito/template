import copy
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
            ({**scan, ".env.example": "A=1"}, h.PASS),
            ({**scan, "cert.pem": "-----BEGIN CERTIFICATE-----"}, h.PASS),
            ({**scan, ".env": "A=1", ".gitignore": ".env\n"}, h.PASS),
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

    def test_template_tests_alone_are_not_project_tests(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            (tmp / "src").mkdir()
            (tmp / "src" / "main.go").write_text("package main", encoding="utf-8")
            (tmp / "tests").mkdir()
            for name in h.HARNESS_TEST_FILES:
                (tmp / "tests" / name).write_text("# template test", encoding="utf-8")
            state = self.base_state()
            finding = next(x for x in h.findings(state, tmp) if x.control == "DORA-CI-ADAPTER")
            self.assertEqual(finding.status, h.GAP)
            self.assertEqual(h.project_test_files(tmp), [])

    def test_product_test_is_detected_alongside_template_tests(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            (tmp / "src").mkdir()
            (tmp / "src" / "main.go").write_text("package main", encoding="utf-8")
            (tmp / "tests").mkdir()
            (tmp / "tests" / "test_harness.py").write_text("# template test", encoding="utf-8")
            product_test = tmp / "tests" / "test_service.py"
            product_test.write_text("def test_service(): pass", encoding="utf-8")
            state = self.base_state()
            finding = next(x for x in h.findings(state, tmp) if x.control == "DORA-CI-ADAPTER")
            self.assertEqual(finding.status, h.PASS)
            self.assertEqual(h.project_test_files(tmp), [product_test])

    def test_agnostic_source_detection(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            self.assertFalse(h.source_files_present(tmp))
            (tmp / "cmd").mkdir()
            (tmp / "cmd" / "main.go").write_text("package main", encoding="utf-8")
            self.assertTrue(h.source_files_present(tmp))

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
