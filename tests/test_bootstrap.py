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


class BootstrapTests(unittest.TestCase):
    def test_bootstrap_runs_in_clean_copy(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project = Path(tmpdir) / "new-project"
            shutil.copytree(ROOT, project, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
            env = os.environ.copy()
            env["GIT_CONFIG_NOSYSTEM"] = "1"
            env["GIT_CONFIG_GLOBAL"] = os.devnull
            subprocess.run(["git", "init", "-q", str(project)], check=True, env=env)
            subprocess.run(
                [sys.executable, str(project / "scripts" / "bootstrap.py"),
                 "--name", "sample-service", "--description", "Temporary bootstrap test.",
                 "--author", "Test Maintainer", "--spdx", "MIT"],
                check=True, cwd=project, env=env, capture_output=True, text=True,
            )
            license_text = (project / "LICENSE").read_text(encoding="utf-8")
            state = json.loads((project / "policy" / "project-state.json").read_text(encoding="utf-8"))
            readme = (project / "README.md").read_text(encoding="utf-8")
            self.assertIn("SPDX-License-Identifier: MIT", license_text)
            self.assertEqual(state["notes"], "sample-service: Temporary bootstrap test.")
            self.assertTrue(readme.startswith("# sample-service\\n"))

    def test_create_license_stub_contains_spdx_and_author(self):
        stub = b.create_license_stub("MIT", "Example Maintainer", 2026)
        self.assertIn("SPDX-License-Identifier: MIT", stub)
        self.assertIn("Copyright (c) 2026 Example Maintainer", stub)

    def test_update_readme_replaces_template_placeholders(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_readme = Path(tmpdir) / "README.md"
            tmp_readme.write_text((ROOT / "README.md").read_text(encoding="utf-8"), encoding="utf-8")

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


if __name__ == "__main__":
    unittest.main()
