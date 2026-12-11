# 高温 FFF 3D 打印机控制系统设计与挤出稳定性研究

硕士学位论文项目。当前正文唯一入口为 `latex/main.tex`，采用 XeLaTeX + Biber。原 Quarto/Word 工具及样式仍保留用于历史资料，不再作为论文主构建入口。

## 快速开始

安装 TeX Live（XeLaTeX、latexmk、Biber、CTeX、Fandol、TeX Gyre）及 Python 3.12、PyYAML；PDF 审计另需 PyMuPDF。项目根目录：

```bash
python -m pip install PyYAML PyMuPDF
python scripts/quality-checks/thesis_build_gate.py --mode preview
```

输出 `latex/build/main.pdf`。正式稿在具有合法授权字体的本地环境执行 `--mode release --force`。本地不跟踪构建文件。Windows 可用 `scripts/quality-checks/invoke_thesis_build.ps1`。

## 在线协作

- [最新正式分支 PDF](https://github.com/wangyh775/dalunwen/blob/preview/main/thesis.pdf)（main 成功构建后更新）
- [Actions 构建记录](https://github.com/wangyh775/dalunwen/actions)
- [在线审阅站与快速预览（启用说明）](docs/online_review.md)
- [云端 CI 与 PR 预览说明](docs/github_thesis_ci.md)
- [仓库治理与文件跟踪规则](docs/repository_standards.md)
- [统一样式与字体](style/README.md)
- [本地构建钩子](docs/build_hook.md)
- [写作规则（统一入口）](AGENTS.md)
- [本地工作流](docs/local_workflow.md) · [远程工作流](docs/remote_workflow.md) · [跨环境交接](docs/writing_workflow.md#跨环境交接)

章节常驻 Issue 管任务，阶段性 PR 管修改；同一任务在现有 PR 迭代，不使用 OpenSpec。公开仓库不代表第三方素材可自由再分发。

## 目录

| 目录 | 用途 |
|---|---|
| latex/ | 正文、文献、入稿图、SSOT 宏 |
| style/ | 样式、字体清单、学校模板 |
| Figure/ | 正式图源与原始图 |
| data/ | 原始科研数据及 SSOT |
| scripts/ | 可复用构建、检查、科研脚本 |
| docs/ | 写作规范及研究笔记 |
| temp/、latex/build/ | 本地生成物（忽略） |

正文分六章：绪论、总体方案与机械热结构设计、电气与控制系统设计、热端建模与预测温度控制、整机性能与打印验证、总结与展望。
