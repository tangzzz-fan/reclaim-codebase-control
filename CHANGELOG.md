# Changelog

All notable changes to this project are documented here.

## 0.4.1 — 2026-12-11

### Added & Fixed
- `scripts/audit_lint.py`: support single-file checking (Mode 1 debrief cards & fixtures) without requiring all 8 Mode 3 `docs/audit/` files
- `scripts/audit_lint.py`: ignore fenced code blocks (` ``` ` / `~~~`) so example snippets inside audit docs never trigger false-positive `fact-without-er`, `duplicate-card-id`, or `broken-link` errors
- `tests/test_audit_lint.py`: added zero-dependency `unittest` suite covering Mode 3 sample audit, Mode 1 debrief card, `valid-snippet.md`, `invalid-snippet.md`, and code-block exclusion
- `SKILL.md`: added WorkBuddy bilingual frontmatter metadata (`version`, `author`, `display_name`, `display_name_en`, `description_zh`, `description_en`, `license`, `compatibility`)

## 0.4.0 — 2026-12-10

Absorbed three ideas from the locally installed Matt Pocock skills (`/teach`, `/grilling`).

### Added
- `references/task-debrief.md` §2.1: cognitive base — fluency strength vs storage strength, retrieval practice / spacing / interleaving, and the "difficulty is the enemy when acquiring, the tool when consolidating" distinction (idea source credited)
- `references/templates.md` §10: Ledger Supersession — PW/PH cards gain a `Status` field (`active` / `superseded by` / `resolved|disproven`); overturned judgments are marked and retained rather than deleted
- `examples/sample-project/`: PW-002 → PW-003 and PH-001 → PH-002 supersession chains demonstrate the rule with evidence

### Changed
- `references/task-debrief.md` §2.2: fixed 2–3 round structure replaced by a design-tree + frontier protocol (ask the whole current frontier in one round; dependency-blocked questions go to a later round; facts are the agent's job, judgments are the user's). Compressed to fit the 5–10 min Mode 1 budget. Seed question pool preserved as categories, not fixed rounds.
- `references/task-debrief.md`: references to old R2/R3 round numbers updated; exit gate now requires one frontier round
- `references/templates.md`: PW/PH card templates gain Status lines
- `README.md`: recall-first and ledger-evolution principles added; FAQ explains why being quizzed beats being told

## 0.3.0 — 2026-12-10

From "heavy codebase archaeology" to "daily anti-dumbing + deep mastery" dual track.

### Added
- **Three-mode routing** in `SKILL.md`: Mode 1 Task Debrief (default, 5–10 min, no `docs/audit/`), Mode 2 Quick Audit (30 min), Mode 3 Full Mastery Audit (multi-round)
- `references/task-debrief.md`: recall-first protocol (ask before explaining), 60-second oral drill + PR reviewer simulation, Change Map / Co-change Set, AI-residue diff scan, Find-It Drill, Human-as-Driver co-pilot mode, optional minimal debrief card
- Hard constraint 13: recall-first — never dump a full polished explanation before the user answers
- `references/templates.md`: Task Debrief Card, Change Map, Find-It Drill templates
- `description` in `SKILL.md` now covers daily triggers: "刚用 AI 写完…", "提 PR 前考考我", "我想自己改这块代码", "接手了这个项目"
- `audit_lint.py` new checks: `invalid-er-type` (ER type whitelist), `l3-only-evidence` (human alone cannot support a 事实), `duplicate-card-id` now also scans table first-column rows (PW/PH/EC/F), grouping-style 事实 headers validated against child ERs instead of false-flagged
- `tests/fixtures`: added examples for the new checks; test README documents 0.3.0 checks

### Changed
- Hard constraint 12 renamed to **non-trivial falsification gate**: a hit is acceptable if the record states which misunderstanding was ruled out and which boundary remains untested; a miss requires cognitive correction. No more mandatory failed prediction; faking one is explicitly forbidden.
- `Pre-Output Self-Check` split into two gates by timing: draft gate (leave `⬜ 待实证` slots, don't fill in user results) vs stage-close gate (user actually ran the verification)
- `references/adversarial-verification.md`, `mastery-rubric.md`, `stages-and-prompts.md`: aligned to two-way falsification records and banned fake failures
- Mastery gates table and Stage 6 exit gate updated to non-trivial falsification check
- `README.md`: three-mode table, recall-first principle, Human-as-Driver FAQ, updated workflow diagram and file tree
- `examples/sample-project/`: F-001/F-002 de-duplicated across module card and onboarding (validates new table-row ID check)

## 0.2.0 — 2026-12-10

Methodology + engineering deepening.

### Added
- Hard constraint 11: evidence-chain gate — every 【事实】 requires an Evidence Reference; uncited claims auto-downgrade to 【推断】
- Hard constraint 12: falsification gate — stages cannot close without actively challenging a hypothesis
- `references/evidence-chain.md`: ER format, evidence levels L0–L3, three-state decision tree, conflict resolution, evidence decay, anti-patterns
- `references/git-archaeology.md`: command handbook for `blame`, `log -S/-G`, `bisect`, `reflog`, motive evidence levels, common traps
- `references/adversarial-verification.md`: five-step loop with Falsify; three drills (counter-example, mutation prediction, removal drill); falsification record table
- `references/ai-code-signals.md`: AI/vibe-coded section signals,判定流程, strengthened audit items
- `references/mastery-rubric.md`: six-dimension 0–2 scoring, per-stage gates, one-veto conditions, trend tracker
- `scripts/audit_lint.py`: zero-dependency structural linter for audit docs
- `examples/sample-project/`: complete 8-file audit deliverable demonstrating the output format
- `tests/`: valid/invalid snippet fixtures and self-test instructions
- 30-minute quick-start mode and capability map in `SKILL.md`

### Changed
- `SKILL.md`: 10 → 12 hard constraints; Stage 4 now mandates git archaeology; Stage 6 loop extended to Explain → Predict → Verify → Falsify → Retell
- `references/stages-and-prompts.md`: every stage now has an evidence rule, mastery gate and falsification exit requirement; module card 12 → 13 sections; flow card 7 → 8 sections
- `references/templates.md`: added audit index, evidence conflict and falsification record templates; all tables carry ER columns

## 0.1.0 — initial

- 10 hard constraints, 6 stages + 2 dedicated audits, 5 document templates
- Read-only audit framework with 【事实】/【推断】/【未知】 labeling
