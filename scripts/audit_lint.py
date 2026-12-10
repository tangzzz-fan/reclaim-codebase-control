#!/usr/bin/env python3
"""Structural linter for reclaim-codebase-control audit documents.

Checks (no third-party dependencies, Python 3.8+):
  1. required audit files exist
  2. every [事实] line carries at least one Evidence Reference
  3. no circular evidence (ER pointing into docs/audit/)
  4. PW/PH/EC card IDs are unique
  5. module/flow cards keep their required sections
  6. relative Markdown links inside the audit dir resolve

The linter checks document structure, NOT whether ERs point to real files in
the audited repository - that requires human verification by design.

Usage:
  python3 scripts/audit_lint.py /path/to/repo/docs/audit
  python3 scripts/audit_lint.py /path/to/repo/docs/audit --json
  python3 scripts/audit_lint.py /path/to/repo/docs/audit --strict  # warnings fail too
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import List, Dict, Any

REQUIRED_FILES = [
    "README.md",
    "overview.md",
    "pitfalls-workarounds.md",
    "practices-highlights.md",
    "risks.md",
    "onboarding.md",
    "modules/README.md",
    "flows/README.md",
]

ER_RE = re.compile(r"\[ER:[A-Za-z]+\\?\|([^\]]+)\]")
FACT_RE = re.compile(r"【事实】")
CARD_DEF_RE = re.compile(r"^##\s+(PW|PH|EC|F)-\d{3}\b", re.MULTILINE)
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")

MODULE_SECTIONS = ["## 1. 模块职责", "## 12. 掌控度自评", "## 13. 反证记录"]
FLOW_SECTIONS = ["## 1. 文本时序图", "## 8. Mutation 预测"]


def is_meta_line(line: str) -> bool:
    """Lines that describe the labeling rules rather than make a claim."""
    stripped = line.strip()
    if stripped.startswith(">"):
        return True
    if "【事实】/【推断】/【未知】" in stripped:
        return True
    if "区分【事实】" in stripped or "每条【事实】附 ER" in stripped:
        return True
    if stripped.startswith("| 主张") or stripped.startswith("|---"):
        return True
    return False


def check_required_files(root: Path) -> List[Dict[str, Any]]:
    issues = []
    for rel in REQUIRED_FILES:
        if not (root / rel).is_file():
            issues.append({
                "level": "error",
                "rule": "required-file",
                "file": rel,
                "line": 0,
                "message": f"missing required file: {rel}",
            })
    return issues


def check_markdown_files(root: Path) -> List[Dict[str, Any]]:
    issues: List[Dict[str, Any]] = []
    card_defs: Counter = Counter()

    for path in sorted(root.rglob("*.md")):
        if path.name == "_TEMPLATE.md":
            continue
        rel = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            issues.append({
                "level": "error", "rule": "encoding", "file": rel, "line": 0,
                "message": "file is not valid UTF-8",
            })
            continue

        for number, line in enumerate(text.splitlines(), start=1):
            if FACT_RE.search(line) and not ER_RE.search(line) and not is_meta_line(line):
                issues.append({
                    "level": "error", "rule": "fact-without-er",
                    "file": rel, "line": number,
                    "message": "【事实】 claim without Evidence Reference",
                })

            for er in ER_RE.finditer(line):
                locator = er.group(1).strip()
                if not locator:
                    issues.append({
                        "level": "error", "rule": "empty-er",
                        "file": rel, "line": number,
                        "message": "empty Evidence Reference locator",
                    })
                if locator.startswith("docs/audit/") or locator.startswith("./docs/audit/"):
                    issues.append({
                        "level": "error", "rule": "circular-evidence",
                        "file": rel, "line": number,
                        "message": "ER points into audit docs (circular evidence)",
                    })

        for match in CARD_DEF_RE.finditer(text):
            card_id = match.group(0).split()[-1]
            card_defs[card_id] += 1

        for match in LINK_RE.finditer(text):
            target = match.group(1).split("#", 1)[0]
            if not target or target.startswith(("http://", "https://", "mailto:")):
                continue
            resolved = (path.parent / target).resolve()
            if not resolved.exists():
                issues.append({
                    "level": "warning", "rule": "broken-link",
                    "file": rel, "line": text[: match.start()].count("\n") + 1,
                    "message": f"relative link does not resolve: {target}",
                })

    for card_id, count in card_defs.items():
        if count > 1:
            issues.append({
                "level": "error", "rule": "duplicate-card-id",
                "file": "", "line": 0,
                "message": f"{card_id} is defined {count} times",
            })

    return issues


def check_card_sections(root: Path) -> List[Dict[str, Any]]:
    issues = []
    for folder, sections, label in (
        ("modules", MODULE_SECTIONS, "module card"),
        ("flows", FLOW_SECTIONS, "flow card"),
    ):
        directory = root / folder
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.md")):
            if path.name in ("README.md", "_TEMPLATE.md"):
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            for section in sections:
                if section not in text:
                    issues.append({
                        "level": "warning", "rule": "missing-section",
                        "file": path.relative_to(root).as_posix(), "line": 0,
                        "message": f"{label} missing required section: {section}",
                    })
    return issues


def run(audit_dir: Path, strict: bool = False) -> List[Dict[str, Any]]:
    if not audit_dir.is_dir():
        return [{
            "level": "error", "rule": "no-directory", "file": str(audit_dir),
            "line": 0, "message": "audit directory does not exist",
        }]
    issues = check_required_files(audit_dir)
    issues += check_markdown_files(audit_dir)
    issues += check_card_sections(audit_dir)
    if strict:
        for issue in issues:
            if issue["level"] == "warning":
                issue["level"] = "error"
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audit_dir", nargs="?", default="docs/audit")
    parser.add_argument("--json", action="store_true", help="emit JSON report")
    parser.add_argument("--strict", action="store_true", help="treat warnings as errors")
    args = parser.parse_args()

    issues = run(Path(args.audit_dir), strict=args.strict)
    errors = sum(1 for i in issues if i["level"] == "error")
    warnings = sum(1 for i in issues if i["level"] == "warning")

    if args.json:
        print(json.dumps({
            "audit_dir": args.audit_dir,
            "errors": errors,
            "warnings": warnings,
            "issues": issues,
        }, ensure_ascii=False, indent=2))
    else:
        for issue in issues:
            location = f"{issue['file']}:{issue['line']}" if issue["file"] else "-"
            print(f"[{issue['level'].upper():7}] {location} {issue['rule']}: {issue['message']}")
        print(f"\n{errors} error(s), {warnings} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
