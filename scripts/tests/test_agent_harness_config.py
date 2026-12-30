import json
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

    def test_branch_rules_require_the_verify_check(self):
        rules = json.loads((ROOT / ".github" / "rulesets" / "protect-default-branch.json").read_text(encoding="utf-8"))
        self.assertEqual((rules["target"], rules["enforcement"]), ("branch", "active"))
        self.assertEqual(rules["conditions"]["ref_name"]["include"], ["~DEFAULT_BRANCH"])
        found = {rule["type"]: rule.get("parameters", {}) for rule in rules["rules"]}
        self.assertEqual(set(found), {"deletion", "non_fast_forward", "pull_request", "required_status_checks"})
        checks = [c["context"] for c in found["required_status_checks"]["required_status_checks"]]
        self.assertEqual(checks, ["verify"])
        # GitHub never reports a check whose job does not exist, which would block every merge.
        self.assertIn("\n  verify:\n", (ROOT / ".github" / "workflows" / "verify.yml").read_text(encoding="utf-8"))

    def test_claude_code_does_not_read_secret_files(self):
        settings = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        deny = settings["permissions"]["deny"]
        # An exception only applies to the rules listed before it.
        self.assertLess(deny.index("Read(.env.*)"), deny.index("Read(!.env.example)"))
