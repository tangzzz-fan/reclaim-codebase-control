# Contributing

欢迎补充方法论、修正规则、改进示例。这个仓库的产出是**文档与检查器**，不是业务代码。

## 贡献方式

| 类型 | 做法 |
|---|---|
| 修错别字/链接 | 直接 PR |
| 新增 reference | 先开 issue 说明它解决什么审计失败模式，再 PR |
| 改硬约束 | 必须先给出「现有规则被绕过」的真实案例 |
| 改检查器 | 同时补 fixture 与对应测试说明 |
| 新语言示例 | 保持 8 个必需文件 + 13 节模块卡片 + 8 节链路卡片的结构 |

## 写作规范

1. `SKILL.md` 只放**入口、约束、路由、门禁**；操作细节放 `references/`。
2. 新增规则必须能被检查或能被人类明确执行；不接受「建议注意…」这类空话。
3. 所有【事实】示例必须带 ER；表格内 ER 的竖线写成 `\|`，避免破坏表格。
4. 不输出「用了分层架构」这类通用口号；亮点必须绑定具体仓库问题。
5. 绕行不许写成亮点；找不到动机就写【未知】。
6. 中英文混用沿用现有风格：中文术语保留 `【事实】`、`坑与绕行`、`掌控度`，英文用于流程与命令说明。

## 本地验证

```bash
python3 scripts/audit_lint.py examples/sample-project/docs/audit
python3 -m py_compile scripts/audit_lint.py
```

预期 0 error、0 warning。若你改了模板章节，同步更新 `scripts/audit_lint.py` 中的 `MODULE_SECTIONS` / `FLOW_SECTIONS` 和示例。

## PR 检查清单

- [ ] 修改有对应的 issue 或明确说明理由
- [ ] 示例通过 lint
- [ ] 相对链接有效
- [ ] 新增规则与现有 12 条硬约束不冲突
- [ ] `CHANGELOG.md` 已更新
