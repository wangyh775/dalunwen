# AGENTS.md

## 1. 核心工作规则 (Core Rules)

- **语言**：默认使用中文。
- **工具链**：Python 使用 `uv` 管理环境。优先检查并使用现有的 Skill 或 MCP 工具，避免重复造轮子。
- **学位论文写作定位**：本项目为中文机械工程硕士学位论文。以作者实际完成的设计、控制方法和实验为主线，各章按其任务展开；第二章负责方案、结构与部件选型，第三章负责电气及控制实现，第四章负责热端建模与温控方法，第五章负责整机测试、优化与打印验证。章节名称与编号以后续用户确认和现行大纲为准。
- **先组织逻辑再写正文**：起草或实质性改写小节前，先明确本节要回答的问题、段落顺序、必要图表/公式及主要依据。已确认的安排持续有效，获授权后直接完成写作。具体流程见 [`docs/writing_workflow.md`](docs/writing_workflow.md)。
- **正文与工作笔记**：资料缺项、型号核对、来源版本及待办事项写入工作笔记。正文集中保留影响设计推导和结果解释的假设与条件；同一条件不反复重述。不得用连续的“尚未确认”“不能据此证明”“暂不给出结论”等过程性自我解释代替设计论述。
- **段落与论证检查**：每段应有明确作用，相邻段落的承接、因果、比较或推导关系应可解释。设计计算需导向选型或结构决定，图表需服务于比较、解释或结果呈现。不得将一般机理直接写成实装效果或已验证结论。
- **写作与审读顺序**：先完成连贯小节，再反向提炼每段的一句话主旨，检查跳步、重复、孤立公式及证据不足的结论；之后润色语言并检查引用、参数与编译。整章完成后统一术语、详略与衔接。篇幅来自必要的设计过程、推导和实验分析。
- **技能使用约定**：根据任务选择技能，首次使用时简述用途；无需用户每轮指定。结构起草/论证调整优先参考 `nature-writing`，纯语言修改参考 `nature-polishing`，新增或核对文献时按需参考 `citation-management`。技能服从中文硕士学位论文定位及用户已确认的风格，不自动套用英文期刊篇幅、贡献包装或投稿流程。`humanizer-zh`仅按需用于识别语言问题，不引入闲聊、个人情绪或题外话。调用技能不能代替逻辑审查。
- **🚨 核心禁忌 - LaTeX 编辑**：**禁止使用 `patch` 或 `write_file` 直接编辑 `.tex` 文件**（会损坏反斜杠）。**必须**使用 Python 的 binary 模式（`rb`/`wb`）读写文件。
- **🚨 核心禁忌 - 根目录零污染**：**严禁在项目根目录下直接新建任何 Python 脚本、临时文件或数据**。所有辅助/绘图/处理脚本必须统一存放在 `scripts/` 目录下（或其子目录下）。
- **🚨 核心禁忌 - scripts/ 只放可复用工具**：`scripts/` **仅用于存放可复用的通用工具脚本**（如矢量图导出器、引用核对工具、docx 合并/检查工具等，可被多个章节或多次任务复用）。**一次性脚本**（写完即弃、内容已沉淀进 `.tex` 的写作脚本、单次补丁脚本、`fix_*`/`write_*`/`polish_*`/`merge_*`/`expand_*` 等已应用完即作废的脚本）**禁止长期留在 `scripts/` 根目录**，执行完毕后必须立即移入 `temp/scripts_archive/` 归档（可回滚、可随时清空），避免可复用工具被一次性脚本淹没。
- **🚨 核心禁忌 - 编译产物隔离与严禁裸跑**：**严禁在 `latex/` 根目录下裸跑无输出目录重定向的编译器**（严禁直接执行 `xelatex main.tex` 或 `biber main`）。所有编译必须且只能通过 `latexmk -xelatex main.tex` 触发（由 `latex/latexmkrc` 统一将中间产物与 PDF 导向 `latex/build/`）。若需排查单步语法错误，**必须显式带上 `-output-directory=build`**。`latex/` 源码根目录仅允许存放 `.tex`、`.bib`、`latexmkrc` 及必要样式文件，**严禁散落任何 `.aux`、`.log`、`.bcf`、`.bbl`、`.fls`、`.xdv` 或根目录 `main.pdf`**，任务交付前必须自检确认源码区纯净。
- **🚨 核心禁忌 - 资源与数据防污染**：`data/` 目录为**绝对只读资源**（原始实验与测量数据严禁篡改）。`latex/fig/` 严禁手工随意丢入散乱文件；数据图与矢量图通过绘图脚本或源文件导出流程生成，照片与 GPT 生图通过有来源记录的导入流程归档。必须保留原始资源及处理记录；生成式图片不承诺重新生成时逐像素一致。具体路径见绘图规范。
- **树形 SSOT 参数管理**：论文所有核心工程/算法/实验参数统一由 `data/ssot/` 树形管理，严禁在正文或绘图脚本中随意硬编码分散数据。增删改查及 LaTeX 宏导出统一通过 `scripts/ssot_manager.py` 执行，修改后需执行 `python scripts/ssot_manager.py validate` 确保数据合规。
- **🚨 核心禁忌 - 参考文献规范化**：
  1. **严禁在正文中手写纯文本序号**（如手打 `[1]` 或 `[1-3]`），所有引用必须使用 LaTeX 引用宏命令动态生成。
  2. **严禁孤立分立多重引用**（如连续写 `\cite{a}\cite{b}\cite{c}`），必须写为 `\cite{a,b,c}` 由宏包自动压缩为 `[1-3]`。
  3. **严格遵循 GB/T 7714-2015 官方标准**：必须基于 TeX Live 内置官方 `biblatex-gb7714-2015` 宏包，禁止私自引入非标或外源开发的 `.bbx`/`.cbx` 样式文件。
