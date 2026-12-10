# Sample Project — 审计产物示例

这是一个**虚构的** `checkout-service` 审计产物示例，用来展示「一份合格的 `docs/audit/` 长什么样」。

## 看什么

1. [docs/audit/README.md](./docs/audit/README.md) — 索引、基线、阶段进度、冲突登记
2. [docs/audit/overview.md](./docs/audit/overview.md) — 全景扫描与三态标注
3. [docs/audit/modules/coupon-engine.md](./docs/audit/modules/coupon-engine.md) — 13 节模块卡片
4. [docs/audit/flows/coupon-redemption.md](./docs/audit/flows/coupon-redemption.md) — 8 节链路卡片
5. [docs/audit/pitfalls-workarounds.md](./docs/audit/pitfalls-workarounds.md) — 坑与绕行台账
6. [docs/audit/practices-highlights.md](./docs/audit/practices-highlights.md) — 实践亮点目录
7. [docs/audit/risks.md](./docs/audit/risks.md) — 风险与最小测试缺口
8. [docs/audit/onboarding.md](./docs/audit/onboarding.md) — 五环掌控训练

## 自测

```bash
python3 ../../scripts/audit_lint.py ./docs/audit
```

示例中的 ER 指向虚构仓库路径，**linter 只检查结构，不验证 ER 指向的真实文件**——这是刻意设计：是否真正取证必须靠人。
