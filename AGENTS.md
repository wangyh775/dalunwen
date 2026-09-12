# AGENTS.md

## 1. 核心工作规则 (Core Rules)

- **语言**：默认使用中文。
- **工具链**：Python 使用 `uv` 管理环境。优先检查并使用现有的 Skill 或 MCP 工具，避免重复造轮子。
- **🚨 核心禁忌 - LaTeX 编辑**：**禁止使用 `patch` 或 `write_file` 直接编辑 `.tex` 文件**（会损坏反斜杠）。**必须**使用 Python 的 binary 模式（`rb`/`wb`）读写文件。
- **🚨 核心禁忌 - 根目录零污染**：**严禁在项目根目录下直接新建任何 Python 脚本、临时文件或数据**。所有辅助/绘图/处理脚本必须统一存放在 `scripts/` 目录下（或其子目录下）。
- **🚨 核心禁忌 - scripts/ 只放可复用工具**：`scripts/` **仅用于存放可复用的通用工具脚本**（如矢量图导出器、引用核对工具、docx 合并/检查工具等，可被多个章节或多次任务复用）。**一次性脚本**（写完即弃、内容已沉淀进 `.tex` 的写作脚本、单次补丁脚本、`fix_*`/`write_*`/`polish_*`/`merge_*`/`expand_*` 等已应用完即作废的脚本）**禁止长期留在 `scripts/` 根目录**，执行完毕后必须立即移入 `temp/scripts_archive/` 归档（可回滚、可随时清空），避免可复用工具被一次性脚本淹没。
- **🚨 核心禁忌 - 编译产物隔离与严禁裸跑**：**严禁在 `latex/` 根目录下裸跑无输出目录重定向的编译器**（严禁直接执行 `xelatex main.tex` 或 `biber main`）。所有编译必须且只能通过 `latexmk -xelatex main.tex` 触发（由 `latex/latexmkrc` 统一将中间产物与 PDF 导向 `latex/build/`）。若需排查单步语法错误，**必须显式带上 `-output-directory=build`**。`latex/` 源码根目录仅允许存放 `.tex`、`.bib`、`latexmkrc` 及必要样式文件，**严禁散落任何 `.aux`、`.log`、`.bcf`、`.bbl`、`.fls`、`.xdv` 或根目录 `main.pdf`**，任务交付前必须自检确认源码区纯净。
- **🚨 核心禁忌 - 资源与数据防污染**：`data/` 目录为**绝对只读资源**（原始实验与测量数据严禁篡改）。`latex/fig/` 严禁手工随意丢入散乱文件，所有新增或更新的图表**必须通过 `scripts/` 下的绘图脚本或 `Figure/` 矢量源文件自动化导出流程生成写入**，保证每张图有源可查、可重复生成。
- **树形 SSOT 参数管理**：论文所有核心工程/算法/实验参数统一由 `data/ssot/` 树形管理，严禁在正文或绘图脚本中随意硬编码分散数据。增删改查及 LaTeX 宏导出统一通过 `scripts/ssot_manager.py` 执行，修改后需执行 `python scripts/ssot_manager.py validate` 确保数据合规。
- **🚨 核心禁忌 - 参考文献规范化**：
  1. **严禁在正文中手写纯文本序号**（如手打 `[1]` 或 `[1-3]`），所有引用必须使用 LaTeX 引用宏命令动态生成。
  2. **严禁孤立分立多重引用**（如连续写 `\cite{a}\cite{b}\cite{c}`），必须写为 `\cite{a,b,c}` 由宏包自动压缩为 `[1-3]`。
  3. **严格遵循 GB/T 7714-2015 官方标准**：必须基于 TeX Live 内置官方 `biblatex-gb7714-2015` 宏包，禁止私自引入非标或外源开发的 `.bbx`/`.cbx` 样式文件。
