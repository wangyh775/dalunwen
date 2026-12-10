# 树形 SSOT（单一可信数据源）管理系统设计与实现方案

本文档详细定义了《高温 FFF 3D 打印机控制系统》硕士学位论文参数树形 SSOT（Single Source of Truth）管理系统的架构设计、数据规范与实现方案。

本文档中的目录树、章号、宏名和数值是结构示例，部分沿用早期规划，不是当前实装或实验结论；不能直接迁入论文。当前参数以挂载清单、启用模块及可核实来源为准。原始实验数据只读，`data/ssot/` 与清单是受控可写配置，不适用原始数据禁止更新的限制。派生分析结果不得覆盖原始记录。

---

## 1. 背景与设计目标

### 1.1 背景与痛点

在工科硕士论文撰写与反复修改过程中，普遍存在以下突出痛点：

1. **数字前后打架**：模型参数、实验温度、电机力矩、测试指标分散在各个章节与绘图脚本中，重算或调整实验后容易出现前文已改、后文遗漏的矛盾；
2. **章节结构频繁重构**：论文盲审、导师批改、章节合并或剥离时，若参数体系强耦合，一旦删改某个章节，容易导致依赖崩塌；
3. **数据格式混乱无序**：手写 YAML 容易出现字段随意起名（如 `val`、`value`、`v` 混用）、缺少量纲、未记录数据出处，后期难以溯源；
4. **正文与代码脱节**：绘图脚本一套数值，LaTeX 正文手工输入另一套数值，无法联动核验。

### 1.2 核心设计目标

借鉴工业级配置树设计思想与学术可复现性（Reproducible Manuscript）规范，本系统达成四大目标：

- **树形解耦（Tree-structured Topology）**：按工程物理领域构建清晰的子目录树，支持双层命名空间隔离（`domain.section`）；
- **动态插拔（Plug-and-Play Lifecycle）**：模块生命周期支持注册（Register）、软停用（Disable）、启用（Enable）、注销归档（Unregister/Archive），适应章节动态调整；
- **强格式化与严格校验（Schema & Linting）**：脚手架自动生成标准模板，必填字段与量纲白名单强校验，排版格式自动对齐；
- **论文参数联动（LaTeX Sync）**：将核心共享参数导出为 LaTeX 宏定义（`latex/ssot_defs.tex`），避免同一参数多处维护；一般行文数字、数学常数和一次性文献数值不强制宏化。这是参数到正文的单向生成，不是自动双向同步。

---

## 2. 系统整体架构与目录拓扑

系统依托纯文本与 Git 进行版本控制，零外部重依赖（仅需 Python 标准库与 `PyYAML`），结构如下：

```text
dalunwen/
├── data/
│   ├── ssot.yaml                             # [挂载清单] 记录版本号、树根路径与模块激活状态
│   └── ssot/                                 # [数据树根目录]
│       ├── meta.yaml                         # 全局版本变更日志 (Changelog) 与真源溯源
│       │
│       ├── system_specs/                     # 1. 整机规格与硬件环境 (第2章)
│       │   ├── machine_dimensions.yaml       # 成型尺寸、外形体积、整机质量
│       │   └── thermal_limits.yaml           # 喷头/热床/腔室温控上限与加热功率
│       │
│       ├── motion_control/                   # 2. 运动系统与电机选型 (第3章)
│       │   ├── corexy_kinematics.yaml        # 传动比、同步带刚度、移动部件质量
│       │   ├── motor_sizing.yaml             # 步进电机额定力矩、转动惯量、安全裕度
│       │   └── vibration_suppression.yaml    # 输入整形 (Input Shaping) 频率与阻尼比
│       │
│       ├── thermal_nozzle/                   # 3. 喷头热动力学与MPC温控 (第4章)
│       │   ├── identified_parameters.yaml    # 3节点模型辨识参数 (θ1~θ8, 均值/标准差)
│       │   ├── ekf_parameters.yaml           # EKF 滤波协方差矩阵 Q/R/P0
│       │   └── mpc_controller.yaml           # 预测时域、采样周期、目标函数权重
│       │
│       ├── extrusion_dynamics/               # 4. 挤出动力学与双传感监测 (第4-5章)
│       │   ├── material_properties.yaml      # PEEK/PEI 熔融流动物理常数
│       │   ├── force_models.yaml             # 5种挤出压力模型参数与对比
│       │   └── dual_sensing.yaml             # 测力与流量传感器标定系数、PA参数
│       │
│       ├── thermal_chamber/                  # 5. 腔室热场与风机循环 (第5章)
│       │   ├── chamber_performance.yaml      # 稳态波动(±2.95°C)、T90响应时间
│       │   └── fan_circulation.yaml          # 循环风机转速、风道截面参数
│       │
│       ├── print_benchmarks/                 # 6. 综合打印质量与性能验证 (第6章)
│       │   ├── benchmark_metrics.yaml        # 尺寸精度、拉伸强度、表面粗糙度
│       │   └── speed_comparison.yaml         # 打印速度提升倍率 (2.5倍等)
│       │
│       └── _archive/                         # [历史安全归档区]
│           └── <archived_modules>.yaml       # 被注销模块的冷备份，永不物理丢失
│
├── scripts/
│   └── ssot_manager.py                       # [核心管理脚本] CLI工具 + Python加载库
│
└── latex/
    └── ssot_defs.tex                         # [论文宏定义] 由脚本全自动生成，供正文引用
```

