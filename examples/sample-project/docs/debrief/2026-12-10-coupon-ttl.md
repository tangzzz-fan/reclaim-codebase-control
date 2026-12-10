# 任务复盘：优惠券 TTL 调整（Mode 1 示例）

> 基线：`a1b2c3d` ｜ diff：`main...HEAD` ｜ 日期：2026-12-10
> 说明：Mode 1 默认纯对话，**不要求保存**。此处保存仅为演示简卡形态。

## 60 秒口述

我这次把券 TTL 从 300s 改成 60s，因为线上监控显示大量过期券仍被计入可用库存（不选 30s 是因为会给用户太短的核销窗口）。最容易被问住的是「配置改了，运行时为什么不生效」，答案是有个环境变量覆盖点，见 Change Map 第一行。

## Change Map

| 改动意图 | 第一入口（文件::符号） | 必须联动的点 | 最小验证命令 |
|---|---|---|---|
| 调整券 TTL | `src/coupon/engine.py::discount` | `config/app.yaml:coupon.ttl`、环境变量覆盖、审计日志时间戳 | `pytest -k coupon_ttl -v` |

| 线上 / 本地现象 | 搜什么日志关键词 | 断点打在哪 |
|---|---|---|
| 过期券仍可用 | `coupon_redeem` + TTL 时间戳 | `src/coupon/inventory.py::decr` |

## AI 痕迹快筛

| 信号 | 是否出现 | 证据（文件:行） | 处理 |
|---|---|---|---|
| fallback / catch-all | 无（已逐条核对） | — | — |
| 硬编码常量 | 无 | — | — |
| 吞异常 | 无 | — | — |
| 镜像实现测试 | 有 | `test://tests/test_coupon.py::test_discount` | 改用硬编码期望值 |
| flag / env check 无记录 | 有 | `config/app.yaml:coupon.ttl` | 补决策记录 EC-001 |
| 注释与实现漂移 | 无 | — | — |

## 盲区与反证

- 本次答不上来的问题：环境变量覆盖具体在哪个部署清单里设置？（登记【未知】，需人工确认）
- 待实证（⬜）：预测「TTL 改为 60s 后过期判断提前」→ 验证方法「查 `coupon_redeem` 日志时间戳」→ 结果 ⬜ 待实证

> 出口自检：60 秒口述 ✅ ｜ Change Map ✅ ｜ 暗坑快筛 6 项逐条 ✅ ｜ Recall-First 问答 ✅ ｜ 盲区登记 ✅
