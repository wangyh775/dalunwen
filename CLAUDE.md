# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 默认使用中文

- Python 代码默认使用 conda 环境 `quarto-env`
- 绘图输出优先使用 SVG 格式（矢量图，适合论文插图）
- 生成论文内容时无需生成章节编号

## 概述

本仓库是一个基于 Quarto book 的硕士论文项目，主题为高温 FFF 3D 打印机控制系统。仓库以文档写作为主：大多数修改集中在论文正文、图片图表、参考文献，或 Quarto / Word 导出行为上。

## 常用命令

### 渲染与预览

- `quarto render` —— 渲染整篇论文（book 模式）
- `quarto render --to html` —— 仅渲染 HTML
- `quarto render --to docx` —— 仅渲染 DOCX
- `quarto preview` —— 启动实时预览
- `quarto render docs/chapter2-system-design.qmd --to html` —— 单章独立渲染预览

输出目录：`build/`

### Python 辅助脚本

- `python scripts/docx-tools/merge_thesis.py` —— 将论文正文 DOCX 合并进学校模板
- `python scripts/docx-tools/inspect_docs.py` —— 检查 Word 文档结构

脚本基于当前工作目录（项目根）运行，需要 `Lunwen.docx` 和 `style/大论文模板.docx`。

### 依赖

- Quarto（当前版本 `1.9.36`）
- Word 后处理脚本：`pip install python-docx`

## 仓库结构

```text
dalunwen/
├── _quarto.yml              # Quarto book 主配置
├── _language.yml            # 中文本地化
├── index.qmd                # 前言（Quarto book 首页，必须在根目录）
├── references.bib           # BibTeX 参考文献库
├── docs/                    # 论文章节
│   ├── chapter1-introduction.qmd
│   ├── chapter2-system-design.qmd
│   ├── chapter7-conclusion.qmd
│   └── references.qmd       # 参考文献章节（当前注释掉）
├── fig/                     # 论文图片（按章节目录组织）
│   └── chapter2/
├── literature/              # 文献管理
│   ├── translations/        # 论文翻译 .qmd
│   ├── notes/               # 阅读笔记、选型文档
│   └── PDF/                 # 原版 PDF（.gitignore）
├── data/                    # 实验数据
│   ├── temperature/
│   └── extrusion/
├── scripts/                 # 辅助脚本
│   ├── docx-tools/          # merge_thesis.py, inspect_docs.py
│   └── quality-checks/      # check_*.py, fix_*.py
├── style/                   # Quarto 渲染样式
│   ├── template.docx        # Pandoc DOCX 参考模板
│   ├── 大论文模板.docx       # 学校官方模板
│   ├── GB-T-7714—2025.csl   # 引文格式
│   ├── docx-custom.lua      # DOCX 导出 Lua 过滤器
│   ├── remove-containers.lua
│   └── styles.css           # HTML 样式
├── temp/                    # 临时文件（.gitignore）
└── build/                   # 构建输出（.gitignore）
```

章节顺序由 `_quarto.yml` 定义，不要根据文件名推断。当前激活章节：`index`、`chapter1`、`chapter2`、`chapter7`，章节 3-6 预留。

## 架构与工作流

### 1. 写作模型

Quarto book 模式，`_quarto.yml` 定义章节顺序、输出格式、参考文献与 CSL、中文本地化。内容修改在 `docs/*.qmd`，格式/导出修改在 `_quarto.yml` 与 `style/`。

### 2. 输出工作流

1. **Quarto 原生输出** —— HTML（self-contained）+ DOCX（基于 `style/template.docx`）
2. **学校提交版** —— Quarto 渲染 DOCX → `scripts/docx-tools/merge_thesis.py` 合并进学校模板

### 3. DOCX 导出定制

DOCX 配置在 `_quarto.yml`（`reference-doc`、`filters`）。`style/docx-custom.lua` 解包单单元格表格以减少"容器表格"问题。排障文档：`docs/DOCX-FIX-GUIDE.md`、`docs/DOCX-CONTAINER-FIX.md`。

### 4. 内容按技术子系统组织

- 第 2 章：系统架构、硬件 / 软件、控制策略总览
- 第 3 章：MPC 热端温度控制（三节点热模型、EKF、NMPC）
- 第 4 章：振动抑制 / Input Shaping
- 第 5 章：基于压力传感器的挤出控制与 Pressure Advance 自动标定
- 第 6 章：整机系统集成与测试

跨章节修改需检查术语、硬件参数、实验指标的一致性。

### 5. Word 后处理脚本

- `scripts/docx-tools/inspect_docs.py` —— 检查段落样式、分节边界
- `scripts/docx-tools/merge_thesis.py` —— 基于正文起始标记插入 + 样式名称映射

修改模板路径或样式映射前，先阅读 `docs/MERGE_README.md`。

## 约束

- `.qmd` 文件和 `_quarto.yml` 是可编辑的真实来源文件
- 不要编辑 `build/` 或 `.quarto/` 中的生成文件
- 参考文献：检查 `references.bib` + `style/GB-T-7714—2025.csl` 的接线
- Word 导出：把 `_quarto.yml` + `style/docx-custom.lua` + `style/template.docx` 作为整体检查
- 图片引用路径：`docs/` 中的文件使用 `../fig/` 前缀
- 验证方式：`quarto render` + 检查生成的 `.docx`
