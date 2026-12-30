import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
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
TEMPLATE_TITLE = b.TEMPLATE_TITLES["pt-BR"]
TEMPLATE_README = (f"{TEMPLATE_TITLE}\n\n{b.TEMPLATE_LANGUAGE_LINK}"
                   f"<!-- template-only -->\nSobre o template\n<!-- /template-only -->\n\n"
                   f"## Propósito do projeto\n\n{b.TEMPLATE_PURPOSES['pt-BR']}\n")
TEMPLATE_LICENSE = b.license_text("MIT", b.TEMPLATE_LICENSE_HOLDER, b.TEMPLATE_LICENSE_YEAR)


class BootstrapTests(unittest.TestCase):
    """These tests also ship to derived projects, so they must not assume that the
    repository's own README.md or LICENSE is still the template's."""

    def new_project(self, tmpdir):
        project = Path(tmpdir) / "new-project"
        shutil.copytree(ROOT, project, ignore=shutil.ignore_patterns(
            ".git", "__pycache__", "*.pyc", "node_modules", ".venv"))
        # The project's own code can have gaps of its own, which are not what these tests check.
        for dirname in (*harness.SOURCE_DIRS, *harness.TEST_DIRS):
            shutil.rmtree(project / dirname, ignore_errors=True)
        for path in (p for group in harness.implementation_files(project) for p in group):
            path.unlink()
        # Start from template content even when this runs in a bootstrapped project.
        # TemplateContentTests keeps these fixtures honest against the real files.
        if TEMPLATE_TITLE not in (project / "README.md").read_text(encoding="utf-8"):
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

    def answer(self, project, env, *answers):
        """Run the script as a person does, answering its questions."""
        return subprocess.run(
            [sys.executable, str(project / "scripts" / "bootstrap.py")], cwd=project,
            env={**env, "PYTHONIOENCODING": "utf-8"}, input="".join(f"{a}\n" for a in answers),
            capture_output=True, text=True, encoding="utf-8")

    def harness_report(self, project, env):
        return subprocess.run([sys.executable, str(project / "scripts" / "harness.py")],
                              cwd=project, env=env, capture_output=True, text=True).stdout

    def bootstrap(self, project, env, spdx, lang="en"):
        return subprocess.run(
            [sys.executable, str(project / "scripts" / "bootstrap.py"),
             "--name", "sample-service", "--description", "Temporary bootstrap test.",
             "--author", "Test Maintainer", "--spdx", spdx, "--lang", lang],
            cwd=project, env=env, capture_output=True, text=True,
        )

    @unittest.skipIf(os.environ.get(NESTED_RUN), "already running inside a bootstrapped copy")
    def test_new_project_passes_harness_and_template_suite(self):
        for lang in b.language.LANGUAGES:
            with self.subTest(lang=lang), tempfile.TemporaryDirectory() as tmpdir:
                project, env = self.new_project(tmpdir)
                result = self.bootstrap(project, env, "MIT", lang)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

                license_text = (project / "LICENSE").read_text(encoding="utf-8")
                state = json.loads((project / "policy" / "project-state.json").read_text(encoding="utf-8"))
                readme = (project / "README.md").read_text(encoding="utf-8")
                self.assertTrue(license_text.startswith("MIT License\n"))
                self.assertIn("Test Maintainer\n", license_text)
                self.assertNotIn(b.TEMPLATE_LICENSE_HOLDER, license_text)
                self.assertEqual(state["language"], lang)
                self.assertFalse((project / "template-i18n").exists())
                self.assertNotIn("template-i18n", readme)
                self.assertEqual(state["notes"], "sample-service: Temporary bootstrap test.")
                self.assertTrue(readme.startswith("# sample-service\n"))
                self.assertNotIn("template-only", readme)
                self.assertNotIn(TEMPLATE_REPOSITORY, readme)

                # The project's own code and tests, in any language, must not affect the template suite.
                (project / "src").mkdir(exist_ok=True)
                (project / "src" / "main.rs").write_text("fn main() {}\n", encoding="utf-8")
                (project / "tests").mkdir(exist_ok=True)
                (project / "tests" / "test_app.py").write_text("import a_missing_dependency\n", encoding="utf-8")
                suite = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "scripts/tests"],
                                       cwd=project, env=env, capture_output=True, text=True)
                self.assertEqual(suite.returncode, 0, suite.stdout + suite.stderr)

    def test_new_project_gets_the_link_to_its_own_security_settings(self):
        for remote, expected in (
            ("https://github.com/someone/my.app.git", "https://github.com/someone/my.app/settings/security_analysis"),
            ("git@github.com:someone/app.git", "https://github.com/someone/app/settings/security_analysis"),
            ("https://example.com/someone/app.git", None),
        ):
            with self.subTest(remote=remote), tempfile.TemporaryDirectory() as tmpdir:
                project, env = self.new_project(tmpdir)
                subprocess.run(["git", "remote", "add", "origin", remote], cwd=project, env=env, check=True)
                output = self.bootstrap(project, env, "MIT").stdout
                self.assertIn("git push\n", output)
                if expected:
                    self.assertIn(f"  {expected}\n", output)
                else:
                    self.assertNotIn("security settings", output)

    def test_enter_accepts_the_repository_name_and_keeps_the_missing_purpose_visible(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            subprocess.run(["git", "remote", "add", "origin", "https://github.com/someone/my.app.git"],
                           cwd=project, env=env, check=True)
            notes = json.loads((project / "policy" / "project-state.json").read_text(encoding="utf-8"))["notes"]
            result = self.answer(project, env, "en", "", "")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            readme = (project / "README.md").read_text(encoding="utf-8")
            self.assertTrue(readme.startswith("# my.app\n"))
            self.assertIn("**STATUS: UNDEFINED**", readme)
            self.assertIn("1. Describe the project in README.md", result.stdout)
            state = json.loads((project / "policy" / "project-state.json").read_text(encoding="utf-8"))
            self.assertEqual(state["notes"], notes)

            # The description can be given later, by running the script again.
            result = self.answer(project, env, "", "", "Runs payroll.")
            self.assertIn("[OK] README.md updated.", result.stdout)
            self.assertNotIn("[KEPT] README.md", result.stdout)
            self.assertNotIn("Describe the project", result.stdout)
            self.assertIn("Runs payroll.", (project / "README.md").read_text(encoding="utf-8"))

    def test_missing_git_identity_is_explained_and_a_configured_one_is_not_mentioned(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            for key in ("NAME", "EMAIL"):
                for role in ("AUTHOR", "COMMITTER"):
                    env.pop(f"GIT_{role}_{key}", None)
            env.pop("EMAIL", None)
            subprocess.run(["git", "remote", "add", "origin", "https://github.com/someone/app.git"],
                           cwd=project, env=env, check=True)
            output = self.answer(project, env, "en", "", "Something.").stdout
            self.assertIn("[OK] LICENSE written: MIT, copyright holder: someone\n", output)
            self.assertIn(" someone\n", (project / "LICENSE").read_text(encoding="utf-8"))
            self.assertLess(output.index("git config --global user.email"), output.index("git commit"))

            for key, value in (("user.name", "Someone"), ("user.email", "someone@example.invalid")):
                self.assertIn(f"git config --global {key}", self.answer(project, env, "", "", "").stdout)
                subprocess.run(["git", "config", key, value], cwd=project, env=env, check=True)
            output = self.answer(project, env, "", "", "").stdout
            self.assertNotIn("git config", output)
            self.assertIn("git commit", output)

    def test_without_a_remote_the_folder_name_is_suggested_and_push_is_not(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            result = self.answer(project, env, "en", "", "Something.")
            self.assertTrue((project / "README.md").read_text(encoding="utf-8").startswith("# new-project\n"))
            self.assertIn("git commit", result.stdout)
            self.assertNotIn("git push", result.stdout)

    def test_second_run_does_not_claim_a_change_it_did_not_make(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            self.answer(project, env, "en", "first", "First text.")
            before = (project / "README.md").read_bytes()
            output = self.answer(project, env, "", "second", "Second text.").stdout
            self.assertEqual((project / "README.md").read_bytes(), before)
            self.assertNotIn("[OK] README.md", output)
            self.assertIn("[KEPT] README.md already has its own title", output)
            self.assertIn("[KEPT] README.md already describes the project", output)

    def test_summary_shows_gaps_and_a_failed_check_shows_the_full_report(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            (project / "CONTRIBUTING.md").unlink()
            result = self.bootstrap(project, env, "MIT")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("LOCAL_GAPS=1", result.stdout)
            self.assertRegex(result.stdout, r"(?m)^  GAP +OSPS-GV-03\.01 ")
            self.assertNotRegex(result.stdout, r"(?m)^ *PASS ")

            state = project / "policy" / "project-state.json"
            state.write_text(state.read_text(encoding="utf-8").replace(
                '"enforce_local_gaps": false', '"enforce_local_gaps": true'), encoding="utf-8")
            result = self.bootstrap(project, env, "MIT")
            self.assertEqual(result.returncode, 1)
            self.assertIn("[ACTION REQUIRED] The check failed", result.stdout)
            self.assertRegex(result.stdout, r"(?m)^PASS ")
            self.assertNotIn("Next steps", result.stdout)

    def test_hook_installer_fails_outside_a_git_repository(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            command = [sys.executable, str(project / "scripts" / "install-hooks.py")]
            hook = project / ".git" / "hooks" / "pre-push"
            self.assertEqual(subprocess.run([*command, "--help"], env=env, capture_output=True).returncode, 0)
            self.assertFalse(hook.exists())
            self.assertEqual(subprocess.run(command, env=env, capture_output=True).returncode, 0)
            self.assertTrue(hook.exists())
            (project / ".git").rename(project / "not-git")
            self.assertEqual(subprocess.run(command, env=env, capture_output=True).returncode, 1)

    def test_hook_installer_keeps_an_existing_hook(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            command = [sys.executable, str(project / "scripts" / "install-hooks.py")]
            hooks = project / ".git" / "hooks"
            hooks.mkdir(exist_ok=True)
            for content, backup in ((b"#!/bin/sh\necho one\n", "pre-push.backup"), (b"#!/bin/sh\necho two\n", "pre-push.backup2")):
                (hooks / "pre-push").write_bytes(content)
                # The second run finds its own hook, which needs no backup.
                for _run in range(2):
                    self.assertEqual(subprocess.run(command, env=env, capture_output=True).returncode, 0)
                self.assertEqual((hooks / backup).read_bytes(), content)
                self.assertIn(b"harness.py --strict", (hooks / "pre-push").read_bytes())
            self.assertEqual(len(list(hooks.glob("pre-push.backup*"))), 2)

    def test_hook_installer_does_not_claim_success_when_git_uses_another_folder(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            shared = Path(tmpdir) / "shared"
            shared.mkdir()
            subprocess.run(["git", "config", "core.hooksPath", str(shared)], cwd=project, env=env, check=True)
            result = subprocess.run([sys.executable, str(project / "scripts" / "install-hooks.py")], env=env, capture_output=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn(b"core.hooksPath", result.stdout)
            self.assertEqual(list(shared.iterdir()), [])
            self.assertFalse((project / ".git" / "hooks" / "pre-push").exists())

    def test_hook_installer_works_in_a_worktree(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)

            def git(*args):
                subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid", *args],
                               cwd=project, env=env, check=True, capture_output=True)

            git("add", "-A")
            git("commit", "-qm", "init")
            worktree = Path(tmpdir) / "worktree"
            git("worktree", "add", "-q", str(worktree))
            result = subprocess.run([sys.executable, str(worktree / "scripts" / "install-hooks.py")], env=env, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue((project / ".git" / "hooks" / "pre-push").is_file())

    def test_apache_license_is_written_in_full(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            result = self.bootstrap(project, env, "apache-2.0")
            license_text = (project / "LICENSE").read_text(encoding="utf-8")
            self.assertIn("END OF TERMS AND CONDITIONS", license_text)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertRegex(self.harness_report(project, env), r"(?m)^PASS +OSPS-LE-02\.01 ")

    def test_other_license_stays_pending_without_a_gap_before_release(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            result = self.bootstrap(project, env, "MPL-2.0")
            license_text = (project / "LICENSE").read_text(encoding="utf-8")
            self.assertIn("SPDX-License-Identifier: MPL-2.0", license_text)
            self.assertIn("Test Maintainer", license_text)
            self.assertNotIn("MIT License", license_text)
            self.assertNotIn("[ACTION REQUIRED]", result.stdout)
            self.assertIn("LOCAL_GAPS=0", result.stdout)
            self.assertRegex(self.harness_report(project, env), r"(?m)^NOT_APPLICABLE +OSPS-LE-03\.01 ")

    def test_existing_project_license_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            (project / "LICENSE").write_text("Our own license\n", encoding="utf-8")
            result = self.bootstrap(project, env, "MIT")
            self.assertEqual((project / "LICENSE").read_text(encoding="utf-8"), "Our own license\n")
            self.assertIn("[KEPT] LICENSE", result.stdout)

    def test_git_author_with_accents_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            subprocess.run(["git", "config", "user.name", "João Conceição"], cwd=project, env=env, check=True)
            result = subprocess.run(
                [sys.executable, str(project / "scripts" / "bootstrap.py"),
                 "--name", "serviço", "--description", "Descrição 日本"],
                cwd=project, env=env, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("João Conceição\n", (project / "LICENSE").read_text(encoding="utf-8"))
            self.assertTrue((project / "README.md").read_text(encoding="utf-8").startswith("# serviço\n"))

    def test_author_outside_the_console_code_page_does_not_abort_bootstrap(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            result = subprocess.run(
                [sys.executable, str(project / "scripts" / "bootstrap.py"),
                 "--name", "sample", "--description", "Sample.", "--author", "山田"],
                cwd=project, env=env, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("山田\n", (project / "LICENSE").read_text(encoding="utf-8"))

    def test_generated_files_use_lf_on_every_platform(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            self.bootstrap(project, env, "MIT")
            for rel in ("LICENSE", "README.md", "policy/project-state.json"):
                self.assertNotIn(b"\r\n", (project / rel).read_bytes(), rel)

    def test_state_file_with_bom_is_accepted(self):
        # Windows PowerShell 5.1 writes a BOM with Set-Content -Encoding utf8.
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            state = project / "policy" / "project-state.json"
            state.write_bytes(b"\xef\xbb\xbf" + state.read_bytes())
            result = self.bootstrap(project, env, "MIT")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_pre_push_hook_allows_good_state_and_blocks_bad_state(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project, env = self.new_project(tmpdir)
            remote = Path(tmpdir) / "remote.git"

            def git(*args):
                return subprocess.run(
                    ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args],
                    cwd=project, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")

            subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True, env=env)
            subprocess.run([sys.executable, str(project / "scripts" / "install-hooks.py")],
                           cwd=project, env=env, check=True, capture_output=True)
            git("add", "-A")
            self.assertEqual(git("commit", "-qm", "init").returncode, 0)
            pushed = git("push", str(remote), "HEAD:refs/heads/main")
            self.assertEqual(pushed.returncode, 0, pushed.stdout + pushed.stderr)
            self.assertIn("LOCAL_GAPS=0", pushed.stdout + pushed.stderr)

            (project / "CONTRIBUTING.md").rename(project / "moved.txt")
            blocked = git("push", str(remote), "HEAD:refs/heads/gap")
            self.assertNotEqual(blocked.returncode, 0)
            self.assertIn("LOCAL_GAPS=1", blocked.stdout + blocked.stderr)
            (project / "moved.txt").rename(project / "CONTRIBUTING.md")

            (project / "policy" / "project-state.json").write_text("{}", encoding="utf-8")
            blocked = git("push", str(remote), "HEAD:refs/heads/other")
            self.assertNotEqual(blocked.returncode, 0)
            self.assertIn(b._("Harness verification failed! Resolve gaps before pushing."), blocked.stdout + blocked.stderr)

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
        self.assertTrue(readme.startswith(TEMPLATE_TITLE + "\n"))
        self.assertIn(b.TEMPLATE_PURPOSES["pt-BR"], readme)
        self.assertIn(b.TEMPLATE_LANGUAGE_LINK, readme)
        english = (ROOT / "template-i18n" / "en" / "README.md").read_text(encoding="utf-8")
        self.assertTrue(english.startswith(b.TEMPLATE_TITLES["en"] + "\n"))
        self.assertIn(b.TEMPLATE_PURPOSES["en"], english)
        for text in (readme, english):
            self.assertRegex(text, b.TEMPLATE_ONLY)

    def test_script_reference_documents_every_option(self):
        for rel in ("docs/SCRIPTS.md", "template-i18n/en/docs/SCRIPTS.md"):
            sections = dict(part.split("\n", 1) for part in (ROOT / rel).read_text(encoding="utf-8").split("\n## ")[1:])
            scripts = {p.name for p in (ROOT / "scripts").glob("*.py")}
            self.assertEqual(set(sections), scripts, rel)
            for name in sorted(scripts):
                with self.subTest(document=rel, script=name):
                    shown = subprocess.run([sys.executable, str(ROOT / "scripts" / name), "--help"], check=True,
                                           capture_output=True, text=True, encoding="utf-8",
                                           env={**os.environ, "PYTHONIOENCODING": "utf-8"}).stdout
                    options = set(re.findall(r"^  (?:-\w, )?(--[\w-]+)", shown, re.M)) - {"--help"}
                    documented = set(re.findall(r"^- `(--[\w-]+)`", sections[name], re.M))
                    self.assertEqual(documented, options)

    def test_license_is_recognized_as_the_template_license(self):
        self.assertTrue(b.is_template_license((ROOT / "LICENSE").read_text(encoding="utf-8")))

    def test_every_template_test_file_is_registered_in_the_harness(self):
        self.assertEqual({p.name for p in (ROOT / "scripts" / "tests").glob("test_*.py")}, set(HARNESS_TEST_FILES))


if __name__ == "__main__":
    unittest.main()
