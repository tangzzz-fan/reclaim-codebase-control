# Changelog

All notable changes to this project are documented here.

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
