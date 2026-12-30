import copy
import json
import tempfile
import unittest
from pathlib import Path
import importlib.util
import sys

ROOT = Path(__file__).resolve().parents[1]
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