- **🚨 核心禁忌 - 段落写作约束**：**正文禁止加粗**（除标准标题外，正文中严禁使用 `\textbf{...}` 进行关键词或小节句首加粗）。**除 1~3 级标题外，正文段落中应尽量不要出现序号标记（引言章节除外）**。严禁在正文中使用诸如 `1.`、`2.`、`（1）`、`（2）` 等条目化列表或孤立标号罗列内容，内容必须组织为自然连贯、层层递进的学术逻辑段落流。
- **学术写作逻辑至上**：正文写作中**应避免过多空洞的技术词汇与假大空的词藻堆砌**，杜绝宣传式、包装式口吻，**保证学术逻辑性第一**。叙述必须言之有物、紧扣物理机理与工程事实，因果推导严密清晰。
- **修改遵循最小实现原则**：在进行文本改写、代码调整或结构重构时，**必须严格遵循“最小实现原则”**，即在充分满足用户意图和实现功能的前提下做最小范围的修改。严禁借修改之机无端扩大影响范围、引入不必要的大篇幅重写或破坏已有稳定结构。
- **📷 矢量图源文件编辑备份规则**：在对 `Figure/` 目录下的矢量图源文件（如 `.drawio`, `.svg`）进行二次编辑或修改前，智能体**必须先将其复制一份至 `Figure/bak/` 目录下，并加上版本/时间戳后缀重命名进行备份**（如 `Figure/bak/文件名_bak_v1.drawio`），便于版本比对与回滚。
- **🛡️ Git 版本安全管理**：在对论文正文、结构或配置进行大块调整/重构前，智能体**必须先检查 `git status` 并进行提交暂存（Commit）备份**，确保所有修改均可回滚、有迹可循。
- **编译验证钩子**：由项目级 Codex `Stop` 钩子在交付时检查论文源文件变化，并通过 `scripts/quality-checks/invoke_thesis_build.ps1` 统一执行引用检查、`latexmk -xelatex main.tex`、最终日志与源码区产物检查。同一批修改只验证一次，源文件与输出均未变化时复用通过记录。文献与目录的编译轮次由 latexmk 自动收敛；需要强制重建时使用该入口的 `-Force` 参数。钩子未启用或执行失败时，交付前手动运行同一入口并处理错误。不得将“已配置钩子”表述为“当前论文已通过验证”。配置和启用方法见 [`docs/build_hook.md`](docs/build_hook.md)。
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
uv run --with nicegui python scripts/ssot_web.py  # 启动 Web 可视化表格管理工作台 (浏览器打开)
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

## 5. 硕士学位论文绘图规则

详见独立学术绘图规范单一事实源：[`docs/figure_standards.md`](docs/figure_standards.md)。

- **先明确图意**：绘图前读取上述规范，根据本节论述整理用途、核心表达、必要对象及关系、参考风格和输出要求。已确认的信息直接沿用；仅对影响正确性或表达方向的缺项提问，普通排版细节自行处理。
- **按类型选工具与技能**：数据图用 Python，精确原理示意可用 SVG，拓扑及流程图优先 Draw.io，明确要求 GPT 生图时使用 `imagegen`。默认技能对应关系见规范第 1.3 节；调用前读取对应技能，不机械串联全部技能，也不把 `brainstorming` 设为每次绘图的必经审批。用户指定的工具及交付格式优先。
- **四道门控**：执行图意、事实、成图、入稿检查。导出后必须实际打开成图，按论文插入尺寸检查；入稿后执行编译验证并查看所在页面。仅交付图片时入稿检查记为“不适用”。未通过对应检查不得宣称完成定稿或入稿，不能用“技能已调用”“成功导出”代替验收。
- **确认与备份**：简单修改直接执行；要求明确的新图简述意图后制作；关键关系缺失或用户要求先讨论时才暂停确认。修改既有 SVG/Draw.io 前备份，Draw.io 同时核对目标子页，保留用户未要求改变的内容和风格。
- **字体与格式**：中文默认 SimSun（宋体），英文及数字默认 Times New Roman；核验实际渲染，不能仅靠字体声明。数据曲线及矢量图通常输出可编辑源文件或脚本、矢量 PDF 和 PNG；照片及 GPT 生图保留原始位图与来源记录，不将位图封装 PDF 称作矢量图。
- **字号红线**：**严禁**在 `set_title`/`xlabel`/`text` 等绘图函数中硬编码字号，必须通过全局样式或配置统一管理。
- **绘图溯源**：实测数据来自只读 `data/`；计算或仿真图保留模型、输入与处理方法，并与实测区分。持续用于重现论文图的脚本属于可复用工具，保留在 `scripts/`，不得作为一次性补丁归档后清除。缺少实验数据时不伪造曲线或照片，不默认用占位图充当定稿。
- **门控与钩子边界**：文件、尺寸、引用及编译可自动检查；图意、物理关系及视觉可读性仍需审读。绘图门控首先是执行规则，不能声称尚未实现的自动钩子已经生效。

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

### 6.3 提交与交付前核验要求
- 每批正文、参考文献或引用修改完成后，由上述构建入口自动运行引用检查；钩子未启用时手动运行同一构建入口。单独检查引用可运行：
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
