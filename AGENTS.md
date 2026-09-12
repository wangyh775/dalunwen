# AGENTS.md

## 1. 核心工作规则 (Core Rules)

- **语言**：默认使用中文。
- **工具链**：Python 使用 `uv` 管理环境。优先检查并使用现有的 Skill 或 MCP 工具，避免重复造轮子。
- **🚨 核心禁忌 - LaTeX 编辑**：**禁止使用 `patch` 或 `write_file` 直接编辑 `.tex` 文件**（会损坏反斜杠）。**必须**使用 Python 的 binary 模式（`rb`/`wb`）读写文件。
- **🚨 核心禁忌 - 根目录零污染**：**严禁在项目根目录下直接新建任何 Python 脚本、临时文件或数据**。所有辅助/绘图/处理脚本必须统一存放在 `scripts/` 目录下（或其子目录下）。
- **🚨 核心禁忌 - scripts/ 只放可复用工具**：`scripts/` **仅用于存放可复用的通用工具脚本**（如矢量图导出器、引用核对工具、docx 合并/检查工具等，可被多个章节或多次任务复用）。**一次性脚本**（写完即弃、内容已沉淀进 `.tex` 的写作脚本、单次补丁脚本、`fix_*`/`write_*`/`polish_*`/`merge_*`/`expand_*` 等已应用完即作废的脚本）**禁止长期留在 `scripts/` 根目录**，执行完毕后必须立即移入 `temp/scripts_archive/` 归档（可回滚、可随时清空），避免可复用工具被一次性脚本淹没。
- **🚨 核心禁忌 - 资源与数据防污染**：`data/` 目录为**绝对只读资源**（原始实验与测量数据严禁篡改）。`latex/fig/` 严禁手工随意丢入散乱文件，所有新增或更新的图表**必须通过 `scripts/` 下的绘图脚本或 `Figure/` 矢量源文件自动化导出流程生成写入**，保证每张图有源可查、可重复生成。
- **📷 矢量图源文件编辑备份规则**：在对 `Figure/` 目录下的矢量图源文件（如 `.drawio`, `.svg`）进行二次编辑或修改前，智能体**必须先将其复制一份至 `Figure/bak/` 目录下，并加上版本/时间戳后缀重命名进行备份**（如 `Figure/bak/文件名_bak_v1.drawio`），便于版本比对与回滚。
- **🛡️ Git 版本安全管理**：在对论文正文、结构或配置进行大块调整/重构前，智能体**必须先检查 `git status` 并进行提交暂存（Commit）备份**，确保所有修改均可回滚、有迹可循。
- **编译验证**：每次修改 `.tex` 后，必须在 `latex/` 目录下执行编译验证，确认 `main.log` 无报错后再交付。涉及文献引用修改、大结构重构或最终产物交付时，必须执行完整的四次编译链。
- **禁止直接修改生成文件**：不得编辑 `.pdf`, `.aux`, `.log` 等中间编译产物。

## 2. 项目概述与结构

高温 FFF 3D 打印机控制系统硕士论文（XeLaTeX + ctexbook）。主要在 `latex/` 目录下工作。

- **`latex/main.tex`**：主文档，负责格式、宏包、章节引入。
- **`latex/chapters/*.tex`**：各章节正文（新建章节需在主文档 `\input` 注册）。
- **`latex/fig/<chapter>/`**：论文最终引用的图片资源存放区（严禁手工散乱存放，仅由脚本/自动化工具生成导入）。引用路径相对于 `latex/`（例：`fig/chapterX/name.pdf` 或 `.png`）。
- **`data/`**：实验数据与测量原始数据（**绝对只读**）。
- **`docs/`**：项目设计文档、背景资料及规范 SoT（如 `docs/figure_standards.md`）。
- **`scripts/`**：**可复用** Python 辅助/绘图/数据处理脚本的唯一合法存放路径。仅放通用工具（如 `build_5layer_xml.py` 五层架构图生成、`export_drawio_playwright.py` drawio 导出、`inspect_drawio.py` drawio 检查、`verify_citations.py` 引用核对、`docx-tools/` Word 合并与检查、`quality-checks/` 质量检查）。一次性脚本归档至 `temp/scripts_archive/`。
- **`temp/scripts_archive/`**：一次性脚本（已应用完即作废的 `fix_*`/`write_*`/`polish_*`/`merge_*`/`expand_*` 等）的归档目录，可随时清空。
- **`Figure/`**：矢量图源文件存放处（如 `.drawio`, `.svg`）。二次编辑前必须在 `Figure/bak/` 备份。
- **`Figure/bak/`**：矢量图源文件历史备份目录。
- **`temp/`**：临时文件存放处，可随时清空。

## 3. 常用命令

**所有编译命令在 `latex/` 目录下执行（编译产物统一自动归档至 `latex/build/`，保持源码区干净）：**

```bash
# 完整编译 (推荐，通过 latexmkrc 自动处理 biber、交叉引用与产物归档)
latexmk -xelatex main.tex

# 产物清理
latexmk -c             # 清理 build/ 下中间产物（保留 build/main.pdf）
latexmk -C             # 清理 build/ 下全部生成物（含 PDF）

# 语法快速检查 (不建议裸跑，如需单次测试请显式带 -output-directory=build)
xelatex -interaction=nonstopmode -output-directory=build main.tex
```

## 4. 命名与清理规范

- **文件/目录**：小写英文+下划线/连字符（例 `fix_errors.py`, `chapter2.tex`）。
- **图片**：描述性英文名（例 `chapter2-architecture.png`）。
- **参数管理**：禁止硬编码配置和模型参数，应使用外部配置文件管理。
- **脚本归属判定**：新建脚本前先判断属性——能在多个章节/多次任务中复用 → 放 `scripts/`（或其子目录）；只服务于当前一次性改写/补丁任务 → 用完立即移入 `temp/scripts_archive/`，不得留在 `scripts/` 根目录。
- **清理**：`temp/`（含 `temp/scripts_archive/`）可随时清空；`latex/` 下的 `.aux`, `.log`, `.bcf` 等编译产物可安全删除。

## 5. 学术绘图规范 (SCI 标准)

详见独立学术绘图规范单一事实源：[`docs/figure_standards.md`](docs/figure_standards.md)。

- **核心原则**：所有数据图表必须遵循 SoT 中的 `PUB_STYLE`、统一学术字体（Times New Roman + SimSun）及双格式（PDF 矢量 + PNG 高清预览）输出。
- **字号红线**：**严禁**在 `set_title`/`xlabel`/`text` 等绘图函数中硬编码字号，必须通过全局样式或配置统一管理。
- **无图兜底**：用户未提供图片时，默认使用 LaTeX 代码绘制并插入（供用户后续核验与重绘）。
- **绘图溯源**：实验数据图必须以 `data/` 为输入，绘图脚本按生命周期规范归入 `scripts/` 或 `temp/scripts_archive/`。
