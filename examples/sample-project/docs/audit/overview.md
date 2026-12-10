# Stage 1 全景扫描：checkout-service（示例）

> **审计基线**：`a1b2c3d` ｜ **审计日期**：2026-12-10
> **纪律**：只读分析；区分【事实】【推断】【未知】；每条【事实】附 ER。

## 1. 项目定位

- 【推断】订单结账与优惠计算的 HTTP 服务。验证方式：`grep -R "create_order" src/ -n`。
- 【未知】是否承担支付撮合：`需人工确认——查看 `docs/product-scope.md` 是否存在`。

## 2. 技术栈与命令

| 项目 | 值 | 证据（ER） |
|---|---|---|
| 语言 | Python 3.11 | `[ER:config\|pyproject.toml:requires-python]` |
| 测试命令 | `pytest -q` | `[ER:file\|Makefile:L14-L16]` |
| 启动命令 | `uvicorn src.api:app` | `[ER:file\|README.md:L8]` |

## 3. 目录职责

| 目录 | 疑似职责 | 证据（ER） | 置信度 |
|---|---|---|---|
| `src/api/` | HTTP 入口 | `[ER:symbol\|src/api/checkout.py::create_order]` | 高 |
| `src/coupon/` | 优惠计算 | `[ER:file\|src/coupon/engine.py:L1-L40]` | 高 |
| `src/payment/` | 支付适配 | `[ER:file\|src/payment/gateway.py:L1-L30]` | 中 |

## 4. 入口清单

| 入口 | 文件 | 作用 | 置信度 |
|---|---|---|---|
| HTTP POST `/orders` | `[ER:symbol\|src/api/checkout.py::create_order]` | 创建订单并核销优惠券 | 高 |
| CLI `reconcile` | `[ER:symbol\|src/cli.py::reconcile]` | 对账 | 中 |

## 5. Top 10 核心模块候选

| 模块 | 为什么核心 | 证据（ER） |
|---|---|---|
| `coupon-engine` | 直接影响金额 | `[ER:symbol\|src/coupon/engine.py::discount]` |
| `payment-gateway` | 外部资金流 | `[ER:symbol\|src/payment/gateway.py::charge]` |
| `order-state-machine` | 状态真值源 | `[ER:file\|src/order/state.py:L1-L60]` |

## 6. 外部依赖

- 【事实】使用 Redis 作为券库存计数存储：`[ER:config\|config/app.yaml:redis.url]`。
- 【推断】支付走第三方 SDK：验证方式 `git grep -n "import stripe"`。

## 7. 与既有架构文档的漂移

- 【事实】`docs/architecture.md` 声称券计算为同步调用，但入口函数带 `async` 修饰：`[ER:file\|docs/architecture.md:L22]`、`[ER:symbol\|src/api/checkout.py::create_order]`。

## 8. 坑与亮点线索（仅候选，不定性）

- 【推断】券 TTL 配置与运行时不一致，可能是环境覆盖：验证方式 `grep -R "coupon.ttl" src/ config/`。
- 【推断】`payment/gateway.py` 有长 fallback 链，可能是绕行：验证方式查 `git log -S "fallback"`。

## 9. Top 10 待澄清问题（节选）

1. 券库存的扣减是原子操作吗？
2. 失败重试会不会重复核销？
3. 谁拥有订单状态的真值？

## 10. 建议下一步

1. 先审 `coupon-engine`（金额影响最大）。
2. 再审 `payment-gateway`（外部依赖）。
3. 最后审 `order-state-machine`（状态真值）。

## 出口门禁

- 用户已确认入口与测试命令：⬜ 待确认
- 反证演练 A：「如果 `coupon-engine` 不是核心，哪项证据会不支持它？」→ 待记录
