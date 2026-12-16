import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class AgentHarnessConfigTests(unittest.TestCase):
    def test_provider_bridges_reference_agents_md(self):
        self.assertTrue((ROOT / "AGENTS.md").is_file())
        for rel in ("GEMINI.md", "CLAUDE.md", ".github/copilot-instructions.md"):
            path = ROOT / rel
            self.assertTrue(path.is_file(), f"Missing bridge file: {rel}")
            content = path.read_text(encoding="utf-8")
            self.assertIn("AGENTS.md", content, f"{rel} must reference AGENTS.md")

    def test_context_ignore_files_block_heavy_artifacts(self):
        required_patterns = ("node_modules/", "package-lock.json", "uv.lock", "__pycache__/")
        for rel in (".geminiignore", ".claudeignore", ".cursorignore"):
            path = ROOT / rel
            self.assertTrue(path.is_file(), f"Missing ignore file: {rel}")
            content = path.read_text(encoding="utf-8")
            for pattern in required_patterns:
                self.assertIn(pattern, content, f"{rel} missing pattern: {pattern}")

    def test_skills_have_valid_minimal_frontmatter(self):
        skill_files = sorted((ROOT / ".agents" / "skills").glob("*/SKILL.md"))
        self.assertGreaterEqual(len(skill_files), 4)
        for skill_path in skill_files:
            content = skill_path.read_text(encoding="utf-8")
            match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", content, re.S)
            self.assertIsNotNone(match, f"Missing YAML frontmatter in {skill_path}")
            lines = [line.strip() for line in match.group(1).splitlines() if line.strip()]
            kv = dict(line.split(":", 1) for line in lines)
            self.assertEqual(list(kv.keys()), ["name", "description"], f"Unexpected keys in {skill_path}")
            self.assertEqual(kv["name"].strip(), skill_path.parent.name)
            self.assertTrue(kv["description"].strip())
