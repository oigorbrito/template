import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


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
        for rel in (".geminiignore", ".cursorignore"):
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

    def test_claude_code_finds_every_skill(self):
        """Claude Code reads .claude/skills; each file there points to the shared skill."""
        def header(path):
            return path.read_text(encoding="utf-8").replace("\r\n", "\n").split("---\n", 2)[1]

        for skill in sorted((ROOT / ".agents" / "skills").glob("*/SKILL.md")):
            rel = skill.relative_to(ROOT).as_posix()
            bridge = ROOT / ".claude" / "skills" / skill.parent.name / "SKILL.md"
            with self.subTest(skill=rel):
                self.assertTrue(bridge.is_file(), f"create {bridge.relative_to(ROOT).as_posix()} pointing to {rel}")
                self.assertEqual(header(bridge), header(skill), "copy the name and description from the shared skill")
                self.assertIn(rel, bridge.read_text(encoding="utf-8"))

    def test_claude_code_does_not_read_secret_files(self):
        settings = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        deny = settings["permissions"]["deny"]
        # An exception only applies to the rules listed before it.
        self.assertLess(deny.index("Read(.env.*)"), deny.index("Read(!.env.example)"))