- **📷 矢量图源文件编辑备份规则**：在对 `Figure/` 目录下的矢量图源文件（如 `.drawio`, `.svg`）进行二次编辑或修改前，智能体**必须先将其复制一份至 `Figure/bak/` 目录下，并加上版本/时间戳后缀重命名进行备份**（如 `Figure/bak/文件名_bak_v1.drawio`），便于版本比对与回滚。
- **🛡️ Git 版本安全管理**：在对论文正文、结构或配置进行大块调整/重构前，智能体**必须先检查 `git status` 并进行提交暂存（Commit）备份**，确保所有修改均可回滚、有迹可循。
- **编译验证**：每次修改 `.tex` 后，必须在 `latex/` 目录下执行编译验证，确认 `main.log` 无报错后再交付。涉及文献引用修改、大结构重构或最终产物交付时，必须执行完整的四次编译链。
- **禁止直接修改生成文件**：不得编辑 `.pdf`, `.aux`, `.log` 等中间编译产物。

## 2. 项目概述与结构

高温 FFF 3D 打印机控制系统硕士论文（XeLaTeX + ctexbook）。主要在 `latex/` 目录下工作。

- **`latex/main.tex`**：主文档，负责格式、宏包、章节引入。
- **`latex/ssot_defs.tex`**：由 `scripts/ssot_manager.py` 自动生成的论文参数宏定义（**严禁手工编辑**）。
- **`latex/build/`**：**所有 LaTeX 编译中间产物与成品的唯一合法输出路径**（受 `.gitignore` 保护不入库）。包含中间过程文件（`.aux`、`.log`、`.bcf` 等）及最终成稿 `build/main.pdf`。可随时通过 `latexmk -c`（保留 PDF）或 `latexmk -C`（完全重置）安全清理。
- **`latex/chapters/*.tex`**：各章节正文（新建章节需在主文档 `\input` 注册）。
- **`latex/fig/<chapter>/`**：论文最终引用的图片资源存放区（严禁手工散乱存放，仅由脚本/自动化工具生成导入）。引用路径相对于 `latex/`（例：`fig/chapterX/name.pdf` 或 `.png`）。
- **`data/ssot.yaml`**：树形 SSOT 挂载清单 (Manifest) 与版本总索引。
- **`data/ssot/`**：树形 SSOT 数据树（含 `meta.yaml` 变更履历、领域子目录与 `_archive/` 归档区）。
- **`data/`**：实验数据与测量原始数据（**绝对只读**）。
- **`docs/`**：项目设计文档、背景资料及规范 SoT（如 `docs/figure_standards.md`、`docs/ssot_design.md`）。
- **`scripts/`**：**可复用** Python 辅助/绘图/数据处理脚本的唯一合法存放路径。仅放通用工具（如 `ssot_manager.py` SSOT树形管理、`build_5layer_xml.py` 五层架构图生成、`export_drawio_playwright.py` drawio 导出、`inspect_drawio.py` drawio 检查、`verify_citations.py` 引用核对、`docx-tools/` Word 合并与检查、`quality-checks/` 质量检查）。一次性脚本归档至 `temp/scripts_archive/`。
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
latexmk -c             # 轻量清理：清除 build/ 下中间产物（保留 build/main.pdf）
latexmk -C             # 彻底清理：清除 build/ 下全部生成物（含 PDF）

# 语法快速检查 (不建议裸跑，如需单次测试请显式带 -output-directory=build)
xelatex -interaction=nonstopmode -output-directory=build main.tex

# Windows 编译挂起与文件锁自愈 (如遇 Device or resource busy 或反复报 bcf-SAVE-ERROR)
taskkill //IM xelatex.exe //F 2>/dev/null
taskkill //IM biber.exe //F 2>/dev/null
latexmk -C && latexmk -xelatex main.tex

