import ast
import importlib.util
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
import language  # noqa: E402

spec = importlib.util.spec_from_file_location("language_harness", SCRIPTS / "harness.py")
harness = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = harness
spec.loader.exec_module(harness)

TEMPLATE_REPOSITORY = "oigorbrito/template"


def messages(path):
    """Argument of every _("...") call in a script."""
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "_":
            yield node.lineno, node.args[0]


class MessageTests(unittest.TestCase):
    def tearDown(self):
        language.use(None)

    def test_catalog_matches_the_messages_in_the_code(self):
        used = set()
        for path in sorted(SCRIPTS.glob("*.py")):
            for line, argument in messages(path):
                where = f"{path.name}:{line}"
                self.assertIsInstance(argument, ast.Constant, f"{where}: use a literal and .format()")
                used.add(argument.value)
        self.assertGreater(len(used), 50)
        self.assertEqual(used, set(language.catalog()))

    def test_translations_keep_placeholders_and_line_breaks(self):
        for english, portuguese in language.catalog().items():
            with self.subTest(message=english):
                self.assertTrue(portuguese.strip())
                self.assertEqual(portuguese.count("{}"), english.count("{}"))
                for edge in (r"^\s*", r"\s*$"):
                    self.assertEqual(re.search(edge, portuguese).group(), re.search(edge, english).group())

    def test_every_finding_is_translated(self):
        state = json.loads((ROOT / "policy" / "project-state.json").read_text(encoding="utf-8"))
        state.update(maintainers_count=2, consistent_users="large")
        with tempfile.TemporaryDirectory() as empty:
            for root in (ROOT, Path(empty)):
                for level in (1, 2, 3):
                    for released in (False, True):
                        state["osps_target_level"] = level
                        state["release"] = {**state["release"], "made": released}
                        reports = {}
                        for lang in language.LANGUAGES:
                            language.use(lang)
                            reports[lang] = harness.findings(state, root)
                        for pt, en in zip(reports["pt-BR"], reports["en"], strict=True):
                            self.assertEqual((pt.status, pt.control), (en.status, en.control))
                            self.assertNotEqual(pt.message, en.message, en.control)

    def test_language_comes_from_the_state_file_and_defaults_to_portuguese(self):
        original = language.ROOT
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                language.ROOT = Path(tmpdir)
                self.assertEqual(language.current(), "pt-BR")
                state = Path(tmpdir) / "policy" / "project-state.json"
                state.parent.mkdir()
                for text, expected in (('{"language": "en"}', "en"), ('{"language": "pt-BR"}', "pt-BR"),
                                       ("{}", "pt-BR"), ('{"language": ["en"]}', "pt-BR"), ("[]", "pt-BR"),
                                       ("not json", "pt-BR")):
                    with self.subTest(text=text):
                        state.write_text(text, encoding="utf-8")
                        self.assertEqual(language.current(), expected)
        finally:
            language.ROOT = original

    def test_harness_rejects_an_unknown_language(self):
        state = json.loads((ROOT / "policy" / "project-state.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "state.json"
            for value in ("fr", None, ["en"]):
                with self.subTest(value=value):
                    path.write_text(json.dumps({**state, "language": value}), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        harness.load_state(path)
            del state["language"]
            path.write_text(json.dumps(state), encoding="utf-8")
            harness.load_state(path)


class ReviewTests(unittest.TestCase):
    """Uses a small invented project, so it also runs in projects, which have no translations."""

    def project(self, tmpdir):
        root = Path(tmpdir)
        english = root / language.FOLDER / "en"
        for rel in ("README.md", "docs/GUIDE.md"):
            for base, text in ((root, "Olá\n"), (english, "Hello\n")):
                (base / rel).parent.mkdir(parents=True, exist_ok=True)
                (base / rel).write_bytes(text.encode("utf-8"))
        data = {rel: language.versions(rel, root) for rel in language.translated_documents(root)}
        (root / language.FOLDER / "manifest.json").write_text(json.dumps(data), encoding="utf-8")
        (root / language.FOLDER / "README.md").write_text("About", encoding="utf-8")
        return root

    def test_windows_line_endings_are_not_a_change(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = self.project(tmpdir)
            (root / "README.md").write_bytes("Olá\r\n".encode("utf-8"))
            self.assertEqual(language.outdated(root), [])

    def test_a_change_in_either_language_is_detected(self):
        for changed in ("README.md", "template-i18n/en/README.md"):
            with self.subTest(changed=changed), tempfile.TemporaryDirectory() as tmpdir:
                root = self.project(tmpdir)
                self.assertEqual(language.outdated(root), [])
                (root / changed).write_text("New\n", encoding="utf-8")
                self.assertEqual(language.outdated(root), ["README.md"])


@unittest.skipUnless(os.environ.get("GITHUB_REPOSITORY") == TEMPLATE_REPOSITORY,
                     "applies only to the template repository (see docs/TESTING.md)")
class TemplateTranslationTests(unittest.TestCase):
    def pairs(self):
        for rel in language.translated_documents():
            yield rel, *((base / rel).read_text(encoding="utf-8")
                         for base in (ROOT, ROOT / language.FOLDER / "en"))

    def test_no_document_changed_without_review_of_its_translation(self):
        self.assertEqual(language.outdated(), [], "update both languages, then run: python scripts/language.py --record")

    def test_every_document_has_a_translation(self):
        documents = {p.relative_to(ROOT).as_posix() for p in [*ROOT.glob("*.md"), *(ROOT / "docs").rglob("*.md"),
                     *(ROOT / ".github").rglob("*.md")]}
        # One-line pointers to AGENTS.md, read only by tools.
        documents -= {"CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md"}
        self.assertEqual(documents - set(language.translated_documents()), set())

    def test_both_languages_have_the_same_structure(self):
        def structure(text):
            fences = re.findall(r"^```(?:bash|powershell)\n(.*?)^```", text, re.S | re.M)
            prose = re.sub(r"^```.*?^```", "", text, flags=re.S | re.M)
            return {
                "headings": [len(x) for x in re.findall(r"^(#+) ", prose, re.M)],
                "commands": fences,
                "addresses": re.findall(r"https?://[^\s)>]+", text),
                "list items": len(re.findall(r"^\s*(?:-|\d+\.) ", prose, re.M)),
                "form fields": re.findall(r"^\s*(?:id|type|required|render|labels): .*$", text, re.M),
                "status": re.findall(r"STATUS: [A-Z_]+", text),
            }
        for rel, portuguese, english in self.pairs():
            with self.subTest(document=rel):
                self.assertEqual(structure(portuguese), structure(english))


if __name__ == "__main__":
    unittest.main()
