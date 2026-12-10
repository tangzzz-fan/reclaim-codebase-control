# 坑与绕行台账（示例）

> 严格类型枚举：`【临时绕行】` `【局部替代】` `【降级方案】` `【兼容层】` `【小代价方案】` `【疑似技术债】` `【无法判断】`
> 纪律：不把绕行包装成正式设计；每条都要有原始痛点、代价、偿还条件和最小验证实验。

> **演化规则**：旧判断被推翻时标 `superseded by`，不删除。见 `templates.md` §10。

| ID | 模块/链路 | Status | 原始痛点/触发条件 | 当前方案 | 类型 | 证据（ER） | 代价 | 风险 | 可逆性 | 是否临时 | 转正/偿还条件 | 最小验证实验 | 置信度 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PW-001 | coupon-engine | active | Redis 抖动导致核销失败 | 本地计数兜底 | `【降级方案】` | `[ER:log\|log://logs/app.log#redis_down]` | 一致性、认知 | 与 Redis 对账不一致 | 高 | 是 | 加入对账任务并验证一致后移除 | 禁用本地计数，跑 `pytest -k redis_down` | 中 |
| PW-002 | coupon-engine | superseded by PW-003 | 配置 TTL 与运行时不符 | 以为是环境变量覆盖，定性【无法判断】 | `【无法判断】` | `[ER:config\|config/app.yaml:coupon.ttl]`、`[ER:log\|log://logs/app.log#2026-12-10T09:31:22]` | 认知 | 过期判断错误 | 高 | 未知 | 已由 PW-003 承接 | `grep -R "coupon.ttl" src/ config/` | 低 |
| PW-003 | coupon-engine | active | 券过期判断用了启动时快照的 TTL，不随配置热更新 | 改为每次读取动态 TTL | `【临时绕行】` | `[ER:symbol\|src/coupon/engine.py::ttl_snapshot]`、`[ER:commit\|git:b2c3d4e]` | 认知 | 配置变更后行为不一致 | 高 | 是 | 换成配置中心推送后移除快照 | 改 TTL 后运行 `pytest -k coupon_ttl -v` | 高 |

> **PW-002 → PW-003 的推翻链**：原以为只是环境变量覆盖（PW-002），查 `git show b2c3d4e` 后发现真正原因是启动快照（`[ER:commit|git:b2c3d4e]`）。旧条目保留并标 `superseded by`，不是删掉。

## Top 5 危险绕行

1. `PW-001` 本地计数与 Redis 无对账机制，金额一致性风险最高。

## Top 3 可低成本转正

1. `PW-001`：补对账 + 行为测试后可转为正式降级策略。

## Top 3 需立即补回归测试

1. `PW-001` Redis 故障路径。

## 人工验证 5 问

1. 本地计数何时启用、何时回切？
2. 谁负责 Redis 恢复后的对账？
3. TTL 覆盖来自哪个环境？
4. 这个绕行有 commit 或 issue 记录吗？
5. 删除它的第一个受影响场景是什么？
