# Tests & Fixtures

## 跑自测

```bash
python3 scripts/audit_lint.py examples/sample-project/docs/audit
python3 scripts/audit_lint.py examples/sample-project/docs/audit --json
```

预期：**0 error**。若有 warning，说明示例链接或章节有漂移，修示例而不是放宽规则。

## Fixtures

| 文件 | 用途 |
|---|---|
| `fixtures/valid-snippet.md` | 合格标注：事实带 ER、分组标题式事实、表格反证记录 |
| `fixtures/invalid-snippet.md` | 反模式：裸事实、循环证据、非法 ER 类型、L3 单独支撑事实、表格 ID 重复 |

Fixture 是片段，不是完整 audit 目录，不要直接传给 linter 当审计根目录。要验证新规则，把这些片段拼进一个带齐必需文件的 audit 目录再跑。

## 0.3.0 新增的检查

- `invalid-er-type`：ER 类型必须在白名单内（file/symbol/config/test/log/cmd/commit/human）
- `l3-only-evidence`：【事实】不能只靠 `ER:human`（L3）支撑
- `duplicate-card-id`：表格首列的 `PW/PH/EC/F-xxx` 也参与重复检测（此前只查标题，漏掉表格行）
- 分组标题式 `- **【事实】**：` 改为检查缩进子块中的 ER，不再误报
