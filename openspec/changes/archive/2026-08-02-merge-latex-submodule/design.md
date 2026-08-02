## Context

当前 `latex/` 目录在根仓库 index 中以 mode 160000（gitlink）注册，指向内层仓库的 commit `9b6554b`。内层仓库有 5 条独立提交，无 remote。外层仓库 remote 为 `github.com/877660224/dalunwen.git`。目标是消除 submodule 结构，将 `latex/` 内容直接纳入外层仓库。

## Goals / Non-Goals

**Goals:**
- `latex/` 下所有文件直接由外层仓库追踪
- 外层 `git push` 能完整推送 `latex/` 内容
- 内层仓库历史以文本存档保留，不丢失提交信息

**Non-Goals:**
- 不合并内层仓库的 git 历史到外层仓库（保持外层历史线性）
- 不改变 `latex/` 内部文件内容和目录结构
- 不修改编译配置和 VSCode 设置

## Decisions

### D1: 用 `git rm --cached` + 重新 `git add` 而非 `git submodule deinit`

**选择**: `git rm --cached latex` 移除 gitlink 条目，删除 `latex/.git`，然后 `git add latex/` 重新添加为普通文件。

**理由**: `git submodule deinit` 面向已注册的正式 submodule（有 `.gitmodules`），本项目无 `.gitmodules`，是意外创建的嵌套仓库，直接操作 index 更简洁可靠。

**备选**: `git submodule deinit -f latex` + `git rm latex` — 但无 `.gitmodules` 时可能报错，不如直接索引操作可控。

### D2: 内层历史以文本存档保留，不做 git 历史合并

**选择**: 将 `latex/` 内层仓库的 `git log` 导出为 `temp/latex_submodule_history.txt`，然后删除 `latex/.git`。

**理由**: 内层仅 5 条提交，历史价值有限；合并历史（`git merge --allow-unrelated-histories`）会引入复杂性和冲突风险，收益不大。文本存档已保留足够信息（作者、日期、message）。

**备选**: `git subtree` 或 `git filter-branch` 合并历史 — 过于复杂，且外层仓库已有 `latex/` 的旧版快照提交，重复内容多。

### D3: 编译产物纳入 .gitignore

**选择**: 在合并前检查并更新 `.gitignore`，确保 `latex/` 下的 `.aux`, `.log`, `.bbl`, `.bcf`, `.fls`, `.fdb_latexmk`, `.out`, `.run.xml`, `.synctex.gz`, `.xdv`, `.toc` 等编译产物被忽略，不纳入版本控制。

**理由**: 内层仓库此前追踪了部分编译产物（`main.bbl`, `main.pdf` 等），合并后应统一遵循外层 `.gitignore` 规则。

## Risks / Trade-offs

- **[风险] 内层仓库未推送的提交丢失** → 已通过导出 `git log` 文本存档到 `temp/` 缓解；删除 `.git` 前确认存档完成
- **[风险] 操作中误删 `latex/` 文件** → 全程仅操作 `.git` 和 index，不触碰 `latex/` 下的源文件；操作前先备份关键文件清单
- **[风险] 外层仓库首次 push 体积增大** → 可接受的一次性代价；后续不再有此问题
- **[权衡] 内层 git 历史不保留为可操作仓库** → 文本存档已足够记录变更脉络，实际开发中极少回溯内层历史
