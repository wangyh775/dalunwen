# CLAUDE.md

## 默认使用中文

本文件为 Claude Code（claude.ai/code）在本仓库中工作时提供指导。

- Python 代码默认使用 conda 环境 `quarto-env`
- 绘图输出优先使用 SVG 格式（矢量图，适合论文插图）
- 生成论文内容时无需生成章节编号

## 概述

本仓库是一个基于 Quarto 的硕士论文项目，主题为高温 FFF 3D 打印机控制系统。仓库的真实来源文件是一组按章节拆分的 `.qmd` 文件，这些文件会被渲染为书籍式的 HTML 和 DOCX 输出。

该仓库以文档写作为主，而不是应用程序代码库：大多数修改都会集中在论文正文、图片图表、参考文献使用方式，或者 Quarto / Word 导出行为上。

## 常用命令

### 渲染与预览

- `quarto render` —— 使用 `_quarto.yml` 渲染整篇论文
- `quarto render --to html` —— 渲染 HTML 输出
- `quarto render --to docx` —— 使用 `style/template.docx` 渲染 DOCX 输出
- `quarto preview` —— 启动实时预览，便于迭代写作
- `quarto --version` —— 检查 Quarto 是否已安装（当前仓库环境中可用版本为 `1.9.36`）

输出目录配置为 `build/`。

### Python 辅助脚本

- `python scripts/merge_thesis.py` —— 将 Quarto 生成的论文正文 DOCX 合并进学校论文模板
- `python scripts/inspect_docs.py` —— 检查 Word 文档结构、样式和分节布局

`merge_thesis.py` 默认要求当前工作目录下存在以下文件：

- `Lunwen.docx` —— Quarto / Pandoc 生成的正文文档
- `大论文模板.docx` —— 学校模板
- 输出文件：`大论文_合并版.docx`

### 依赖

- 所有渲染流程都依赖 Quarto。
- Word 后处理脚本依赖 `python-docx`：
  - `pip install python-docx`

## 仓库结构

### 论文源文件

- `index.qmd` —— 前置内容 / 前言
- `chapter1-introduction.qmd` … `chapter7-conclusion.qmd` —— 论文各章节
- `references.qmd` —— 参考文献章节占位文件
- `ref.bib` —— BibTeX 参考文献库

章节顺序统一由 `_quarto.yml` 定义；如果需要调整结构，不要只根据文件名推断章节顺序。

### Quarto 配置与样式

- `_quarto.yml` —— 主配置文件，定义项目配置、章节顺序、输出格式、参考文献、CSL、CSS 和 DOCX Lua 过滤器
- `_language.yml` —— 中文本地化配置，控制标题、交叉引用、参考文献标签、目录标签等
- `style/styles.css` —— HTML 样式文件
- `style/template.docx` —— Quarto 生成 DOCX 时使用的参考模板
- `style/docx-custom.lua` —— 用于 DOCX 导出的 Pandoc Lua 过滤器
- `style/GB-T-7714—2025.csl` —— 引文格式文件
- `style/大论文模板.docx` / `style/Cover.docx` —— 最终学校格式 Word 输出流程使用的模板 / 资源文件

### 辅助文档与脚本

- `docs/MERGE_README.md` —— DOCX 合并流程的使用说明
- `docs/DOCX-FIX-GUIDE.md`、`docs/DOCX-CONTAINER-FIX.md` —— Word 导出与容器表格问题的背景说明和排障文档
- `scripts/merge_thesis.py` —— 用于最终学校模板整合的 Python 后处理脚本
- `scripts/inspect_docs.py` —— 用于 `.docx` 结构检查 / 调试的 Python 工具脚本

### 生成产物

- `build/` —— Quarto 配置的输出目录
- `_book/`、`.quarto/` —— 生成文件 / 缓存目录；不要直接编辑
- `.history/` —— 编辑器历史文件；不是实际来源文件

## 架构与工作流

