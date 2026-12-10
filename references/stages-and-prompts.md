# Stages & Prompt Specifications

Use these stage specifications whenever executing a stage of `reclaim-codebase-control`. Always obey the 12 hard constraints, the evidence-chain rules, and the pre-output self-check in `SKILL.md`.

**Cross-cutting requirements (apply to every stage)**:
- Every【事实】carries an Evidence Reference — see [evidence-chain.md](./evidence-chain.md).
- Every stage exit runs the mastery gate — see [mastery-rubric.md](./mastery-rubric.md).
- Every stage exit records at least one challenge to a stated hypothesis — see [adversarial-verification.md](./adversarial-verification.md).

---

## Stage 1: Panoramic Overview (`docs/audit/overview.md`)

**Scope**: Repository root and top-level modules; do **not** dive into individual functions yet.

**Required Outputs**:
1. One-sentence project positioning and suspected core business capabilities.
2. Tech stack, build / run / test commands (cite exact file evidence; write `未知` if absent).
3. Directory responsibility table: `目录 | 疑似职责 | 证据 | 置信度`.
4. Entrypoint inventory: `HTTP/UI/CLI/Task/Event 入口 | 文件 | 作用 | 置信度`.
5. Top 10 core module candidates: `模块 | 为什么核心 | 依赖方向 | 证据`.
6. External dependencies & infrastructure: databases, caches, queues, SDKs, third-party APIs.
7. Drift vs existing architecture documentation (if an older `architecture.md` / `README.md` exists).
8. Candidate pitfalls/workarounds & practices/highlights leads (**leads only — do not jump to final verdicts**).
9. Top 10 most unclear questions, ranked by impact on regaining control.
10. Recommended **Top 3 modules** to audit next, with rationale.
11. **AI-code signal scan** (if suspected): only list observable signals as【推断】clues — see [ai-code-signals.md](./ai-code-signals.md).

**Exit Gate**:
- Ask the user to verify entrypoints & build/test commands, and pick which 3 core modules to audit in Stage 2.
- Run one falsification drill A: challenge the "top 3 core" choice with "如果选错，哪一项证据会不支持它？"
- Record baseline SHA and conflict mapping in `docs/audit/README.md`.

---

## Stage 2: Module Card (`docs/audit/modules/<module>.md`)

**Scope**: **Strictly 1 module** per pass. Refuse or split if asked to audit multiple modules at once.

**Required Sections**:
1. **模块职责**: 1 sentence + 3 concrete refinements.
2. **边界与公开接口**: Table `接口/函数/类 | 输入 | 输出 | 副作用 | 证据`.
3. **内部关键实现**: Key steps in execution order, each with file/symbol evidence.
4. **依赖与被依赖**: Table `上游 | 下游 | 耦合方式 | 风险 | 证据`.
5. **数据、配置与状态**: Table `关键数据结构 | 配置项 | 状态变化 | 持久化 | 证据`.
6. **错误处理与失败模式**: Each failure mode must include trigger + observable signal.
7. **测试现状与缺口** (focus on behavior gaps, not boilerplate coverage; include test-effectiveness check).
8. **设计原理重建**: Explicit `【事实】` / `【推断】` / `【未知】` breakdown with ERs.
9. **该模块的坑与绕行初稿**: Draft entries linked to `docs/audit/pitfalls-workarounds.md`.
10. **该模块的好实践与亮点初稿**: Draft entries linked to `docs/audit/practices-highlights.md` (flag any workaround conflicts).
11. **我应人工验证的 5 个问题**: Answerable without AI.
12. **掌控度自评**: 6-dimension score (see [mastery-rubric.md](./mastery-rubric.md)) + rationale + 5-question checklist.
13. **反证记录**: At least one drill A entry with method and result — see [adversarial-verification.md](./adversarial-verification.md).

**Exit Gate**: User verifies evidence & checks the **5 Core Questions** without AI. Rubric total ≥ 6/12.

---

## Stage 3: Critical Call Flows (`docs/audit/flows/<flow>.md`)

**Scope**: 1 critical business flow per pass (aim for Top 3 flows total).

**Required Outputs**:
1. Text sequence diagram: `入口 → 中间层 → 核心逻辑 → 存储/引擎/外部服务 → 返回/呈现`.
2. Step-by-step table: `步骤 | 文件/函数 | 输入 | 输出 | 副作用 | 可能失败点 | 证据`.
3. How key data objects transform across layers (name the truth source at each step).
4. Transactions, concurrency/threading, caching, retries, cancellation, and idempotency points.
5. **Workaround / degradation / compatibility layer / fallback check** along the flow (cross-link `PW-xxx`).
6. Top 5 places in this flow most easily broken by edits.
7. Concrete verification recipe: exact log markers, breakpoints, or tests the user can run to validate this flow.
8. **Mutation prediction**: one small-change prediction + verification result (drill B or C).

**Exit Gate**: User validates **at least 1 flow** via logs, breakpoints, or tests. Rubric total ≥ 8/12.

---

## Stage 4: Design Decision Archaeology

**Target Location**: Respect the repo's convention (`docs/adr/` by default, or `docs/devnotes/` if the repo forbids ADR). Never overwrite or delete prior recorded decisions — surface conflicts explicitly.

**Method**: Use [git-archaeology.md](./git-archaeology.md). Do not infer motives from current code shape alone.

