## Why

`latex/` 目录在项目根仓库中被意外注册为 git submodule（mode 160000），其内部拥有独立的 `.git` 仓库和提交历史，但未配置任何 remote。这导致外层 `git push` 不会推送 `latex/` 的实际内容（只推一个 commit 指针），`latex/` 的修改在外层仓库中不可见，存在内容丢失风险。需要将两个仓库合并为单一仓库，确保所有内容统一纳管。

## What Changes

- 将 `latex/` 从 submodule 转换为普通目录，其内容直接纳入外层仓库版本控制
- 移除外层仓库中 `latex` 的 submodule 注册（`.gitmodules` 及 index 中的 160000 条目）
- 删除 `latex/.git` 目录，解除内层独立仓库
- 将 `latex/` 内部仓库的历史提交记录保留为参考（通过 `git log` 导出文本存档），但不做历史合并（outer 仓库历史保持线性）
- **BREAKING**: 外层仓库的 `latex` 条目从 commit 指针变为实际文件树，clone 后不再需要 `--recursive`

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无 — 此变更为纯仓库结构重构，不涉及任何代码行为变化）

> 本 change 在 `.openspec.yaml` 中设置 `skip_specs: true`。

## Impact

- **Git 历史**：外层仓库历史不受影响；`latex/` 内部仓库的 5 条提交记录将导出为文本存档放在 `temp/` 下
- **工作流**：以后 `git add` / `git commit` / `git push` 统一在外层仓库操作即可
- **VSCode / LaTeX Workshop**：不受影响，编译路径不变
- **远程仓库**：合并后首次 push 会将 `latex/` 全部内容推送到 GitHub，仓库体积会增大
- **.gitmodules**：如存在则需清理