### 1. 写作模型

论文采用 Quarto book 形式编写。`_quarto.yml` 负责定义：

- 有序的章节列表
- HTML 和 DOCX 输出目标
- 参考文献与 CSL 集成方式
- 中文本地化设置
- DOCX 专属渲染行为

实际工作中，大多数内容修改发生在各章节 `.qmd` 文件中，而全局格式或导出行为的修改则集中在 `_quarto.yml` 与 `style/` 下。

### 2. 输出模型

本仓库存在两条不同的输出工作流：

1. **Quarto 原生输出**

   - 带嵌入资源的 HTML 输出（`self-contained: true`）
   - 基于 `style/template.docx` 的 DOCX 输出

2. **学校提交版 DOCX 后处理输出**

   - 先通过 Quarto / Pandoc 将论文内容渲染成 DOCX
   - 再使用 `scripts/merge_thesis.py` 将生成的正文插入学校官方论文模板文档

这个区分非常重要：Quarto 负责写作与基础导出，而 Python 合并脚本负责处理 Quarto 本身无法完全满足的学校最终格式要求。

### 3. DOCX 导出定制

DOCX 导出是本仓库最关键的定制部分之一。

`_quarto.yml` 中的 DOCX 渲染配置包括：

- `reference-doc: style/template.docx`
- 图片尺寸 / DPI 默认值
- `prefer-html: false`
- `filters: [style/docx-custom.lua]`

`style/docx-custom.lua` 的主要作用，是减少 Pandoc / Word 在导出时产生的“容器表格”问题：它会尝试解包那些只包含图片或代码块的单单元格表格。如果 DOCX 输出效果退化，优先检查这个过滤器以及参考模板。

`docs/DOCX-FIX-GUIDE.md` 和 `docs/DOCX-CONTAINER-FIX.md` 记录了这套方案背后的原因和排障思路。

### 4. 按技术主题组织内容

论文内容不是按时间顺序组织，而是按技术子系统组织：

- 第 2 章：系统级需求、硬件 / 软件架构、控制策略总览
- 第 3 章：基于 MPC 的热端温度控制，包括三节点热模型、EKF 和 NMPC
- 第 4 章：振动抑制 / Input Shaping
- 第 5 章：基于压力传感器的挤出控制与 Pressure Advance 自动标定
- 第 6 章：整机系统集成与测试

这意味着，很多跨章节修改都需要同时检查多个章节的一致性，尤其是在术语、硬件参数、时序数据、实验指标或结论性表述发生变化时。

### 5. 最终版 Word 工作流

这些 Python 脚本并不是论文“运行时”的一部分，而是最终文档装配和调试工具。

- `scripts/inspect_docs.py` 用于检查 `.docx` 的段落样式、分节边界以及可能的插入位置。
- `scripts/merge_thesis.py` 用于把生成的论文 DOCX 中的段落 / 表格复制进官方论文模板，核心机制是“基于正文起始标记插入”以及“样式名称映射”。

如果要处理最终 DOCX 格式问题，在改动模板路径、插入标记字符串或样式映射之前，先同时阅读合并脚本和对应说明文档。

## 项目级约束与建议

- 将各章节 `.qmd` 文件和 `_quarto.yml` 视为可编辑的真实来源文件。
- 不要编辑 `build/`、`_book/` 或 `.quarto/` 中的生成文件，除非任务明确要求检查生成结果。
- 如果涉及参考文献 / 引用问题，同时检查 `ref.bib` 和 `_quarto.yml` 中 `style/GB-T-7714—2025.csl` 的接线是否正确。
- 如果涉及 Word 导出问题，要把 `_quarto.yml`、`style/docx-custom.lua` 和 `style/template.docx` 作为一个整体一起检查，因为相关行为分散在这三处。
- 本仓库没有自动化测试套件。验证方式主要是执行渲染（`quarto render`），以及在 Word 工作流下打开并检查生成的 `.docx` 文件。