---

## 3. 数据规范与 Schema 契约

为了彻底杜绝自由发挥带来的数据混乱，系统定义三种标准参数形态，每种形态均有明确的必填字段要求：

### 3.1 标量型参数 (Scalar Schema)

用于描述工程常数、几何尺寸、性能指标等单值参数。

```yaml
# 规范示例：data/ssot/system_specs/thermal_limits.yaml
thermal_limits:
  nozzle_max_temp:
    value: 450.0                    # [必填] 数值 (float/int/str)
    unit: "°C"                      # [必填] 标准量纲 (必须符合量纲白名单)
    description: "全金属热端最高工作温度" # [必填] 清晰中文物理含义
    source: "PT100传感器与加热棒额定规格" # [必填] 明确来源 (手册/实验/设计)
    symbol: "T_{\\max}^{\\mathrm{nozzle}}" # [选填] 对应 LaTeX 数学符号
    bounds: [300.0, 500.0]          # [选填] 物理合理边界，校验时超出报警
```

### 3.2 统计/辨识型参数 (Statistical Schema)

用于描述系统辨识结果、传感器多次标定、多批次实验统计值。

```yaml
# 规范示例：data/ssot/thermal_nozzle/identified_parameters.yaml
identified_parameters:
  theta_1:
    mean: 0.16382                   # [必填] 样本统计均值
    std: 1.945e-05                  # [必填] 样本标准差
    unit: "s^-1"                    # [必填] 量纲
    description: "加热芯时间常数倒数"   # [必填] 中文物理含义
    source: "10次多启动非线性优化辨识统计" # [必填] 数据源
    ci95: [0.16381, 0.16383]        # [选填] 95%置信区间
    cv_pct: 0.012                   # [选填] 变异系数 %
    symbol: "\\theta_1"             # [选填] LaTeX 符号
```

### 3.3 结构化表格型 (Table Schema)

用于表示实验工况对比、区域分布测量等二维表格数据。

```yaml
# 规范示例：data/ssot/thermal_chamber/chamber_performance.yaml
chamber_performance:
  thermal_zones_summary:
    type: "table"                   # [显式声明] 表格类型
    description: "80°C目标腔温下不同垂直区域稳态实测数据"
    source: "12通道热电偶连续记录数据 (末段600s)"
    columns: ["zone_name", "channel_range", "mean_temp", "unit", "note"]
    rows:
      - ["上部区域", "ch0~ch3", 103.24, "°C", "热风聚集区"]
      - ["中部成型区", "ch4~ch7", 82.66, "°C", "核心打印工作区"]
      - ["下部回风区", "ch8~ch11", 54.09, "°C", "底部回风循环区"]
```

### 3.4 标准量纲白名单 (Unit Whitelist)

系统内置常用学术量纲白名单，防止单位书写混乱：

- **温度**：`°C`, `K`（禁止输入 `degC`, `C`）
- **长度/尺寸**：`mm`, `μm`, `m`, `cm`
- **时间/频率**：`s`, `ms`, `min`, `h`, `Hz`
- **动力学/机械**：`N`, `N*m`, `m/s`, `mm/s`, `mm/s^2`, `kg`, `g`, `kg*m^2`
- **电学/热学**：`W`, `V`, `A`, `J/(kg*K)`, `W/(m*K)`, `s^-1`
- **转速/流量**：`r/min`, `mm^3/s`
- **无量纲/比例**：`%`, `-`, `无`

