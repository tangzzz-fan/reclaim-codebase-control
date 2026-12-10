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
| `fixtures/valid-snippet.md` | 合格标注示例（事实带 ER） |
| `fixtures/invalid-snippet.md` | 反模式示例（裸事实、循环证据） |

Fixture 是片段，不是完整 audit 目录，不要直接传给 linter 当审计根目录。