# SSOT 参数管理与联动导出 (在项目根目录执行)
python scripts/ssot_manager.py list          # 查看模块挂载树
python scripts/ssot_manager.py validate      # 全树数据契约与量纲体检
python scripts/ssot_manager.py format        # 规范化美化排版
python scripts/ssot_manager.py export-latex  # 导出 latex/ssot_defs.tex 宏
```

## 4. 命名与清理规范

- **文件/目录**：小写英文+下划线/连字符（例 `fix_errors.py`, `chapter2.tex`）。
- **图片**：描述性英文名（例 `chapter2-architecture.png`）。
- **参数管理**：禁止硬编码配置和模型参数，应使用外部配置文件管理。
- **脚本归属判定**：新建脚本前先判断属性——能在多个章节/多次任务中复用 → 放 `scripts/`（或其子目录）；只服务于当前一次性改写/补丁任务 → 用完立即移入 `temp/scripts_archive/`，不得留在 `scripts/` 根目录。
- **清理**：`temp/`（含 `temp/scripts_archive/`）可随时清空；`latex/build/` 下的中间产物可通过 `latexmk -c`/`latexmk -C` 安全删除。
- **编辑器一致性守则**：`.vscode/settings.json` 中的 `"latex-workshop.latex.outDir"` 必须锁定为 `"%DIR%/build"`，自动构建必须维持 `"onSave"`，严禁改为 `"onFileChange"`，以防外部写文件引发并发构建风暴与文件锁死。
- **交付前工作区干净度自检**：在交付任务或提交代码前，执行以下命令预期输出必须为空：
  ```bash
  ls latex/*.aux latex/*.log latex/*.bcf latex/*.fls latex/*.xdv latex/main.pdf 2>/dev/null
  ```

## 5. 学术绘图规范 (SCI 标准)

详见独立学术绘图规范单一事实源：[`docs/figure_standards.md`](docs/figure_standards.md)。

- **核心原则**：所有数据图表必须遵循 SoT 中的 `PUB_STYLE`、统一学术字体（Times New Roman + SimSun）及双格式（PDF 矢量 + PNG 高清预览）输出。
- **字号红线**：**严禁**在 `set_title`/`xlabel`/`text` 等绘图函数中硬编码字号，必须通过全局样式或配置统一管理。
- **无图兜底**：用户未提供图片时，默认使用 LaTeX 代码绘制并插入（供用户后续核验与重绘）。
- **绘图溯源**：实验数据图必须以 `data/` 为输入，绘图脚本按生命周期规范归入 `scripts/` 或 `temp/scripts_archive/`。

## 6. 参考文献规范 (GB/T 7714-2015 顺序编码制)

### 6.1 宏包与底层配置
- **标准版本**：统一采用 TeX Live 内置官方权威宏包 `biblatex-gb7714-2015`（顺序编码制）。
- **编译后端**：必须配置 `backend=biber`，禁止使用老旧的 `bibtex` 后端。
- **main.tex 声明模板**：
  ```latex
  \usepackage[backend=biber,style=gb7714-2015,gbpub=false,gbnamefmt=lowercase]{biblatex}
  \addbibresource{references.bib}
  ```

### 6.2 正文引用语法与语境规则（严格区分“上标”与“平排”）
在中文工科学位论文中，引用在句中承担的角色不同，排版形式必须严格区分：

| 引用场景 | 句中作用 | 对应 LaTeX 命令 | 渲染效果示例 | 说明与典型句式 |
| :--- | :--- | :--- | :--- | :--- |
| **观点/出处引用** | 句末或词尾引文注记 | `\cite{key}` | ……广泛应用$^{[1]}$。 | 置于句末标点前或所指名词右上角。 |
| **主语/宾语句子成分** | 文献作为句子主干 | `\parencite{key}` | 文献[1]提出…… | **严禁**使用上标引起语法断裂。 |
| **作者-序号复合引用** | 带作者姓名的述评 | `某某等\parencite{key}` | 李超凡等[14]开发了…… | 句中已提作者名，后接平排序号。 |
| **连续多文献引用** | 集中综述/佐证 | `\cite{a,b,c}` | ……相关研究$^{[1-3]}$。 | **必须在单对花括号内用逗号分隔**，自动压缩。 |

#### ❌ 典型反面示例（严格禁止）
- **错误**：`Skrzypczak等人\cite{xxx}基于RAMPS开源主板……`（若 `\cite` 为上标，渲染为“Skrzypczak等人$^{[6]}$基于……”，语病且上标脱节）
  **修正**：`Skrzypczak等\parencite{xxx}基于RAMPS开源主板……` $\rightarrow$ “Skrzypczak等[6]基于RAMPS开源主板……”
- **错误**：`与文献\cite{a}、\cite{b}相互印证`
  **修正**：`与文献\parencite{a,b}相互印证` $\rightarrow$ “与文献[4, 5]相互印证”

### 6.3 文献库 (`references.bib`) 录入标准
1. **语言标签强制要求 (`langid`)**：
   - 中文文献**必须**显式添加 `langid = {chinese}`，否则其作者超过3人时文后列表会错误输出为“et al.”而非“等”！
   - 英文文献统一添加 `langid = {english}`。
2. **文献类型标识符正确性**：
   - 期刊论文：`@article`（渲染为 `[J]` 或 `[J/OL]`）
   - 学位论文：`@thesis` / `@phdthesis` / `@mastersthesis`（渲染为 `[D]`）
   - 专著/书籍：`@book`（渲染为 `[M]`）
   - 会议论文：`@inproceedings`（渲染为 `[C]`）
   - 专利：`@patent`（渲染为 `[P]`）
   - 标准：`@standard`（渲染为 `[S]`）
   - 严禁对正规学术出版物滥用 `@misc`；在线报告/未刊稿需提供完整的 `urldate`。
3. **作者名录入格式**：
   - 英文：`Family, Given`（姓在前名在后，用逗号分隔，如 `Zanjanijam, A. R. and Major, I.`），避免名姓颠倒。
   - 中文：录入中文全名（如 `author = {李超凡 and 武力}`）。
4. **字段清洗与严禁脏数据**：
   - 严禁录入重复/合并的无效 ISBN（如包含两个 ISBN 号引发 biber warning）。
   - 期刊名、卷号（volume）、期号（number）、页码（pages）、DOI 必须真实准确，缺期号或页码时需人工复核补齐。

### 6.4 提交与交付前核验要求
- 每次涉及正文改动、新增参考文献或调整引用后，智能体在提交前**必须运行**：
  ```bash
  python scripts/verify_citations.py
  ```
  确认所有引用键（citekeys）在 `references.bib` 中均有对应词条，且无未引用孤立项；并在编译后检查 `main.log`，确保 `Undefined citation` 为 0。

## 7. 树形 SSOT 参数管理规范

详见独立系统设计与实现方案：[`docs/ssot_design.md`](docs/ssot_design.md)。

- **单一真理源原则**：整机规格、运动力矩、温控极限、热动力学辨识参数（$\theta_1\sim\theta_8$）及实验指标统一由 `data/ssot/` 树形拓扑管理，严禁在正文或绘图脚本中随意硬编码分散数据。
- **挂载与生命周期**：所有模块在 `data/ssot.yaml` 清单中登记。支持 `register`（新建注册）、`disable`（软停用）、`enable`（重新启用）、`unregister`（安全移动至 `data/ssot/_archive/` 归档）。
- **数据格式与 Schema**：
  - 标量型必须包含 `value`、`unit`、`description`、`source`；
  - 统计型必须包含 `mean`、`std`、`unit`、`description`、`source`；
  - 量纲必须符合内置学术量纲白名单（如 `°C`, `mm`, `r/min`, `s^-1` 等）。
- **工具链自动化与论文联动**：
  - **校验**：`python scripts/ssot_manager.py validate`（全树契约、量纲白名单与合理边界体检）。
  - **排版**：`python scripts/ssot_manager.py format`（统一 2 空格缩进与字段标准化排序）。
  - **LaTeX 宏导出**：`python scripts/ssot_manager.py export-latex`（自动生成 `latex/ssot_defs.tex`，正文使用 `\SSOT...` 宏引用，严禁直接手写修改宏文件）。
  - **Python 导入**：在绘图与处理脚本中通过 `from ssot_manager import load_ssot` 调用。
