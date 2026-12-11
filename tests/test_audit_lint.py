#!/usr/bin/env python3
"""Zero-dependency unittest suite for scripts/audit_lint.py."""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
LINT_PATH = REPO_ROOT / "scripts" / "audit_lint.py"


def load_linter():
    spec = importlib.util.spec_from_file_location("audit_lint", LINT_PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


audit_lint = load_linter()


class AuditLintTest(unittest.TestCase):
    def test_sample_project_full_audit_passes(self):
        audit_dir = REPO_ROOT / "examples" / "sample-project" / "docs" / "audit"
        issues = audit_lint.run(audit_dir, strict=True)
        self.assertEqual(issues, [], f"unexpected issues: {issues}")

    def test_sample_project_debrief_card_single_file_passes(self):
        card = REPO_ROOT / "examples" / "sample-project" / "docs" / "debrief" / "2026-12-10-coupon-ttl.md"
        issues = audit_lint.run(card, strict=False)
        errors = [i for i in issues if i["level"] == "error"]
        self.assertEqual(errors, [], f"unexpected errors: {errors}")

    def test_valid_snippet_single_file_passes(self):
        snippet = REPO_ROOT / "tests" / "fixtures" / "valid-snippet.md"
        issues = audit_lint.run(snippet, strict=True)
        self.assertEqual(issues, [], f"unexpected issues: {issues}")

    def test_invalid_snippet_catches_all_expected_rules(self):
        snippet = REPO_ROOT / "tests" / "fixtures" / "invalid-snippet.md"
        issues = audit_lint.run(snippet, strict=False)
        rules = {i["rule"] for i in issues if i["level"] == "error"}
        for expected in (
            "fact-without-er",
            "circular-evidence",
            "l3-only-evidence",
            "invalid-er-type",
            "duplicate-card-id",
        ):
            self.assertIn(expected, rules, f"missing expected rule {expected}; got {rules}")

    def test_fenced_code_blocks_do_not_trigger_false_positives(self):
        sample = (
            "# Demo\n\n"
            "- 【事实】真实条目：`[ER:file|src/main.py:L10]`\n\n"
            "```markdown\n"
            "- 【事实】代码块里的示例不应被误报，也不应触发 [假链接](./not-exists.md)\n"
            "## PW-001\n"
            "## PW-001\n"
            "```\n"
        )
        with tempfile.TemporaryDirectory() as td:
            md = Path(td) / "debrief.md"
            md.write_text(sample, encoding="utf-8")
            issues = audit_lint.run(md, strict=True)
            self.assertEqual(issues, [], f"code block triggered false positives: {issues}")


if __name__ == "__main__":
    unittest.main()
