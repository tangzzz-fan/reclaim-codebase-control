# 合格标注示例

- 【事实】库存扣减使用原子 `DECR`：`[ER:symbol|src/coupon/inventory.py::decr]`。
- 【推断】本地计数用于应对 Redis 抖动：验证方式 `git log -S "local_count" --oneline`。
- 【未知】是否存在 ADR：`需人工确认——查看 docs/devnotes/decisions/`。

| 主张 | 证据（ER） |
|---|---|
| 配置 TTL 为 300s | `[ER:config\|config/app.yaml:coupon.ttl]` |
