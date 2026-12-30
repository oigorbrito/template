"""Creates and updates projects with Copier. Applies only to the template; projects do not receive this file."""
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
sys.path.insert(0, str(ROOT / "scripts"))
import harness  # noqa: E402
import language  # noqa: E402

IN_TEMPLATE_CI = os.environ.get("GITHUB_REPOSITORY") == "oigorbrito/template"
ANSWERS = {"nome": "Loja", "descricao": "Descrição com ação e \"aspas\"", "repositorio": "fulano/loja", "titular": "João Conceição"}


def run(*args, cwd, check=True):
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
    env.pop("GITHUB_REPOSITORY", None)  # The new project is not the template repository.
    done = subprocess.run(args, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          encoding="utf-8", errors="replace")
    if check and done.returncode:
        raise AssertionError(f"{args} exited with {done.returncode}\n{done.stdout}")
    return done


def commit(folder):
    run("git", "add", "-A", cwd=folder)
    run("git", "-c", "user.name=T", "-c", "user.email=t@example.invalid", "commit", "-qm", "x", cwd=folder)


def edit(path, old, new):
    text = path.read_text(encoding="utf-8")
    if old not in text:
        raise AssertionError(f"{old!r} not found in {path}")
    path.write_bytes(text.replace(old, new, 1).encode("utf-8"))


