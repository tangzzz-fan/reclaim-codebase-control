# 项目掌控恢复审计：checkout-service（示例）

> **审计基线**：`a1b2c3d` ｜ **建立日期**：2026-12-10 ｜ **最后复核**：2026-12-10
> **仓库规则来源**：`AGENTS.md`（示例）
> **纪律**：只读分析；区分【事实】【推断】【未知】；每条【事实】附 ER；证据不足写「未知/需人工确认」。

## 仓库特定映射

| 通用路径 | 本仓库实际路径 | 依据 |
|---|---|---|
| `docs/audit/` | `docs/audit/` | `[ER:file\|AGENTS.md:L12-L18]` |
| `docs/adr/` | `docs/devnotes/decisions/` | `[ER:config\|AGENTS.md:decision-log]` |

## 阶段进度

| 阶段 | 状态 | 产出 | 出口门禁 | 掌控度 |
|---|---|---|---|---|
| Stage 0 | ✅ | 本索引 | 范围确认 | — |
| Stage 1 | ✅ | [overview.md](./overview.md) | Top 3 模块选定 | — |
| Stage 2 | ✅（1 个模块） | [modules/coupon-engine.md](./modules/coupon-engine.md) | 5 问脱稿 | 8/12 |
| Stage 3 | ✅（1 条链路） | [flows/coupon-redemption.md](./flows/coupon-redemption.md) | 日志实证 | 9/12 |
| Stage 4 | ⬜ | 待补 | git 三问 | — |
| Stage 5 | ✅ | [risks.md](./risks.md) | 拍板 1 个绕行 | 10/12 |
| Stage 6 | ⬜ | [onboarding.md](./onboarding.md) 已起草 | 反证闭环 | 待评 |

## 当前 Top 3 核心模块

1. `coupon-engine`（已审计）
2. `payment-gateway`（待审计）
3. `order-state-machine`（待审计）

## 掌控度趋势

| 日期 | 基线 SHA | 模块/链路 | 总分/12 | 反证次数 | 复核人 |
|---|---|---|---:|---:|---|
| 2026-12-10 | `a1b2c3d` | coupon-engine | 8 | 1 | Tang |

## 未解决证据冲突

| ID | 主张 A | 证据 A | 主张 B | 证据 B | 消解方式 | 负责人 |
|---|---|---|---|---|---|---|
| EC-001 | 券 TTL 为 300s | `[ER:config\|config/app.yaml:coupon.ttl]` | 运行时为 60s | `[ER:log\|log://logs/app.log#2026-12-10T09:31:22]` | 查环境变量覆盖 | Tang |
