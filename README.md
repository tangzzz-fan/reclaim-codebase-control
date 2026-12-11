# Reclaim Codebase Control

**可验证、只读的代码库审计与掌控恢复框架 —— 尤其适合 AI / vibe coding 之后的项目。**

一句话：把「我好像懂了」变成「我能举证、能预测、能被证伪地懂了」。

---

## 为什么需要它

AI 能让你一天写出过去一周的代码量，但它不会自动给你三样东西：

1. **心智模型** —— 代码在，但你不知道为什么这么写、改一处会坏哪里。
2. **设计所有权** —— 绕行被写成「架构」，临时方案被当成正式设计。
3. **可验证的理解** —— 讲得通的解释，不等于与真实系统对齐的解释。

这个技能提供**三档模式**：默认的 5–10 分钟任务复盘、30 分钟快速审计、多轮的完整掌控审计（6 阶段 + 2 个专项审计）。每一步都要求证据、三态标注和人类确认。**它不写业务代码**（除非你明确说「这次我自己写，你别动手」，进入副驾驶模式）。

---

## 核心原则

| 原则 | 含义 |
|---|---|
| 只读优先 | 除非用户明确许可，不改业务代码与构建配置，只产出审计文档与验证方案 |
| 三态标注 | 每条主张必须标 `【事实】` / `【推断】` / `【未知】` |
| 证据链 | 每条【事实】必须带 Evidence Reference（路径:行号 / 符号 / commit / 日志 / 测试） |
| 不美化绕行 | 临时方案必须标出原始痛点、代价、偿还条件，不许包装成正式设计 |
| 反证门禁 | 每个阶段出口必须完成一次高风险检验：预测先写、后验；命中写排除的误解 + 未覆盖边界，未命中写认知修正 |
| 先考后讲 | 日常模式按 frontier 一轮问完当前可答的问题，等你用大白话回答，再对照源码纠偏；AI 流畅 ≠ 你理解 |
| 台账会演化 | 判断被推翻时标 `superseded by`、保留旧条目，不静默覆盖——「曾经以为 X、后来发现 Y」本身是信号 |
| 人持有所有权 | 每个审计单元以用户可亲自执行的命令、日志、断点或测试结束；可选副驾驶模式由你自己敲键盘 |

---

## 安装

### WorkBuddy