# In CI a missing Copier must fail the tests instead of skipping them.
@unittest.skipUnless(IN_TEMPLATE_CI or importlib.util.find_spec("copier"), "requires Copier (see docs/TESTING.md)")
class CopierTests(unittest.TestCase):
    def setUp(self):
        # Git marks its objects read-only, which stops the cleanup on some Windows versions.
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name).resolve()
        self.template = self.folder / "template"
        shutil.copytree(ROOT, self.template, ignore=shutil.ignore_patterns(".git", "__pycache__", "node_modules", ".venv"))
        run("git", "init", "-q", cwd=self.template)
        commit(self.template)

    def create(self, name="Loja", **answers):
        project = self.folder / name
        data = [x for key, value in {**ANSWERS, **answers}.items() for x in ("-d", f"{key}={value}")]
        done = run(sys.executable, "-m", "copier", "copy", "--defaults", *data, str(self.template), str(project), cwd=self.folder)
        run("git", "init", "-q", cwd=project)
        return project, done.stdout

    def report(self, project):
        return run(sys.executable, "scripts/harness.py", cwd=project).stdout

    def test_new_project_in_each_language(self):
        for lang in language.LANGUAGES:
            with self.subTest(lang=lang):
                project, output = self.create(lang, idioma=lang)
                for rel in language.translated_documents(self.template):
                    if rel != "README.md":
                        source = self.template / rel if lang == "pt-BR" else self.template / language.FOLDER / "en" / rel
                        self.assertEqual((project / rel).read_text(encoding="utf-8"), source.read_text(encoding="utf-8"), rel)
                readme = (project / "README.md").read_text(encoding="utf-8")
                self.assertTrue(readme.startswith("# Loja\n"))
                self.assertIn(f"\n{ANSWERS['descricao']}\n", readme)
                self.assertNotIn("STATUS: UNDEFINED", readme)
                self.assertIn("STATUS: NOT_RELEASED", readme)
                state = json.loads((project / "policy" / "project-state.json").read_text(encoding="utf-8"))
                original = json.loads((ROOT / "policy" / "project-state.json").read_text(encoding="utf-8"))
                self.assertEqual(state, {**original, "language": lang, "notes": f"Loja: {ANSWERS['descricao']}"})
                license_text = (project / "LICENSE").read_text(encoding="utf-8")
                self.assertRegex(license_text, r"^MIT License\n\nCopyright \(c\) 20\d\d João Conceição\n")
                self.assertIn("https://github.com/fulano/loja/settings/rules\n", output)
                self.assertIn("python -m copier update", output)

                names = {p.relative_to(project).as_posix() for p in project.rglob("*") if ".git/" not in p.as_posix()}
                self.assertEqual({n for n in names if n.endswith(".jinja") or "{" in n}, set())
                self.assertFalse(names & {"copier.yml", "template-i18n", "scripts/licenses", "scripts/tests/test_copier.py"})
                self.assertIn(".copier-answers.yml", names)
                self.assertFalse([n for n in names if (project / n).is_file() and b"\r\n" in (project / n).read_bytes()
                                  and b"\r\n" not in (self.template / n).read_bytes()])

                self.assertIn("LOCAL_GAPS=0", self.report(project))
                # The project's own code and tests, in any language, must not affect the template suite.
                (project / "src" / "main.rs").write_text("fn main() {}\n", encoding="utf-8")
                (project / "tests" / "test_app.py").write_text("import a_missing_dependency\n", encoding="utf-8")
                run(sys.executable, "-m", "unittest", "discover", "-s", "scripts/tests", cwd=project)

    def test_enter_on_every_question(self):
        project, output = self.create("minha-loja", nome="minha-loja", descricao="", repositorio="", titular="minha-loja")
        bare = self.folder / "so-enter"
        run(sys.executable, "-m", "copier", "copy", "--defaults", str(self.template), str(bare), cwd=self.folder)
        self.assertTrue((bare / "README.md").read_text(encoding="utf-8").startswith("# so-enter\n"))
        self.assertIn("STATUS: UNDEFINED", (bare / "README.md").read_text(encoding="utf-8"))
        self.assertIn(" so-enter\n", (bare / "LICENSE").read_text(encoding="utf-8"))
        self.assertNotIn("github.com//", output)
        self.assertIn("LOCAL_GAPS=0", self.report(project))

    def test_create_inside_a_cloned_empty_repository(self):
        cloned = self.folder / "clonado"
        run("git", "init", "-q", str(cloned), cwd=self.folder)
        run(sys.executable, "-m", "copier", "copy", "--defaults", str(self.template), ".", cwd=cloned)
        self.assertTrue((cloned / "README.md").read_text(encoding="utf-8").startswith("# clonado\n"))

    def test_other_licenses(self):
        for choice, text, status in (("Apache-2.0", "END OF TERMS AND CONDITIONS", "PASS"),
                                     ("depois", "STATUS: LICENSE_TEXT_PENDING", "NOT_APPLICABLE")):
            with self.subTest(license=choice):
                project, _output = self.create(choice, licenca=choice)
                self.assertIn(text, (project / "LICENSE").read_text(encoding="utf-8"))
                self.assertRegex(self.report(project), rf"(?m)^{status} +OSPS-LE-02\.01 ")
        apache = (self.folder / "Apache-2.0" / "LICENSE").read_text(encoding="utf-8")
        self.assertEqual(apache, (ROOT / "scripts" / "licenses" / "Apache-2.0.txt").read_text(encoding="utf-8"))

    def test_invalid_repository_is_refused(self):
        done = run(sys.executable, "-m", "copier", "copy", "--defaults", "-d", "repositorio=https://github.com/a/b",
                   str(self.template), str(self.folder / "x"), cwd=self.folder, check=False)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("dono/nome", done.stdout)

    def test_update_brings_fixes_and_keeps_project_changes(self):
        project, _output = self.create()
        (project / "src" / "app.py").write_text("x = 1\n", encoding="utf-8")
        edit(project / "LICENSE", "MIT License", "Minha licença")
        edit(project / "policy" / "project-state.json", '"maintainers_count": 1', '"maintainers_count": 2')
        edit(project / "AGENTS.md", "## Idioma\n", "## Regras do projeto\n\n- Uma regra nossa: ação.\n\n## Idioma\n")
        commit(project)
        edit(self.template / "AGENTS.md", "# Instruções para agentes\n", "# Instruções para agentes\n\nCorreção do template: ação.\n")
        edit(self.template / "LICENSE.jinja", "MIT License", "MIT License (changed)")
        commit(self.template)
        run(sys.executable, "-m", "copier", "update", "--defaults", cwd=project)
        changed = run("git", "diff", "--name-only", cwd=project).stdout.split()
        self.assertEqual(sorted(changed), [".copier-answers.yml", "AGENTS.md"])
        agents = (project / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("Correção do template: ação.", agents)
        self.assertIn("- Uma regra nossa: ação.", agents)
        commit(project)

        # Both sides change the same line: nothing is lost, and giving up restores the project.
        edit(project / "AGENTS.md", "# Instruções para agentes", "# Minhas regras")
        commit(project)
        edit(self.template / "AGENTS.md", "# Instruções para agentes", "# Regras novas")
        commit(self.template)
        run(sys.executable, "-m", "copier", "update", "--defaults", cwd=project)
        agents = (project / "AGENTS.md").read_text(encoding="utf-8")
        for expected in ("<<<<<<<", "# Minhas regras", "# Regras novas"):
            self.assertIn(expected, agents)
        run("git", "reset", "-q", "--hard", cwd=project)
        self.assertEqual(run("git", "status", "--porcelain", cwd=project).stdout, "")


@unittest.skipUnless(IN_TEMPLATE_CI, "applies only to the template repository (see docs/TESTING.md)")
class TemplateContentTests(unittest.TestCase):
    def test_every_translated_document_is_chosen_by_language(self):
        for rel in language.translated_documents():
            if rel != "README.md":
                self.assertEqual((ROOT / f"{rel}.jinja").read_text(encoding="utf-8"),
                                 f'{{% include "template-i18n/en/{rel}" if idioma == "en" else "{rel}" -%}}\n')

    def test_project_readme_has_the_same_structure_in_both_languages(self):
        text = (ROOT / "README.md.jinja").read_text(encoding="utf-8")
        english, portuguese = text.split('{% if idioma == "en" -%}\n')[1].split("{% else -%}\n")
        for pattern in (r"^#+ ", r"^\d+\. ", r"^- ", r"^```.*$", r"https?://[^\s)>]+", r"STATUS: [A-Z_]+"):
            self.assertEqual(re.findall(pattern, english, re.M), re.findall(pattern, portuguese, re.M), pattern)

    def test_script_reference_documents_every_option(self):
        for rel in ("docs/SCRIPTS.md", "template-i18n/en/docs/SCRIPTS.md"):
            sections = dict(part.split("\n", 1) for part in (ROOT / rel).read_text(encoding="utf-8").split("\n## ")[1:])
            scripts = {p.name for p in (ROOT / "scripts").glob("*.py")}
            self.assertEqual(set(sections), scripts, rel)
            for name in sorted(scripts):
                with self.subTest(document=rel, script=name):
                    shown = run(sys.executable, str(ROOT / "scripts" / name), "--help", cwd=ROOT).stdout
                    options = set(re.findall(r"^  (?:-\w, )?(--[\w-]+)", shown, re.M)) - {"--help"}
                    self.assertEqual(set(re.findall(r"^- `(--[\w-]+)`", sections[name], re.M)), options)

    def test_every_template_test_file_is_registered_in_the_harness(self):
        self.assertEqual({p.name for p in (ROOT / "scripts" / "tests").glob("test_*.py")}, set(harness.HARNESS_TEST_FILES))


if __name__ == "__main__":
    unittest.main()
