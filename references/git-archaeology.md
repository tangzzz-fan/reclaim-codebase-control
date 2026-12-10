# Git Archaeology — 决策考古手册

> 本文件是 Stage 4 的操作细则。回答「为什么当初这么写」时，**不要猜，去查历史**。
> 原则：commit 只能证明「发生了什么」，不能单独证明「为什么」——动机需要 PR / issue / 当时的代码状态共同支撑。

---

## 1. 命令手册

所有命令默认在审计基线 `<sha>` 上执行，结果 copy 到决策草稿时附 `[ER:cmd|...]`。

### 1.1 定位「谁在什么时候引入的」

| 目的 | 命令 | 输出用途 |
|---|---|---|
| 行级归属 | `git blame -L 40,60 -- src/cache.py` | 精确行号的作者与时间 |
| 忽略格式化噪声 | `git blame -w -C -C -C -- src/cache.py` | 追踪复制/移动过的代码 |
| 查看该行之前是什么 | `git show <blame-sha>^:src/cache.py \| sed -n '40,60p'` | 改动前后对比 |
| 文件完整演进 | `git log --follow --oneline -- src/cache.py` | 含改名的历史 |

### 1.2 定位「某个符号/字符串何时出现或消失」

| 目的 | 命令 | 说明 |
|---|---|---|
| 字符串增删 | `git log -S "refreshToken" --oneline -- src/` | `-S` 统计出现次数变化 |
| 正则内容变化 | `git log -G "retry.*count" --oneline -- src/` | `-G` 匹配 diff 行 |
| 首次引入 | `git log --diff-filter=A --oneline -- src/cache.py` | A = Added |
| 被删除 | `git log --diff-filter=D --oneline -- src/cache.py` | D = Deleted |
| 带 patch | `git log -p -S "FLAG_X" -- src/` | 直接看当时写了什么 |

### 1.3 定位「退化是哪个提交造成的」

```bash
git bisect start
git bisect bad HEAD
git bisect good <已知正常的 SHA>
# 每次 bisect 停下后，运行一个可自动判定的命令：
git bisect run ./tests/check_regression.sh
git bisect reset
```

**前提**：必须有可自动判定「好/坏」的脚本；没有就先造最小复现，别靠肉眼。

### 1.4 补充线索

| 目的 | 命令 |
|---|---|
| 搜绕行痕迹 | `git log --all --grep="TODO\|FIXME\|HACK\|workaround\|临时\|绕过" -i --oneline` |
| 查本地丢失的提交 | `git reflog --date=iso` |
| 看提交全貌 | `git show --stat --format=fuller <sha>` |
| 看某次提交的单文件 diff | `git show <sha> -- src/cache.py` |
| 追溯配置键 | `git log -p -S "cache.ttl" -- config/` |
| 关联 issue/PR | `git log --format="%h %s%n%b" \| grep -i "#[0-9]"` |

---

## 2. 决策考古三问

对每一个可疑设计，按顺序回答并记录：

1. **何时引入？** → `git log -S` / `--diff-filter=A` → 得到 SHA 与日期。
2. **当时上下文是什么？** → `git show <sha>` 的父提交状态 + commit message + 关联 issue/PR。
3. **当时有哪些替代方案？** → 从同期的 commit、devnotes、ADR、issue 讨论中找；找不到就写【未知】，不要替古人编理由。

**输出格式**：

| 问题 | 回答 | 证据 | 标注 |
|---|---|---|---|
| 何时引入 | 2026-03-12 提交 `a1b2c3d` | `[ER:cmd\|git log -S "retryCount" --oneline]` | 【事实】 |
| 当时上下文 | 父提交删除了统一重试中间件 | `[ER:commit\|git:a1b2c3d]` + `[ER:commit\|git:a1b2c3d^]` | 【事实】 |
| 动机 | 可能是为了避免中间件在 X 场景下的阻塞 | 无直接证据 | 【推断】验证方式：查 issue #231 |
| 替代方案 | 未知 | 无 | 【未知】需人工确认：当时是否评估过退避策略 |

---

## 3. 动机证据等级

| 来源 | 等级 | 判定 |
|---|---|---|
| commit diff 明确显示「因为 A 所以改成 B」 | L0 | 可支撑【事实】 |
| commit message 写了动机 | L1 | 【事实】但需注明「据 commit message」 |
| PR / issue 讨论明确记录权衡 | L1 | 【事实】，优先级高于 commit message |
| 同期 devnotes / ADR | L1 | 【事实】 |
| 从代码结构反推动机 | — | 【推断】，必须写验证方式 |
| 现在的人回忆「当时好像是…」 | L3 | 【未知/需人工确认】 |

**禁止**：把 commit message 的措辞直接升级为「团队决定这么做」。写了理由 ≠ 做过决策。

---

## 4. 常见陷阱

| 陷阱 | 表现 | 绕行 |
|---|---|---|
| squash merge | 历史被压成一条，看不到过程 | 查 PR 描述 / reflog；找不到就写【未知】 |
| rebase / 历史重写 | SHA 变化，旧引用失效 | 用 `-S` / `-G` 按内容查，不依赖 SHA |
| 大批量生成提交 | 一次提交几百文件，无区分度 | 按文件分组，聚焦目标文件 |
| 格式化提交淹没历史 | `git blame` 全是格式化 author | `git blame -w` 忽略空白 |
| 删除后重建 | `--follow` 断链 | 用 `-S` 按符号内容跨文件查 |
| 多分支并行 | 主线看不到引入点 | `git log --all` / `git branch -a --contains <sha>` |
| 浅克隆 | 历史不完整 | `git fetch --unshallow` 后再查，或写【未知】 |

---

## 5. 与台账联动

考古结论落到三类处置：

| 结论 | 去向 |
|---|---|
| 「这是有意设计，且有当时证据」 | `PH-xxx` 亮点候选，写清适用边界 |
| 「这是绕行，偿还条件已具备」 | `PW-xxx` 标为可转正/可偿还 |
| 「既不是设计也不是绕行，是历史遗留」 | `PW-xxx` 标为【疑似技术债】，进 Stage 5 风险表 |

**红线**：考古找不到动机时，**不许默认归类为「有意设计」**。归类为【无法判断】，进风险表等待人工确认。
