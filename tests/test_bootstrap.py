import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("bootstrap", ROOT / "scripts" / "bootstrap.py")
b = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = b
spec.loader.exec_module(b)

harness_spec = importlib.util.spec_from_file_location("bootstrap_harness", ROOT / "scripts" / "harness.py")
harness = importlib.util.module_from_spec(harness_spec)
sys.modules[harness_spec.name] = harness
harness_spec.loader.exec_module(harness)
HARNESS_TEST_FILES = harness.HARNESS_TEST_FILES


TEMPLATE_REPOSITORY = "oigorbrito/template"
NESTED_RUN = "TEMPLATE_BOOTSTRAP_NESTED_RUN"
TEMPLATE_README = f"{b.TEMPLATE_TITLE}\n\n## Project purpose\n\n{b.TEMPLATE_PURPOSE}\n"
TEMPLATE_LICENSE = b.license_text("MIT", b.TEMPLATE_LICENSE_HOLDER, b.TEMPLATE_LICENSE_YEAR)


class BootstrapTests(unittest.TestCase):
    """These tests also ship to derived projects, so they must not assume that the
    repository's own README.md or LICENSE is still the template's."""

    def new_project(self, tmpdir):
        project = Path(tmpdir) / "new-project"
        shutil.copytree(ROOT, project, ignore=shutil.ignore_patterns(
            ".git", "__pycache__", "*.pyc", "node_modules", ".venv"))
        # Start from template content even when this runs in a bootstrapped project.
        # TemplateContentTests keeps these fixtures honest against the real files.
        if b.TEMPLATE_TITLE not in (project / "README.md").read_text(encoding="utf-8"):
            (project / "README.md").write_text(TEMPLATE_README, encoding="utf-8")
        (project / "LICENSE").write_text(TEMPLATE_LICENSE, encoding="utf-8")
        env = os.environ.copy()
        env["GIT_CONFIG_NOSYSTEM"] = "1"
        env["GIT_CONFIG_GLOBAL"] = os.devnull
        env[NESTED_RUN] = "1"
        # The copy is a derived project, not the template repository.
        env.pop("GITHUB_REPOSITORY", None)
        subprocess.run(["git", "init", "-q", str(project)], check=True, env=env)
        return project, env

    def bootstrap(self, project, env, spdx):
        return subprocess.run(
            [sys.executable, str(project / "scripts" / "bootstrap.py"),
             "--name", "sample-service", "--description", "Temporary bootstrap test.",
             "--author", "Test Maintainer", "--spdx", spdx],
            cwd=project, env=env, capture_output=True, text=True,
        )

    @unittest.skipIf(os.environ.get(NESTED_RUN), "already running inside a bootstrapped copy")
    def test_new_project_passes_harness_and_template_suite(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            result = self.bootstrap(project, env, "MIT")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

            license_text = (project / "LICENSE").read_text(encoding="utf-8")
            state = json.loads((project / "policy" / "project-state.json").read_text(encoding="utf-8"))
            readme = (project / "README.md").read_text(encoding="utf-8")
            self.assertTrue(license_text.startswith("MIT License\n"))
            self.assertIn("Test Maintainer\n", license_text)
            self.assertNotIn(b.TEMPLATE_LICENSE_HOLDER, license_text)
            self.assertEqual(state["notes"], "sample-service: Temporary bootstrap test.")
            self.assertTrue(readme.startswith("# sample-service\n"))

            modules = sorted(p.stem for p in (project / "tests").glob("test_*.py")
                             if p.name in HARNESS_TEST_FILES)
            suite = subprocess.run([sys.executable, "-m", "unittest", *modules],
                                   cwd=project / "tests", env=env, capture_output=True, text=True)
            self.assertEqual(suite.returncode, 0, suite.stdout + suite.stderr)

    def test_non_mit_license_is_reported_as_pending(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            result = self.bootstrap(project, env, "Apache-2.0")
            license_text = (project / "LICENSE").read_text(encoding="utf-8")
            self.assertIn("SPDX-License-Identifier: Apache-2.0", license_text)
            self.assertIn("Test Maintainer", license_text)
            self.assertNotIn("MIT License", license_text)
            self.assertIn("[ACTION REQUIRED]", result.stdout)
            self.assertRegex(result.stdout, r"(?m)^GAP +OSPS-LE-03\.01 ")

    def test_existing_project_license_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            (project / "LICENSE").write_text("Our own license\n", encoding="utf-8")
            result = self.bootstrap(project, env, "MIT")
            self.assertEqual((project / "LICENSE").read_text(encoding="utf-8"), "Our own license\n")
            self.assertIn("[KEPT] LICENSE", result.stdout)

    def test_update_readme_replaces_template_placeholders(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_readme = Path(tmpdir) / "README.md"
            tmp_readme.write_text(TEMPLATE_README, encoding="utf-8")

            original_readme = b.README_FILE
            try:
                b.README_FILE = tmp_readme
                b.update_readme("my-service", "Minimal HTTP service.")
            finally:
                b.README_FILE = original_readme

            updated = tmp_readme.read_text(encoding="utf-8")
            self.assertTrue(updated.startswith("# my-service\n"))
            self.assertIn("Minimal HTTP service.", updated)
            self.assertNotIn("**STATUS: UNDEFINED**", updated)

    def test_update_project_state_updates_notes(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_state = Path(tmpdir) / "project-state.json"
            tmp_state.write_text((ROOT / "policy" / "project-state.json").read_text(encoding="utf-8"), encoding="utf-8")

            original_state = b.STATE_FILE
            try:
                b.STATE_FILE = tmp_state
                b.update_project_state("my-service", "Maintainer", "Minimal HTTP service.")
            finally:
                b.STATE_FILE = original_state

            data = json.loads(tmp_state.read_text(encoding="utf-8"))
            self.assertEqual(data["notes"], "my-service: Minimal HTTP service.")


@unittest.skipUnless(os.environ.get("GITHUB_REPOSITORY") == TEMPLATE_REPOSITORY,
                     "applies only to the template repository (see docs/TESTING.md)")
class TemplateContentTests(unittest.TestCase):
    """Fail if the shipped files drift from what bootstrap.py knows how to replace."""

    def test_readme_contains_what_bootstrap_replaces(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertTrue(readme.startswith(b.TEMPLATE_TITLE + "\n"))
        self.assertIn(b.TEMPLATE_PURPOSE, readme)

    def test_license_is_recognized_as_the_template_license(self):
        self.assertTrue(b.is_template_license((ROOT / "LICENSE").read_text(encoding="utf-8")))

    def test_every_template_test_file_is_registered_in_the_harness(self):
        self.assertEqual({p.name for p in (ROOT / "tests").glob("test_*.py")}, set(HARNESS_TEST_FILES))


if __name__ == "__main__":
    unittest.main()
