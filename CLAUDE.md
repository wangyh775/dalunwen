# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 默认使用中文

- Python 代码默认使用 conda 环境 `quarto-env`
- 绘图输出优先使用 SVG 格式（矢量图，适合论文插图）
- 生成论文内容时无需生成章节编号
- 所有数学公式使用 Markdown 标准格式：行内公式用 `$...$`，独立公式块用 `$$...$$`。禁止使用 LaTeX 的 `\(` `\)` 或 `\[` `\]` 格式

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

DOCX 配置在 `_quarto.yml`（`reference-doc`、`filters`）。`style/docx-custom.lua` 解包单单元格表格以减少"容器表格"问题。排障文档：`docs/guides/DOCX-FIX-GUIDE.md`、`docs/guides/DOCX-CONTAINER-FIX.md`。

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

修改模板路径或样式映射前，先阅读 `docs/guides/MERGE_README.md`。

## 工作流程规则

- **优先检查可用技能**：在开始任何用户交付的工作之前，必须先检查是否有可用的、合适的技能（Skill）或 MCP 工具。如果存在与任务相关的技能或 MCP，应优先使用它们完成任务，而非手动实现

## 命名规范

- **Python 脚本/目录**：小写英文 + 下划线（`my_script/`、`check_*.py`）
- **QMD 文档**：中划线分隔的英文（`chapter2-system-design.qmd`）
- **文献翻译**：`作者_年份_中文简称_论文翻译.qmd`
- **图片**：中文或英文描述性名称均可
- **测试文件**：`test_功能描述.py`

## 新文件添加指南

| 用户说 | 放在哪里 | 命名规则 |
|--------|----------|----------|
| "写一篇新章节/论文" | `docs/` | 中划线分隔英文 |
| "翻译一篇文献" | `literature/translations/` | `作者_年份_中文简称_论文翻译.qmd` |
| "加一张重要图片" | `fig/` + 对应章节目录 | 描述性名称 |
| "加重要实验数据" | `data/` + 对应子目录 | 描述性命名 |
| "加一个辅助脚本" | `scripts/` + 对应子目录 | 描述性名称 |
| "加一个质量检查" | `scripts/quality-checks/` | `check_*.py` 或 `fix_*.py` |
| "加一个 DOCX 工具" | `scripts/docx-tools/` | 描述性名称 |
| "加一篇阅读笔记" | `literature/notes/` | 描述性名称 |
| "临时调试文件" | `temp/` | 任意，可随时清理 |

## 输出目录规则

- Quarto 输出：`build/`
- 脚本输出：`build/scripts/`（若有）
- 临时文件：`temp/`

## 清理规则

- `temp/` 可随时清空
- `build/` 可随时重新生成
- `fig/` 需谨慎，存放重要论文图片资源
- `data/` 需谨慎，存放重要实验数据，由用户手动管理

## 参数外部化

模型参数、实验配置等用外部配置文件管理，不硬编码在脚本中。

## 学术绘图规范

所有 Python 脚本生成的图表必须遵循 SCI 学术出版标准：

- **输出格式**：所有图表必须同时输出 SVG 和 PNG 两种格式。SVG 用于论文排版（无损缩放），PNG 用于预览和嵌入（≥ 300 DPI）。`save_fig` 函数应自动遍历两种格式输出，调用时路径仍以 `.png` 结尾，函数内部自动替换扩展名
- **全局样式定义**：所有绘图样式（字体、字号、线宽等）必须通过 `plt.rcParams.update()` 或脚本顶部的 `PUB_STYLE` 字典统一定义，禁止在 `set_title()`、`set_xlabel()`、`set_ylabel()`、`legend()`、`tick_params()` 等调用中硬编码 `fontsize` 参数。需要与全局样式有差异的特殊位置（如注释文本框 `ax.text`）才允许显式指定字号
- **suptitle 字号**：使用 `fontsize=plt.rcParams['axes.titlesize'] + 1` 与全局联动，禁止硬编码
- **分辨率**：矢量图为主，默认输出 SVG 格式（无损缩放、适合论文排版），`savefig()` 统一使用 `.svg` 扩展名；仅在需要嵌入 PNG 的特殊场景（如幻灯片、网页缩略图）时才输出 PNG（≥ 300 DPI）
- **背景**：纯白背景，去除图表区浅色阴影、灰色底色和网格线
- **坐标轴边框**：加粗（linewidth ≥ 1.5），四边完整显示
- **线条与标记**：使用区分度高的颜色方案与不同标记（Markers），确保黑白打印时可辨识
- **字体**：统一使用英文学术字体（Times New Roman 或 Arial），字号 ≥ 8 pt
- **图例**：确保缩小至双栏排版（约 3.5 英寸宽）时依然清晰可读，避免图例遮挡数据
- **matplotlib 参考配置**：

```python
import matplotlib.pyplot as plt

PUB_STYLE = {
    'font.family': 'sans-serif',
    'font.sans-serif': ['Arial', 'Helvetica', 'SimHei'],
    'font.size': 11,
    'axes.labelsize': 12,
    'axes.titlesize': 13,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'legend.fontsize': 10,
    'figure.dpi': 150,
    'savefig.dpi': 300,
    'axes.linewidth': 1.0,
    'xtick.major.width': 0.8,
    'ytick.major.width': 0.8,
    'xtick.minor.width': 0.5,
    'ytick.minor.width': 0.5,
    'lines.linewidth': 1.2,
    'lines.markersize': 5,
    'mathtext.default': 'regular',
}

def save_fig(fig, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    base, _ = os.path.splitext(path)
    for fmt in ('png', 'svg'):
        out = f'{base}.{fmt}'
        fig.savefig(out, format=fmt, bbox_inches='tight')
        print(f'  Saved: {out}')
    plt.close(fig)
```

## 反模式（Anti-Patterns）

- **禁止 LaTeX 公式定界符**：禁止使用 `\(` `\)` 或 `\[` `\]` 格式的公式，统一使用 `$...$`（行内）和 `$$...$$`（独立块）
- **禁止硬编码参数**：模型参数、实验配置等必须通过外部配置文件加载
- **禁止硬编码绘图字号**：禁止在 `set_title(fontsize=...)`、`set_xlabel(fontsize=...)`、`legend(fontsize=...)` 等调用中硬编码字号，必须通过全局 `PUB_STYLE` / `plt.rcParams` 统一管理
- **禁止在 docs/ 放 Python 脚本**：docs/ 仅用于 QMD 文档
- **禁止在 fig/ 放临时图片**：临时图片放 temp/ 或 build/
- **禁止在 data/ 放临时/脚本输出数据**：data/ 仅存重要实验数据，由用户手动管理
- **禁止在 build/ 放源文件**：build/ 仅用于生成输出

## 约束

- `.qmd` 文件和 `_quarto.yml` 是可编辑的真实来源文件
- 不要编辑 `build/` 或 `.quarto/` 中的生成文件
- 参考文献：检查 `references.bib` + `style/GB-T-7714—2025.csl` 的接线
- Word 导出：把 `_quarto.yml` + `style/docx-custom.lua` + `style/template.docx` 作为整体检查
- 图片引用路径：`docs/` 中的文件使用 `../fig/` 前缀
- 验证方式：`quarto render` + 检查生成的 `.docx`
