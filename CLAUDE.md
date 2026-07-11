# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 默认使用中文

- Python 代码默认使用 conda 环境 `quarto-env`
- Python 辅助脚本基于项目根目录运行
- 涉及 LaTeX 文件编辑时，使用 Python binary 模式（`rb`/`wb`）读写，避免反斜杠被转义损坏
- 绘图输出优先使用 PDF + PNG 格式（PDF 矢量图适合 LaTeX 插图）

## 概述

本仓库是一个基于 LaTeX 的硕士论文项目，主题为高温 FFF 3D 打印机控制系统。仓库以文档写作为主：大多数修改集中在 `latex/` 目录下的 `.tex` 正文、图片图表、参考文献，以及编译构建行为上。

## 常用命令

### 编译论文

所有编译命令在 `latex/` 目录下执行：

```bash
# 完整编译（推荐）
latexmk -xelatex main.tex

# 分步编译
xelatex main.tex
biber main
xelatex main.tex
xelatex main.tex
```

输出目录：`latex/`（生成 `main.pdf`）

### Python 辅助脚本

- `python latex/fix_errors.py` —— 修复 LaTeX 常见编译错误

### 依赖

- TeX Live 2025（含 `xelatex`、`biber`、`latexmk`）
- 中文字体由 `ctex` 宏包自动配置
- Python 绘图：`pip install matplotlib numpy pandas`

## 仓库结构

```text
dalunwen/
├── latex/                   # LaTeX 论文主目录（当前活跃工作目录）
│   ├── main.tex             # 主文档（XeLaTeX + ctexbook）
│   ├── references.bib       # BibTeX 参考文献库
│   ├── fix_errors.py        # LaTeX 错误修复脚本
│   ├── main.pdf             # 编译生成的 PDF
│   ├── chapters/            # 论文章节（\input 引入）
│   │   ├── chapter1.tex     # 绪论
│   │   ├── chapter2.tex     # 系统设计
│   │   ├── chapter3.tex     # MPC 温度控制
│   │   ├── chapter4.tex     # 挤出实验
│   │   ├── chapter5.tex     # 系统集成
│   │   ├── chapter6.tex     # 总结与展望
│   │   ├── appendix.tex     # 附录
│   │   ├── publications.tex # 发表论文
│   │   └── acknowledgments.tex  # 致谢
│   ├── fig/                 # 论文图片（按章节目录组织）
│   │   └── chapter2/
│   └── .git/
├── literature/              # 文献管理
│   ├── translations/        # 论文翻译 .qmd
│   ├── notes/               # 阅读笔记、选型文档
│   └── PDF/                 # 原版 PDF（.gitignore）
├── data/                    # 实验数据
│   ├── temperature/
│   └── extrusion/
├── scripts/                 # 辅助脚本
├── temp/                    # 临时文件（.gitignore）
└── build/                   # 废弃
```

章节顺序由 `latex/main.tex` 中的 `\input` 顺序定义。
当前章节顺序：绪论(1) → 系统设计(2) → MPC温度控制(3) → 挤出实验(4) → 系统集成(5) → 总结(6) → 附录 → 发表论文 → 致谢。

## 工作流程

### 写作模型

XeLaTeX + `ctexbook` 文档类。内容修改在 `latex/chapters/*.tex`，格式修改在 `latex/main.tex` 导言区。

### 编译工作流

编辑 `.tex` → `latexmk -xelatex main.tex`（在 `latex/` 下）→ 检查 `main.log` → 查看 `main.pdf`

### LaTeX 文件编辑注意事项

- **不要用 `patch` 或 `write_file` 直接编辑 `.tex` 文件**——会损坏反斜杠。用 Python `rb`/`wb` 模式读写
- 编译错误在 `main.log` 中查找 `LaTeX Error` 或 `!`

## 命名规范

- **Python 脚本**：小写英文 + 下划线（`fix_errors.py`）
- **LaTeX 章节文件**：`chapterN.tex`
- **图片**：描述性英文名称（`corexy.png`）
- **参考文献**：`latex/references.bib` 中使用 BibTeX 格式

## 学术绘图规范

所有 Python 绘图脚本遵循 SCI 标准：

- 输出 PDF + PNG 格式（PDF 矢量图用于 LaTeX 插入）
- 全局样式通过 `plt.rcParams.update()` 管理，禁止硬编码字号
- 纯白背景、无网格线、坐标轴加粗边框
- 区分度高颜色方案 + 标记，确保黑白打印可辨识
- 字体：Times New Roman，字号 ≥ 8 pt

## 反模式

- **禁止用 patch/write_file 编辑 .tex 文件**
- 禁止硬编码参数和绘图字号
- 章节文件统一放在 `latex/chapters/`，不在别处创建
- 不编辑编译生成的 `.pdf`、`.aux`、`.log` 等文件

## 约束

- `latex/main.tex` + `latex/chapters/*.tex` 是真实来源
- 图片路径：`fig/chapterX/filename`（相对于 `latex/` 目录）
- 验证方式：`latexmk -xelatex main.tex` + 检查 `main.log`
- 添加新章节：在 `latex/chapters/` 下新建 `.tex`，并在 `main.tex` 中添加对应 `\input`
