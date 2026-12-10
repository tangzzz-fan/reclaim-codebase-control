# 合格标注示例

- 【事实】库存扣减使用原子 `DECR`：`[ER:symbol|src/coupon/inventory.py::decr]`。
- 【推断】本地计数用于应对 Redis 抖动：验证方式 `git log -S "local_count" --oneline`。
- 【未知】是否存在 ADR：`需人工确认——查看 docs/devnotes/decisions/`。

| 主张 | 证据（ER） |
|---|---|
| 配置 TTL 为 300s | `[ER:config\|config/app.yaml:coupon.ttl]` |

## 分组标题式【事实】（子项带 ER，不应误报）

- **【事实】**：
  - 缓存淘汰策略为 LRU：`[ER:symbol|src/cache.py::LruCache]`
  - 最大条目数为 512：`[ER:config|config/app.yaml:cache.maxsize]`

## 反证记录（表格首列 ID，重复会被检出）

| ID | 假设 | 预测 | 实测 | 命中？ | 认知修正 / 排除了什么误解 + 剩余边界 |
|---|---|---|---|---|---|
| F-001 | 缓存未命中一定回源 | DB QPS 同步上升 | QPS 未变 | ❌ | 存在本地兜底；未覆盖多副本场景 |
