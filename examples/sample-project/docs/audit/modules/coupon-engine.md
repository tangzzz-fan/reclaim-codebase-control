# 模块卡片：coupon-engine（示例）

> **路径范围**：`src/coupon/` ｜ **审计基线**：`a1b2c3d` ｜ **审计日期**：2026-12-10
> **纪律**：只读分析；区分【事实】【推断】【未知】；每条【事实】附 ER；证据不足写「未知/需人工确认」。

## 1. 模块职责

- **一句话定位**：计算订单可用优惠券折扣，并负责券库存的原子扣减与释放。
- **3 条细化**：
  1. 【事实】对订单行应用折扣并返回最终金额：`[ER:symbol|src/coupon/engine.py::discount]`。
  2. 【事实】通过 Redis 扣减券库存：`[ER:symbol|src/coupon/inventory.py::decr]`。
  3. 【推断】在失败时释放已占库存：验证方式 `pytest tests/test_coupon.py -k release -v`。

## 2. 边界与公开接口

| 接口 / 函数 / 类 | 输入 | 输出 | 副作用 | 证据（ER） |
|---|---|---|---|---|
| `discount(order, code)` | 订单、券码 | 折扣后金额 | 无 | `[ER:symbol\|src/coupon/engine.py::discount]` |
| `redeem(code, idempotency_key)` | 券码、幂等键 | 剩余库存 | Redis DECR + 审计日志 | `[ER:symbol\|src/coupon/engine.py::redeem]` |
| `release(code, key)` | 券码、幂等键 | bool | Redis INCR | `[ER:symbol\|src/coupon/inventory.py::release]` |

**不属于本模块**：支付扣款、订单状态落库。

## 3. 内部关键实现

1. 【事实】先按 `code` 查询券定义，再校验有效期：`[ER:symbol|src/coupon/engine.py::discount]`。
2. 【事实】库存扣减使用 `DECR` 而非读改写：`[ER:symbol|src/coupon/inventory.py::decr]`。
3. 【事实】每次核销写入审计日志 `coupon_redeem`：`[ER:log|log://logs/app.log#coupon_redeem]`。

## 4. 依赖与被依赖

| 上游（调用方） | 下游（被依赖方） | 耦合方式 | 风险 | 证据（ER） |
|---|---|---|---|---|
| `src/api/checkout.py::create_order` | — | 直接调用 | 金额错误影响收入 | `[ER:symbol\|src/api/checkout.py::create_order]` |
| — | Redis | 网络调用 | 不可用触发降级 | `[ER:config\|config/app.yaml:redis.url]` |
| — | 审计日志 | 写日志 | 日志丢失无法对账 | `[ER:log\|log://logs/app.log#coupon_redeem]` |

## 5. 数据、配置与状态

| 关键数据结构 | 配置项 | 状态变化与真值源 | 持久化 | 证据（ER） |
|---|---|---|---|---|
| 券定义 `Coupon` | `coupon.ttl` | 真值源为配置 | 配置中心 | `[ER:config\|config/app.yaml:coupon.ttl]` |
| 库存计数 | — | 真值源为 Redis key | Redis | `[ER:symbol\|src/coupon/inventory.py::decr]` |
| 订单券快照 | — | 写入订单表 | DB | `[ER:file\|src/coupon/engine.py:L58-L70]` |

## 6. 错误处理与失败模式

| 失败模式 | 触发条件 | 可观测信号 | 证据（ER） | 标注 |
|---|---|---|---|---|
| Redis 不可用 | 连接超时 | 日志 `redis_down` + 本地计数启用 | `[ER:log\|log://logs/app.log#redis_down]` | 【事实】 |
| 重复核销 | 幂等键重复 | 库存只减一次 | `[ER:test\|test://tests/test_coupon.py::test_idempotent]` | 【事实】 |
| 快照写失败 | DB 异常 | 订单金额与券记录不一致 | — | 【未知】需人工确认是否有补偿 |

## 7. 测试现状与缺口

- **现有测试**：`tests/test_coupon.py` 覆盖折扣计算与幂等。
- **核心缺口**：Redis 故障下的降级路径无行为测试。
- **测试有效性**：`test_discount` 的断言复用 `engine._compute(key)`，属于镜像实现，无法抓住计算逻辑 bug。

## 8. 设计原理重建

- **【事实】** 库存扣减使用 Redis 原子操作：`[ER:symbol|src/coupon/inventory.py::decr]`。
- **【推断】** 本地计数是为了应对 Redis 抖动：验证方式 `git log -S "local_count" --oneline`。
- **【未知】** 是否有 ADR 记录该降级决策：`需人工确认——查看 docs/devnotes/decisions/`。

## 9. 该模块的坑与绕行初稿

- `PW-001`：Redis 不可用时启用本地计数 → `【降级方案】`，详见 [坑与绕行台账](../pitfalls-workarounds.md)。
- `PW-002`：配置 TTL 与运行时 TTL 不一致 → `【无法判断】`，待 EC-001 消解。

## 10. 该模块的好实践与亮点初稿

- `PH-001`：核销幂等键设计 → 绑定「重复扣库存」这个具体问题，适用边界见 [实践亮点目录](../practices-highlights.md)。
- 绕行冲突检查：`PH-001` 不是绕行；`PW-001` 不得写入亮点目录。

## 11. 我应人工验证的 5 个问题

1. 券库存的真值源到底是什么？DB 快照会不会成为第二真值源？
2. 本地计数在 Redis 恢复后如何对账？
3. 幂等键的生成规则由谁负责，能否跨请求复用？
4. 券过期的时区依据是什么？
5. 如果删掉本地计数降级，第一个坏掉的场景是什么？

## 12. 掌控度自评（0–2）

| 职责 | 边界 | 数据流 | 失败模式 | 变更影响 | 绕行/亮点 | 总分/12 |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 2 | 1 | 1 | 1 | 1 | 8 |

> 未达 Stage 5 门槛 10/12，按门禁不得进入下一阶段；本示例为演示结构，后续阶段为假设补齐。

## 13. 反证记录

| ID | 假设 | 预测 | 反证方法 | 实测结果 | 命中？ | 认知修正 / 排除了什么误解 + 剩余边界 | 证据 |
|---|---|---|---|---|---|---|---|
| F-001 | 券库存只由 Redis 决定 | 未命中时 DB 快照同步更新 | `pytest -k idempotent -v` + 查日志 `db_fetch` | 命中率下降但无 DB 写入 | ❌ | 存在本地计数兜底，不是纯 Redis 真值源 | `[ER:log\|log://logs/app.log#redis_down]` |
