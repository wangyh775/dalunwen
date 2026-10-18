# 论文编译验证钩子

## 触发与检查

使用项目级Codex `Stop`事件，在一轮工作准备结束时核对论文输入的内容指纹。输入包含LaTeX源码、参考文献、样式、引用图片、SSOT及验证脚本。输入与PDF、日志均与上次通过记录一致时跳过；首次运行或输入/输出变化时执行检查。

构建入口为`scripts/quality-checks/invoke_thesis_build.ps1`，它调用标准库脚本`thesis_build_gate.py`，在`latex/`运行`latexmk -xelatex main.tex`。latexmk负责Biber和交叉引用收敛，不要求机械执行固定四遍。引用检查覆盖`latex/`内所有TeX文件；日志检查针对最后一轮`main.log`，不是中途编译的暂时缺失引用提示。

状态、锁和完整命令输出均放在`latex/build/`：

- `build_verification.json`：输入指纹、命令、验证结果和输出指纹。
- `build_verification_console.log`：引用检查和latexmk完整输出。
- `build_verification.lock`：防止多个构建入口同时编译。

构建失败、最终日志存在未解析引用、输出缺失、编译期间源文件变化或源码根目录散落产物时，不生成通过记录。Stop首次失败返回`decision: block`，要求助手修复并重新验证；若自动续跑后仍失败，展示未解决错误，避免无限续跑。钩子不能自动解决所有编译错误。

锁只协调本入口发起的编译。编辑器或其他终端直接启动编译时不受此锁协调；本项目当前编辑器自动构建为`never`，不在本次配置中更改该设置。

## 配置与启用

本机配置已写入`.codex/hooks.json`。该目录当前被项目Git忽略，配置模板另存为`docs/codex_hooks.example.json`，便于迁移；模板不能直接覆盖已有钩子，应合并Stop条目。Windows入口使用本机已验证Python路径；迁移计算机时需调整PowerShell入口的Python路径和钩子中的项目绝对路径。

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

自动检查覆盖构建、引用键、最终日志和输出位置，不检查论文逻辑、文献是否真正支持句子或图片视觉质量。这些内容仍由写作审读与相关页面检查完成。
