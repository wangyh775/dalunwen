# 本地论文工作流

本文件适用于能访问用户真实 Git 工作区的智能体。学术写作、SSOT、绘图、参考文献和任务管理仍以 [AGENTS.md](../AGENTS.md) 及 [写作流程](writing_workflow.md) 为准。具有临时云端 checkout 并不意味着能访问用户电脑；仅 API 或隔离 checkout 参考 [远程工作流](remote_workflow.md)。

## 1. 开始任务与保护现场

- 纯讨论、审查默认只读；确认执行后先核查仓库根目录、当前分支、工作区、暂存区、远端跟踪状态及相关常驻 Issue / 开放 PR。
- 先读取已存在的修改与用户确认的写作决定，避免覆盖未提交内容。存在无关修改时保持原样，按路径隔离本任务；冲突无法安全解决时报告具体阻塞，不自动 stash、reset、clean、强推或跨分支覆盖。
- 有网络时 fetch 后比较本地和远端提交，检查同一任务是否已有 PR。若远端领先且工作区允许，按快进方式同步；若发生分叉、合并冲突或本地脏工作区阻碍切换，先保留现状，明确报告，不擅自重写历史。仅离线时可按用户授权继续本地修改，但无法核验最新远端或发布预览，不创建重复 PR。

示例命令（先确认所在项目及任务分支）：

```bash
git status --short --branch
git diff --stat
git diff --cached --stat
git fetch origin
git branch -vv
```

新阶段且本地状态允许时，从最新 main 创建独立任务分支；已有阶段 PR 则复用其分支。示例分支名 `thesis/ch04-model-revision`。不直接推送 main。

## 2. 本地修改与编译

- 本地高频微调可以先编辑、编译、看 PDF，不要求每一次文字变化都提交和推送。需要云端协作、形成审阅版本或阶段性交付时，再按授权提交本轮相关文件、推送并创建或更新 Draft PR。
- 正常交付使用项目统一构建入口；在 Windows 可用 PowerShell 包装器，其他环境可用 Python 入口。实际具备 Codex Stop 钩子、完成信任并确认生效时才使用钩子；否则手动运行。参见 [构建钩子](build_hook.md)。
- 日常预览默认 preview；正式交付由具有授权字体及依赖的本地环境使用 release。不得用 preview 字体伪装为正式定稿。查看实际相关页面；构建成功不等于学术审阅完成。
- 矢量图原件编辑前在本地忽略的备份目录保留版本；保护原始实验数据，不提交缓存、商业字体或私人路径。

```bash
python scripts/quality-checks/thesis_build_gate.py --mode preview --require-tracked-assets
```

在 Windows 也可运行：

```powershell
powershell.exe -NoProfile -File scripts/quality-checks/invoke_thesis_build.ps1 -Mode preview
```

提交前仅暂存本轮入稿源文件和必要资源，检查暂存差异及完整构建；不使用无审查的全量暂存。编译工具不可用时说明缺项；已推送提交可以使用云端完整 CI 作为对应构建证据，不得假称本地编译通过。

## 3. Zotero 与交接

Zotero 为参考文献库单一来源。本地由用户确认导入并导出 `latex/references.bib`，保持引用键稳定。导出前同步对应任务分支，审查差异与附件路径、私密笔记等公开风险。AI 不擅自修改自动导出的 bib，不创建第二套正式文献库。

需要切换到远程时，按 [跨环境交接](writing_workflow.md#跨环境交接) 保存本轮修改及验证信息。已授权发布的文件提交至同一任务分支；未提交或未推送修改只能留在本机，明确记录“尚未交接”。之后从远程回到本地，重新检查脏工作区、分支和提交，安全同步再继续。不同智能体聊天记录不视为已经共享。