---

## 4. 核心管理工具实现方案：`scripts/ssot_manager.py`

`scripts/ssot_manager.py` 是整个系统的核心，既作为命令行交互工具（CLI），又作为 Python 数据加载中间件。

### 4.1 挂载清单驱动：`data/ssot.yaml`

```yaml
# data/ssot.yaml
version: "1.0.0"
tree_root: "ssot/"
meta_file: "ssot/meta.yaml"
modules:
  - domain: "system_specs"
    section: "machine_dimensions"
    file: "system_specs/machine_dimensions.yaml"
    status: "active"                # active(启用) | disabled(停用) | archived(已归档)
    description: "整机尺寸与成型空间参数"

  - domain: "motion_control"
    section: "motor_sizing"
    file: "motion_control/motor_sizing.yaml"
    status: "active"
    description: "CoreXY 步进电机选型与惯量匹配"

  - domain: "thermal_nozzle"
    section: "identified_parameters"
    file: "thermal_nozzle/identified_parameters.yaml"
    status: "active"
    description: "喷头三节点热模型辨识参数 (θ1~θ8)"
```

### 4.2 模块插拔与生命周期管理 (CLI)

```bash
# ===================================================
# 1. 注册新模块 (Register)
# 自动生成合规 YAML 模板骨架，并在 ssot.yaml 登记为 active，同时向 meta.yaml 追加日志
# ===================================================
python scripts/ssot_manager.py register motion_control belt_specs --desc "CoreXY 2GT 同步带刚度与传动参数" --type scalar

# ===================================================
# 2. 临时拔出 / 停用模块 (Disable)
# 将模块状态设为 disabled。文件原地保留，但在全局解析、加载与 LaTeX 宏生成中自动跳过
# ===================================================
python scripts/ssot_manager.py disable motion_control.belt_specs

# ===================================================
# 3. 重新插入 / 启用模块 (Enable)
# 重新将模块设为 active，重新参与系统运行
# ===================================================
python scripts/ssot_manager.py enable motion_control.belt_specs

# ===================================================
# 4. 安全注销并归档 (Unregister & Archive)
# 彻底移除模块：自动将文件移动至 data/ssot/_archive/，记录注销原因，并执行正文断链扫描
# ===================================================
python scripts/ssot_manager.py unregister motion_control.belt_specs --reason "同步带刚度并入 kinematics 模块"

# ===================================================
# 5. 查看整树挂载状态清单 (List)
# ===================================================
python scripts/ssot_manager.py list
```

### 4.3 数据质量保障机制（格式化与校验）

```bash
# ===================================================
# 1. 全树数据健康度体检 (Validate)
# 严格检查：
#   (1) 必填字段完整性 (value/mean, unit, description, source)
#   (2) 量纲是否属于标准白名单
#   (3) 数值是否越过 bounds 约束
#   (4) 是否残留模板占位符 (如 example_param)
# ===================================================
python scripts/ssot_manager.py validate

# ===================================================
# 2. 自动格式化排版 (Format)
# 严格按照规范：
#   (1) 统一 2 空格标准 YAML 缩进
#   (2) 参数内部键名标准化排序 (description -> value/mean -> unit -> source -> symbol -> bounds)
#   (3) 清除尾随多余空格
# ===================================================
python scripts/ssot_manager.py format
```

### 4.4 论文联动：一键导出 LaTeX 宏定义

```bash
# 扫描全部 active 状态的参数，自动生成 latex/ssot_defs.tex
python scripts/ssot_manager.py export-latex

# 只读检查：先校验 SSOT，再比较宏内容，忽略导出时间；不同步返回失败
python scripts/ssot_manager.py export-latex --check
```

生成的 `latex/ssot_defs.tex` 示例：