**Required Sections**:
1. **背景与问题**
2. **可见证据** (`【事实】` from code, config, tests, comments, commits, existing docs, each with ER)
3. **性质判定**: Explicitly answer **"Is this a formal design, a workaround, or a highlight? Why?"**
4. **引入时点**: SHA + date from `git log -S` / `--diff-filter=A` / `git blame` (【事实】)
5. **当时上下文**: Parent commit state + message + linked issue/PR (【事实】or【未知】)
6. **可能的设计动机** (`【推断】` — never present as fact if commit/doc evidence is missing; write verification path)
7. **替代方案对比**: Table `方案 | 优点 | 缺点 | 当前项目适用性 | 置信度`
8. **当前取舍与风险**
9. **需要人工查证的历史信息** (`【未知】`)
10. **最小验证实验**: If redoing this today, what minimal experiment proves or disproves the choice?

**Exit Gate**: User confirms historical facts vs inferences. Rubric total ≥ 9/12. If motive cannot be evidenced, classify as 【无法判断】 and route to Stage 5 risk table — **never default to "intentional design"**.

---

## Stage 5: Risks & Test Gaps (`docs/audit/risks.md`)

**Scope**: Audited modules / flows. **Do NOT bulk-generate test code** — output a minimal actionable清单 first.

**Required Outputs**:
1. Risk register: `ID | 模块/链路 | 风险 | 触发条件 | 影响 | 证据 | 可能性(高/中/低) | 建议验证方式`.
2. Workarounds ranked by risk (linked to `PW-xxx`) with disposition recommendation (`补测试` / `转正` / `偿还` / `保留并写清边界`).
3. Highlights ranked by institutionalization value (linked to `PH-xxx`).
4. Minimal test gap matrix: `行为 | 现有测试 | 缺口 | 最小补充测试`.
5. Change-impact hotspots: editing X most easily cascades to Y.
6. 3 minimal experiments for the user to personally verify this week.
7. Evidence-conflict register: unresolved conflicts (from `evidence-chain.md` §4) with owner and next action.

**Exit Gate**: User decides disposition (repay/graduate/keep/test/institutionalize) for at least 1 workaround. Rubric total ≥ 10/12.

---

## Stage 6: Personal Mastery Training (`docs/audit/onboarding.md`)

**Core Loop**: `解释 → 预测 → 验证 → 反证 → 复述` (see [adversarial-verification.md](./adversarial-verification.md)).

**Required Outputs**:
1. **Learning path**: Which 5 files to read first, in exact order, and what to look for in each.
2. **20 verification questions**: 5 Factual + 5 Boundary + 5 Failure-mode + 5 Change-impact — all answerable without AI.
3. **Workaround & highlight drills**:
   - "What was the original pitfall behind `PW-xxx`? What is its cost? Under what condition can it be repaid?"
   - "What is the applicability boundary of `PH-xxx`? Can it transfer to another module? What are its side effects?"
4. **5 Predict-Verify drills**: Predict impact of changing X (or removing a workaround / promoting a highlight), paired with a concrete verification method. **Write predictions before running checks.**
5. **Falsification record table**: at least one non-trivial falsification check (prediction written before verification). Miss → cognitive correction; hit → rule out which misunderstanding + list untested boundaries — see §3–4 of the adversarial verification reference. **Do not fake a failed prediction.**
6. **Retell-in-your-own-words template**.
7. **Mastery rubric** (0–2 per dimension, 6 dimensions) — see [mastery-rubric.md](./mastery-rubric.md).
8. **Trend tracker** with baseline SHA and date.
9. **Recall-first sample**: 3 reviewer-style questions the user answered *before* seeing the explanation.

**Exit Gate**: User scores 0–2 per dimension **without AI**, total ≥ 11/12, and has completed at least one non-trivial falsification check with proper two-way record. Otherwise repeat with narrower scope.

---

## Dedicated Audit 1: Pitfalls & Workarounds

**Goal**: Surface workarounds, local substitutions, degradations, compatibility layers, and low-cost hacks; classify their nature, cost, reversibility, and repayment conditions.

**Table Columns**:
`ID | 模块/链路 | 原始痛点/踩坑症状 | 触发条件 | 当前方案 | 类型 | 证据 | 代价 | 风险 | 可逆性 | 是否临时 | 转正/偿还条件 | 最小验证实验 | 置信度`

**Strict Type Enum**:
`【临时绕行】` | `【局部替代】` | `【降级方案】` | `【兼容层】` | `【小代价方案】` | `【疑似技术债】` | `【无法判断】`

**Extra Required Summaries**:
- Top 5 most dangerous workarounds;
- Top 3 workarounds that can graduate to formal design at low cost;
- Top 3 workarounds that need regression tests immediately;
- 5 questions for human verification.

**Evidence Rule**: "原始痛点" without a commit/devnote/issue/TODO is【推断】or【未知】— **never write it as【事实】just because the current workaround is visible**.

---

## Dedicated Audit 2: Practices & Highlights

**Goal**: Extract effective, problem-driven practices with clear evidence and applicability boundaries.

**Table Columns**:
`ID | 问题场景 | 方案 | 为什么有效 | 证据 | 适用边界 | 副作用/风险 | 可复用性(高/中/低) | 是否建议推广 | 固化方式 | 置信度`

**Extra Required Summaries**:
- Top 5 practices most worth institutionalizing (specify: doc / test / template / decision record / lint rule);
- Top 3 practices that fit only the current context and should NOT be blindly promoted;
- Explicit list of **Highlight-vs-Workaround conflicts** (items that look clever but are actually temporary workarounds).

**Evidence Rule**: "为什么有效" must be tied to the specific repo problem; generic architecture slogans are rejected by hard constraint 10.
