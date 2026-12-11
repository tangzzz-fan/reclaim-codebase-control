#!/usr/bin/env python3
"""Structural linter for reclaim-codebase-control audit documents.

Checks (no third-party dependencies, Python 3.8+):
  1. required audit files exist
  2. every [事实] line carries at least one valid Evidence Reference
  3. ER type is in the whitelist; L3 (human) alone cannot support a 事实
  4. no circular evidence (ER pointing into docs/audit/)
  5. PW/PH/EC/F card IDs are unique (heading definitions AND table first-column rows)
  6. module/flow cards keep their required sections
  7. relative Markdown links inside the audit dir resolve

A grouping-style 事实 header (e.g. "- **【事实】**:" with ER-bearing child
lines) is validated against its child block, not flagged as a bare claim.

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

VALID_ER_TYPES = {"file", "symbol", "config", "test", "log", "cmd", "commit", "human"}
L3_ER_TYPES = {"human"}

ER_RE = re.compile(r"\[ER:([A-Za-z]+)\\?\|([^\]]+)\]")
FACT_RE = re.compile(r"【事实】")
FACT_GROUP_RE = re.compile(r"^\s*[-*]?\s*\*\*【事实】\*\*\s*[:：]\s*$")
CARD_DEF_RE = re.compile(r"^##\s+(PW|PH|EC|F)-\d{3}\b", re.MULTILINE)
TABLE_ID_RE = re.compile(r"^\s*\|\s*((?:PW|PH|EC|F)-\d{3})\s*\|", re.MULTILINE)
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")

MODULE_SECTIONS = ["## 1. 模块职责", "## 12. 掌控度自评", "## 13. 反证记录"]
FLOW_SECTIONS = ["## 1. 文本时序图", "## 8. Mutation 预测"]


def is_meta_line(line: str) -> bool:
    """Lines that describe headings or labeling rules rather than make a claim."""
    stripped = line.strip()
    if stripped.startswith(("#", ">")):
        return True
    if "【事实】/【推断】/【未知】" in stripped:
        return True
    if "区分【事实】" in stripped or "每条【事实】附 ER" in stripped:
        return True
    if stripped.startswith("| 主张") or stripped.startswith("|---"):
        return True
    return False


def child_block_has_er(lines: List[str], index: int) -> bool:
    """For a grouping-style 事实 header, check ERs in its indented child block."""
    parent = lines[index]
    parent_indent = len(parent) - len(parent.lstrip())
    for following in lines[index + 1:]:
        if not following.strip():
            continue
        indent = len(following) - len(following.lstrip())
        if indent <= parent_indent:
            break
        if re.match(r"^#{1,6}\s", following.strip()):
            break
        if ER_RE.search(following):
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


def strip_fenced_code_lines(lines: List[str]) -> List[str]:
    """Blank out lines inside fenced code blocks (``` or ~~~) while preserving line numbers."""
    out: List[str] = []
    fence_char = ""
    fence_len = 0
    for line in lines:
        stripped = line.lstrip()
        m = re.match(r"^(`{3,}|~{3,})", stripped)
        if m:
            marker = m.group(1)
            if not fence_char:
                fence_char = marker[0]
                fence_len = len(marker)
                out.append("")
                continue
            if marker[0] == fence_char and len(marker) >= fence_len and stripped[len(marker):].strip() == "":
                fence_char = ""
                fence_len = 0
                out.append("")
                continue
        out.append("" if fence_char else line)
    return out


def check_markdown_files(paths: List[Path], base_root: Path) -> List[Dict[str, Any]]:
    issues: List[Dict[str, Any]] = []
    card_defs: Counter = Counter()

    for path in sorted(paths):
        if path.name == "_TEMPLATE.md":
            continue
        rel = path.relative_to(base_root).as_posix() if path.is_relative_to(base_root) else path.name
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            issues.append({
                "level": "error", "rule": "encoding", "file": rel, "line": 0,
                "message": "file is not valid UTF-8",
            })
            continue

        raw_lines = text.splitlines()
        lines = strip_fenced_code_lines(raw_lines)
        prose_text = "\n".join(lines)

        for number, line in enumerate(lines, start=1):
            if not line:
                continue
            er_matches = list(ER_RE.finditer(line))
            er_types = {m.group(1).lower() for m in er_matches}
            is_fact = bool(FACT_RE.search(line)) and not is_meta_line(line)

            if is_fact and not er_matches:
                if not (FACT_GROUP_RE.match(line) and child_block_has_er(lines, number - 1)):
                    issues.append({
                        "level": "error", "rule": "fact-without-er",
                        "file": rel, "line": number,
                        "message": "【事实】 claim without Evidence Reference",
                    })

            if is_fact and er_types and er_types <= L3_ER_TYPES:
                issues.append({
                    "level": "error", "rule": "l3-only-evidence",
                    "file": rel, "line": number,
                    "message": "【事实】 supported only by L3 (ER:human); needs L0/L1/L2 evidence",
                })

            for er in er_matches:
                er_type = er.group(1).lower()
                locator = er.group(2).strip()
                if er_type not in VALID_ER_TYPES:
                    issues.append({
                        "level": "error", "rule": "invalid-er-type",
                        "file": rel, "line": number,
                        "message": f"invalid ER type '{er_type}'; allowed: {sorted(VALID_ER_TYPES)}",
                    })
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

        for match in CARD_DEF_RE.finditer(prose_text):
            card_defs[match.group(0).split()[-1]] += 1
        for match in TABLE_ID_RE.finditer(prose_text):
            card_defs[match.group(1)] += 1

        for match in LINK_RE.finditer(prose_text):
            target = match.group(1).split("#", 1)[0]
            if not target or target.startswith(("http://", "https://", "mailto:")):
                continue
            resolved = (path.parent / target).resolve()
            if not resolved.exists():
                issues.append({
                    "level": "warning", "rule": "broken-link",
                    "file": rel, "line": prose_text[: match.start()].count("\n") + 1,
                    "message": f"relative link does not resolve: {target}",
                })

    for card_id, count in card_defs.items():
        if count > 1:
            issues.append({
                "level": "error", "rule": "duplicate-card-id",
                "file": "", "line": 0,
                "message": f"{card_id} is defined {count} times (heading or table row)",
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


def run(target: Path, strict: bool = False) -> List[Dict[str, Any]]:
    if target.is_file():
        issues = check_markdown_files([target], target.parent)
    elif target.is_dir():
        issues = check_required_files(target)
        issues += check_markdown_files(list(target.rglob("*.md")), target)
        issues += check_card_sections(target)
    else:
        return [{
            "level": "error", "rule": "no-directory", "file": str(target),
            "line": 0, "message": "audit target does not exist",
        }]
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