```latex
% ===================================================
% 本文件由 scripts/ssot_manager.py 自动生成，请勿手工修改！
% 导出时间: 2026-04-01 15:30:00
% ===================================================

% [system_specs.thermal_limits]
\newcommand{\SSOTThermalLimitsNozzleMaxTemp}{450.0}          % 全金属热端最高工作温度 [°C]
\newcommand{\SSOTThermalLimitsBedMaxTemp}{150.0}             % 高温热床最高工作温度 [°C]
\newcommand{\SSOTThermalLimitsChamberTargetTemp}{80.0}       % 恒温腔室目标设计温度 [°C]

% [thermal_nozzle.identified_parameters]
\newcommand{\SSOTIdentifiedThetaOneMean}{0.16382}           % 加热芯时间常数倒数均值 [s^-1]
\newcommand{\SSOTIdentifiedThetaOneStd}{1.945\times 10^{-5}} % 加热芯时间常数倒数标准差 [s^-1]

% [thermal_chamber.chamber_performance]
\newcommand{\SSOTChamberPerfTninety}{1805.6}                % 腔温T90响应时间 [s]
\newcommand{\SSOTChamberPerfFlucRange}{\pm 2.95}             % 稳态温度波动范围 [°C]
```

### 4.5 Python 消费接口 (`load_ssot()`)

涉及核心共享参数的绘图、仿真脚本通过加载接口读取；独立分析常数或非共享配置按用途记录，不为消除所有字面数值而过度配置化：

```python
# scripts/plot_chamber_thermal.py 示例
from ssot_manager import load_ssot

# 加载全局 SSOT 字典（默认开启严格格式校验）
ssot = load_ssot()

# 双层命名空间安全访问
target_temp = ssot['thermal_limits']['chamber_target_temp']['value']
theta_1_mean = ssot['identified_parameters']['theta_1']['mean']
fluc_range = ssot['chamber_performance']['fluc_range']['value']

print(f"目标腔温: {target_temp} °C, 稳态波动: ±{fluc_range} °C")
```

### 4.6 可视化表格管理工作台 (`scripts/ssot_web.py`)

系统基于 **NiceGUI + AG-Grid** 提供了现代化的本地交互式 Web 工作台：
- **启动命令**：`uv run --with nicegui python scripts/ssot_web.py`
- **核心能力**：
  1. **Excel 级表格编辑**：基于企业级 AG-Grid，支持单元格即时编辑、范围选中、多行删除与撤销重载；
  2. **量纲下拉约束**：量纲列限制只能从白名单（`°C`, `mm`, `N*m` 等）中选择，杜绝拼写错误；
  3. **实时 LaTeX 宏与三线表导出**：自动同步生成 `\SSOT...` 宏，并支持一键生成出版级 LaTeX `\begin{table}` 标准三线表（Booktabs）代码至剪贴板；
  4. **可视化全树体检大屏**：一键检测未填写的占位符、越界数值与缺失字段。

---

## 5. 论文写作协同工作流 (Workflow)

```text
1. 需求产生 ──> 确定需要录入/更新的系统参数或实验结果
                   ↓
2. 注册/编辑 ──> python scripts/ssot_manager.py register <domain> <section>
                   ↓ 通过 import-parameters 校验并导入已确认参数，保留来源与变更记录
3. 校验排版 ──> python scripts/ssot_manager.py validate
                python scripts/ssot_manager.py format
                   ↓
4. 生成宏包 ──> python scripts/ssot_manager.py export-latex
                   ↓ 生成 latex/ssot_defs.tex
5. 论文编写 ──> latex/chapters/ 引用宏 (例: \SSOTChamberPerfFlucRange{}^\circ\mathrm{C})
                   ↓
6. 绘图脚本 ──> scripts/ 下绘图脚本调用 load_ssot() 绘制曲线
                   ↓
7. 编译验证 ──> 统一构建入口：只读宏同步检查、引用检查、latexmk 自动收敛
```

---

## 6. 实施路线图与交付物

| 阶段 | 任务目标 | 关键产出物 |
| :--- | :--- | :--- |
| **Phase 1** | 初始化目录与清单骨架 | `data/ssot.yaml`、`data/ssot/meta.yaml`、`data/ssot/_archive/` |
| **Phase 2** | 编写核心管理脚本 | `scripts/ssot_manager.py`（具备 register/disable/enable/unregister/validate/format/export-latex 功能） |
| **Phase 3** | 录入种子示范模块 | 将现有第3章电机参数、第4章MPC辨识数据、第5章腔室实测数据规范化录入 |
| **Phase 4** | 论文宏文件接入验证 | 生成 `latex/ssot_defs.tex`，在主文档中引入，经统一构建入口验证并检查实际排版 |
