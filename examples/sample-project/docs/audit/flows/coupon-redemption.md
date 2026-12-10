# 关键调用链：coupon-redemption（示例）

> **审计基线**：`a1b2c3d` ｜ **审计日期**：2026-12-10 ｜ **涉及模块**：`coupon-engine`、`payment-gateway`

## 1. 文本时序图

```text
POST /orders → create_order() → discount() → redeem() → Redis DECR → 审计日志 → 返回订单金额
```

## 2. 逐步调用明细

| 步骤 | 文件 / 函数 | 输入 | 输出 | 副作用 | 可能失败点 | 证据（ER） |
|---|---|---|---|---|---|---|
| 1 | `[ER:symbol\|src/api/checkout.py::create_order]` | HTTP body | Order | 无 | 参数校验 | `[ER:symbol\|src/api/checkout.py::create_order]` |
| 2 | `[ER:symbol\|src/coupon/engine.py::discount]` | order + code | 金额 | 无 | 过期券 | `[ER:symbol\|src/coupon/engine.py::discount]` |
| 3 | `[ER:symbol\|src/coupon/engine.py::redeem]` | code + key | 剩余库存 | Redis DECR | 网络超时 | `[ER:symbol\|src/coupon/engine.py::redeem]` |
| 4 | `[ER:log\|log://logs/app.log#coupon_redeem]` | 核销结果 | — | 写日志 | 日志丢失 | `[ER:log\|log://logs/app.log#coupon_redeem]` |

## 3. 关键数据对象变形

| 阶段 | 对象形态 | 真值源 | 证据（ER） |
|---|---|---|---|
| 入口 | `OrderRequest` | HTTP body | `[ER:symbol\|src/api/checkout.py::create_order]` |
| 折扣后 | `PricedOrder` | 计算值 | `[ER:symbol\|src/coupon/engine.py::discount]` |
| 核销后 | `InventoryCount` | Redis | `[ER:symbol\|src/coupon/inventory.py::decr]` |

## 4. 事务 / 并发 / 缓存 / 重试 / 幂等点

- 【事实】库存扣减使用原子 `DECR`，不做读改写：`[ER:symbol|src/coupon/inventory.py::decr]`。
- 【推断】幂等键由 API 层生成：验证方式 `git grep -n "idempotency_key" src/api/`。
- 【未知】跨服务重试时是否复用同一幂等键：`需人工确认——查 payment-gateway 调用参数`。

## 5. 链路中的绕行、降级、兼容层与 fallback 检查

| 位置 | 性质 | 关联台账 ID | 影响与风险 | 证据（ER） |
|---|---|---|---|---|
| `redeem()` 内 Redis 超时分支 | 降级 | `PW-001` | 本地计数与 Redis 不一致 | `[ER:log\|log://logs/app.log#redis_down]` |

## 6. 最容易被改坏的地方 Top 5

1. 把 `DECR` 改成读改写 → 并发超卖。
2. 调整折扣计算顺序 → 金额偏差。
3. 移除幂等键 → 重复核销。
4. 删掉审计日志 → 无法对账。
5. 改动本地计数阈值 → 降级过早/过晚。

## 7. 人工实证方案（日志 / 断点 / 测试）

- **单测**：`pytest tests/test_coupon.py -k idempotent -v`
- **断点**：`src/coupon/engine.py::redeem` 的 Redis 分支
- **日志**：`grep coupon_redeem logs/app.log | tail -20`
- **实证结果**：✅ 2026-12-10 已用日志验证核销顺序；本地计数路径未覆盖。

## 8. Mutation 预测

| 小改动 | 预测影响（3 处） | 验证方法 | 实测 | 命中？ |
|---|---|---|---|---|
| 幂等键生成从 API 移到引擎 | ① 重复核销 ② 审计日志键变化 ③ 订单快照不一致 | 临时分支 + `pytest -k idempotent` | ② 命中，①③ 未出现 | 部分 |
