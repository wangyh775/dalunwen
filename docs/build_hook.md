# 论文编译验证钩子

本文件的 Codex Stop 钩子及 PowerShell 示例仅适用于实际具备对应工具链和授权的本地环境；不是所有智能体的强制生命周期接口。仅远程 API 的智能体应核验当前提交的完整 GitHub Actions 门禁；隔离 checkout 可以运行可用的统一构建入口，但不声称验证了用户本机。见 [本地工作流](local_workflow.md) 与 [远程工作流](remote_workflow.md)。

## 触发与检查

使用项目级Codex `Stop`事件，在一轮工作准备结束时核对论文输入的内容指纹。输入包含LaTeX源码、参考文献、样式、引用图片、SSOT及验证脚本。输入与PDF、日志均与上次通过记录一致时跳过；首次运行或输入/输出变化时执行检查。

构建入口为`scripts/quality-checks/invoke_thesis_build.ps1`，它调用`thesis_build_gate.py`，依次执行：

0. 检查 Git 已跟踪忽略文件、字体登记与字面图资源；本地未跟踪图提示，CI 严格阻断。
1. `ssot_manager.py export-latex --check`：校验已启用参数模块，并只读检查当前宏与 SSOT 是否一致；忽略导出时间，不重写宏。
2. `verify_citations.py latex/`：递归检查源码目录（含 `chapters/`），排除 `build/`。只查引用键是否存在，不因候选文献未引用而阻断。
3. 在 `latex/` 运行 `latexmk -xelatex main.tex`，检查最终日志、输出及源码区散落产物。

latexmk负责Biber和交叉引用收敛，不机械执行固定四遍。日志检查针对最后一轮`main.log`，不是中途的暂时提示。入口本身使用标准库，SSOT 检查另需 PyYAML；本地环境须安装 PyYAML；Windows 包装器优先使用 -Python / THESIS_PYTHON，其次使用 PATH 中的 Python，若无 Python 则使用 uv 的 Python 3.12 + PyYAML（离线缓存需提前准备）。生成器和入口脚本的变化也会使验证缓存失效，源码区散落产物即使在缓存命中时也须检查。

状态、锁和完整命令输出均放在`latex/build/`：

- `build_verification.json`：输入指纹、命令、验证结果和输出指纹。
- `build_verification_console.log`：引用检查和latexmk完整输出。
- `build_verification.lock`：防止多个构建入口同时编译。

SSOT 校验或宏同步失败、引用缺失、构建失败、最终日志存在未解析引用、输出缺失、编译期间源文件变化或源码区散落产物时，不生成通过记录。Stop首次失败返回`decision: block`；助手只在当前任务授权范围内修复并重新验证。若属于任务外问题或纯讨论，报告问题，不擅自改数据、正文或清理文件；再次失败时报告未解决项，避免无限续跑。钩子不自动解决所有编译错误，也不扩大授权。

参数不同步时，先确认 SSOT 的更新确实应当进入正文，再在授权修改任务中显式执行 `uv run scripts/ssot_manager.py export-latex`，然后重跑构建入口。校验过程本身不导出、不格式化、不改原始数据；普通检查警告需审读，不宣称参数已获得实验验证。

锁只协调本入口发起的编译。编辑器或其他终端直接启动编译时不受此锁协调；本项目当前编辑器自动构建为`never`，不在本次配置中更改该设置。

## 配置与启用

.codex/ 配置曾在作者本机写入`.codex/hooks.json`；当前环境须独立核验是否存在和启用。该目录当前被项目Git忽略，配置模板另存为`docs/codex_hooks.example.json`，便于迁移；模板不能直接覆盖已有钩子，应合并Stop条目。Windows 入口不再绑定个人绝对 Python 路径；迁移时配置 Python 环境，钩子模板中的项目绝对路径仍需按本机调整。

官方说明：https://learn.chatgpt.com/docs/hooks

Codex要求用户审阅并信任非托管钩子。重新打开项目或恢复会话后检查钩子列表；CLI可在项目中使用`/hooks`审阅并信任该Stop钩子。没有完成信任前，配置可能被跳过，不能声称生命周期钩子已生效。项目`.codex/`层也需受信任。本次可通过手动调用测试执行逻辑，实际Stop生命周期执行需启用后观察。

## 手动验证与强制重建

在项目根目录运行：

```powershell
powershell.exe -NoProfile -File scripts/quality-checks/invoke_thesis_build.ps1
```

强制重建（内部调用latexmk的`-g`选项）：

```powershell
powershell.exe -NoProfile -File scripts/quality-checks/invoke_thesis_build.ps1 -Force
```

手动入口与钩子共用通过记录。助手需在最终答复前报告编译结果时，可先手动调用该入口；随后Stop检查会复用匹配记录，不重复编译。纯讨论且论文输入未变化时，已有通过记录可直接复用。

## 验证范围

自动检查覆盖 SSOT 数据契约、宏同步、引用键、构建、最终日志和输出位置。它不检查数据来源真实性、手写数值是否引用了正确参数、文献支持关系、论证逻辑或图片视觉质量。图源是否重新导出也不由本入口证明，这些仍需内容审读与相关页面检查。

## 跨平台与字体模式

项目根目录执行 `python scripts/quality-checks/thesis_build_gate.py --mode preview`；正式交付 `--mode release --force`。PowerShell 对应 `-Mode release -Force`。两者默认 preview，与 CI 使用相同入口。构建锁内写入 `latex/build/font-mode.tex`，模式切换强制重编；样式文件、字体清单、跟踪规则参与指纹，缓存命中前仍检查索引。`repository-check.json` 保存检查记录；严格检查使用 `--require-tracked-assets`。