方式 A（最简单，图形界面直传 `.zip`）：通过合集仓库 [tangzzz-fan/agent-skills](https://github.com/tangzzz-fan/agent-skills) 打包生成 `reclaim-codebase-control-skill-v0.4.1.zip`（切勿解压），在 WorkBuddy →「技能」→「添加技能 / 上传技能包」直接上传即可。

方式 B（命令行克隆）：

```bash
git clone https://github.com/tangzzz-fan/reclaim-codebase-control.git ~/.workbuddy/skills/reclaim-codebase-control
```

### Claude Code

```bash
git clone https://github.com/tangzzz-fan/reclaim-codebase-control.git ~/.claude/skills/reclaim-codebase-control
```

### Gemini CLI / 其他 Agent

把 `SKILL.md` 作为系统提示或项目指令载入；`references/` 按需读取，不必一次全注入。

---

## 三档模式

| 模式 | 什么时候用 | 耗时 | 产出 |
|---|---|---:|---|
| **Mode 1: Task Debrief**（默认） | 刚用 AI 写完功能 / 修完 bug / 提 PR 前 / 准备自己改代码 | 5–10 分钟 | 纯对话；可选存一张简卡，**不建 `docs/audit/`** |
| **Mode 2: Quick Audit** | 接手陌生模块、中小型 AI 项目 | 30 分钟 | 轻量审计 + 1 次 Find-It / 反证演练 |
| **Mode 3: Full Mastery Audit** | 失控大项目、重构前、团队沉淀 | 多轮 | 完整 `docs/audit/` + linter |

没有明确说「审计整个仓库 / 建 docs/audit」时，默认走 Mode 1。

## 快速上手

日常写完代码后（Mode 1）：

> 用 reclaim-codebase-control 过一遍刚才这个改动，先考我再讲，别写文件。

快速审计（Mode 2）：

> 用快速审计模式看这个仓库：入口、构建命令、Top 5 核心模块，然后选一个模块做精简卡片，最后做一次反证演练。明确标注这不是完整掌控。

完整审计（Mode 3）：

> 用 reclaim-codebase-control 审计 `src/cache/`，只读，从 Stage 0 预检开始，建 docs/audit。

Mode 3 会生成 `docs/audit/` 目录，并在每个阶段出口停下来等你确认。

---

## 工作流

```mermaid
flowchart LR
    M1[Mode 1 Task Debrief<br/>先考后讲 + Change Map] --> M2[Mode 2 Quick Audit<br/>30 分钟]
    M2 --> M3[Mode 3 Full Mastery]
    M3 --> S0[Stage 0 基线<br/>预检与脚手架]
    S0 --> S1[Stage 1 全景<br/>入口/命令/Top 10]
    S1 --> S2[Stage 2 模块卡片<br/>一次一个模块]
    S2 --> S3[Stage 3 关键链路<br/>端到端追踪]
    S3 --> S4[Stage 4 决策考古<br/>git 证据]
    S4 --> S5[Stage 5 风险与测试缺口]
    S5 --> S6[Stage 6 掌控训练<br/>五环循环]
    S2 -.-> PW[坑与绕行台账 PW-xxx]
    S5 -.-> PW
    S2 -.-> PH[实践亮点目录 PH-xxx]
    S5 -.-> PH
    S6 --> MASTER[掌控度 11/12<br/>+ 高风险反证]
```

每个阶段都有**人类门禁**：没达到掌控度门槛，就不许进入下一阶段。

**五环循环**：解释 → 预测 → 验证 → **反证** → 复述。反证要求预测先写后验：命中就写清排除了哪种误解、还剩哪些边界没测；没命中就写认知修正。**不要求故意写错预测来凑失败记录。**

---

## 目录结构

```text
reclaim-codebase-control/
├── SKILL.md                          # 主入口：三档模式、13 条硬约束、阶段表、门禁
├── references/
│   ├── task-debrief.md               # Mode 1：先考后讲、Change Map、Find-It、副驾驶模式
│   ├── stages-and-prompts.md         # Stage 1–6 + PW/PH 专项审计规格
│   ├── templates.md                  # 文档模板（含复盘卡、Change Map、反证记录）
│   ├── evidence-chain.md             # 证据链规范与三态判定树
│   ├── git-archaeology.md            # git 决策考古命令手册
│   ├── adversarial-verification.md   # 对抗式掌控验证（三种演练）
│   ├── ai-code-signals.md            # AI/vibe coding 痕迹识别
│   └── mastery-rubric.md             # 六维掌控度评分与阶段门禁
├── scripts/
│   └── audit_lint.py                 # 审计文档结构检查器（零依赖）
├── examples/sample-project/          # 完整示例审计产物
└── tests/                            # 自测说明与正反样例
```

---

## 检查器

检查器只验证**结构**：必需文件、事实是否带 ER、循环证据、ID 重复、模板章节、相对链接。它刻意**不验证 ER 指向的真实文件**——是否真正取证必须靠人。

```bash
python3 scripts/audit_lint.py /path/to/repo/docs/audit
python3 scripts/audit_lint.py examples/sample-project/docs/audit --json
python3 scripts/audit_lint.py /path/to/repo/docs/audit --strict
```

退出码：`0` 通过，`1` 存在错误。可直接挂进 CI 防止审计文档退化。

---

## 适合什么项目

- AI 生成代码占比高、缺少演进历史的项目
- 接手他人项目、需要重建心智模型
- 准备做较大重构前，想先知道「哪里不能随便改」
- 想把团队里的「坑与绕行」显式化、把「亮点」与「未转正绕行」区分开

不适合：只想快速改个 bug、不想留下审计文档的场景。这个框架的价值在**沉淀**，不在速度。

---

## FAQ

**和 code review 有什么区别？**
Code review 看一次改动是否正确；这个框架看整个模块/链路是否可被你独立掌控，包括历史动机、绕行代价和测试缺口。

**为什么默认只读？**
因为「边审边改」会让证据基线漂移，也无法区分「原设计如此」和「我刚改的」。先建立可信地图，再谈改动。

**会不会太重？**
默认的 Mode 1 只要 5–10 分钟、纯对话、不建文件。提问走 frontier：一轮问完当前能答的问题，依赖未决的排下一轮，不挤牙膏也不无限追问。30 分钟快速模式和完整审计按需选，不会默认强加。

**为什么要先考我，AI 直接讲不是更快？**
直接讲只增加「流畅性」（当下读得懂），不增加「存储强度」（下周还说得出来）。先考是提取练习，复盘卡留待实证槽位是间隔，Find-It Drill 换场景问是交错。费力想一下才答得出，是设计目标。

**为什么反证是必须的？**
只做解释和验证，容易得到「自洽但错误」的理解。关键是预测先写、后验：没命中写认知修正，命中也要写清排除了哪种误解、还剩哪些边界没测。**不要求故意写错预测**——形式主义反证比没有反证更糟。

**我想自己改代码，AI 只带路？**
说「这次我自己写，你别动手」，进入 Human-as-Driver 副驾驶模式：AI 只给「改哪、为什么、注意哪」，不代写代码，你敲完再让它审。

**能用在非 Python 项目吗？**
可以。ER 的路径/符号/commit/日志格式与语言无关；`audit_lint.py` 只检查 Markdown 结构。

---

## License

MIT — 见 [LICENSE](./LICENSE)。
