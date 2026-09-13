# 学术绘图规范 (SCI / 学位论文标准 SoT)

本文档是本论文《高温 FFF 3D 打印机控制系统》所有插图（数据图、实验曲线、原理图、架构图、流程图）的**单一可信数据源（Single Source of Truth, SoT）**。所有自动生成、手工绘制或导出的图表均须严格遵照本规范。

---

## 1. 核心制图原则

1. **双格式输出 (PDF + PNG)**：
   - **PDF 矢量图**：用于 LaTeX 论文编译排版（矢量缩放不失真、字体嵌入、排版精细）。
   - **PNG 高清预览图**：分辨率 $\ge 300\text{ DPI}$，用于快速查阅、答辩 PPT 及多媒体展示。
2. **禁止硬编码字号**：
   - **严禁**在 Matplotlib 绘图函数（如 `set_title`、`set_xlabel`、`set_ylabel`、`text`、`annotate`）中硬编码 `fontsize` 参数。
   - 所有字体、字号、线宽必须通过全局配置字典（`PUB_STYLE`）或 `plt.rcParams` 统一管理。
3. **数据与源码可溯源**：
   - 实验数据图必须以 `data/` 目录中的真实数据为输入。
   - 绘图脚本统一存放在 `scripts/`（通用复用）或临时归档于 `temp/scripts_archive/`，确保每张图均可一键重新生成。
4. **无图兜底原则**：
   - 当任务需要插入图表但尚未提供图片资源时，默认使用 LaTeX TikZ 代码或基础占位框绘制并引入正文，待后续核实替换。

---

## 2. Python Matplotlib 规范与模板

### 2.1 字体与字号阶梯

- **英文字体**：`Times New Roman`（首选），系统回退至 `DejaVu Serif` 或 `serif`。
- **中文字体**：`SimSun`（宋体，首选），系统回退至 `STSong`、`Songti SC` 或 `SimHei`。
- **数学公式**：`mathtext.default: 'regular'`，保持与正文数学环境风格统一。
- **字号阶梯**（以 11 pt 基础字号为例）：

| 元素 | 推荐字号 (pt) | 参数键名 / 用途 |
| :--- | :--- | :--- |
| 图标题 (Title) | 13 pt | `axes.titlesize` |
| 坐标轴标签 (Axis Labels) | 12 pt | `axes.labelsize` |
| 基础正文/全局字号 | 11 pt | `font.size` |
| 刻度数字 (Tick Labels) | 10 pt | `xtick.labelsize`, `ytick.labelsize` |
| 图例说明 (Legend) | 10 pt | `legend.fontsize` |
| 细小注释/标注 (Annotations) | 8 ~ 9 pt | 极值点、关键阈值标注等，**不低于 8 pt** |

### 2.2 样式参数 (`PUB_STYLE`) 与导出模板

```python
import os
import matplotlib.pyplot as plt

# 全局学术样式配置字典 (SCI / 学位论文标准)
PUB_STYLE = {
    # 字体配置：中西文混排兼容
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'SimSun', 'Songti SC', 'DejaVu Serif'],
    'mathtext.default': 'regular',

    # 字号阶梯
    'font.size': 11,
    'axes.titlesize': 13,
    'axes.labelsize': 12,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'legend.fontsize': 10,

    # 坐标轴与边框
    'axes.facecolor': 'white',
    'figure.facecolor': 'white',
    'axes.linewidth': 1.2,          # 边框粗细，保持清晰硬朗
    'axes.edgecolor': 'black',
    'axes.unicode_minus': False,    # 正常显示负号

    # 刻度线
    'xtick.direction': 'in',        # 刻度朝内（学术图表标准）
    'ytick.direction': 'in',
    'xtick.major.size': 4.0,
    'xtick.major.width': 1.0,
    'ytick.major.size': 4.0,
    'ytick.major.width': 1.0,

    # 线条与标记点
    'lines.linewidth': 1.5,
    'lines.markersize': 5.0,

    # 网格线（建议默认关闭，仅在密集对比读数时轻度开启）
    'axes.grid': False,
    'grid.color': '#E0E0E0',
    'grid.linestyle': '--',
    'grid.linewidth': 0.6,

    # 渲染与分辨率
    'figure.dpi': 150,
    'savefig.dpi': 300,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.05
}

def apply_pub_style():
    """应用全局绘图样式"""
    plt.rcParams.update(PUB_STYLE)

def save_fig(fig, output_path, dpi=300):
    """
    双格式保存函数：自动同时输出 PDF (矢量) 与 PNG (高清位图)
    :param fig: matplotlib Figure 对象
    :param output_path: 目标路径，无需后缀或带 .pdf/.png 后缀均可
    :param dpi: 位图保存分辨率，默认 300
    """
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    base, _ = os.path.splitext(output_path)
    
    # 导出矢量图与高清位图
    pdf_path = f"{base}.pdf"
    png_path = f"{base}.png"
    
    fig.savefig(pdf_path, format='pdf', bbox_inches='tight', pad_inches=0.05)
    fig.savefig(png_path, format='png', dpi=dpi, bbox_inches='tight', pad_inches=0.05)
    
    print(f"  [Figure Saved] PDF: {pdf_path}")
    print(f"  [Figure Saved] PNG: {png_path}")
    plt.close(fig)
```

---

## 3. 图表物理尺寸与多子图排版

本论文版芯宽度约为 $145\text{ mm} \sim 150\text{ mm}$。绘制时应按打印实际尺寸预设宽高（单位为英寸，$\text{inch} = \text{mm} / 25.4$）：

1. **半宽图（单栏/并排图）**：
   - 宽度：$70\text{ mm} \sim 75\text{ mm}$（约 $2.75 \sim 2.95\text{ inch}$）
   - 高度：$55\text{ mm} \sim 60\text{ mm}$（约 $2.16 \sim 2.36\text{ inch}$）
2. **通栏图（全宽跨页/主要系统性能曲线）**：
   - 宽度：$135\text{ mm} \sim 145\text{ mm}$（约 $5.31 \sim 5.71\text{ inch}$）
   - 高度：$70\text{ mm} \sim 85\text{ mm}$（约 $2.75 \sim 3.35\text{ inch}$）
3. **多子图标注规范**：
   - 多个子图并列时，必须使用统一的编号标签：`(a)`、`(b)`、`(c)`、`(d)`。
   - 标签放置在各子图左上角（Axes 坐标 `x=0.03, y=0.92`）或子图正下方。
   - 多个子图共享坐标轴时，应合理共享 X/Y 轴标签（`sharex=True`, `sharey=True`），避免重复标注造成杂乱。

---

## 4. 色彩搭配与黑白可读性

1. **学术调色盘建议**：
   - 避免使用极端的高纯度红、绿、黄或高荧光色。
   - 推荐使用经典学术期刊调色板（NPG/Nature 配色、Science 配色、ColorBrewer `Set2` / `Dark2`）：
     - 主对比色推荐：暗蓝 (`#1f77b4` 或 `#2b5c8f`)、砖红 (`#d62728` 或 `#c0392b`)、墨绿 (`#2ca02c` 或 `#27ae60`)、暖橙 (`#ff7f0e` 或 `#e67e22`)、紫灰 (`#9467bd`)。
2. **双重编码（黑白打印可分辨）**：
   - 论文在纸质评审打印时多为黑白灰度。**严禁仅凭颜色区分曲线**。
   - **多条曲线必须配合线型与标记点双重区分**：
     - 曲线 1：实线 (`-`) + 圆形标记 (`o`)
     - 曲线 2：虚线 (`--`) + 正方形标记 (`s`)
     - 曲线 3：点划线 (`-.`) + 三角形标记 (`^`)
     - 曲线 4：点线 (`:`) + 菱形标记 (`d`)

---

## 5. 架构图、硬件接线图与流程图规范 (Draw.io / 矢量图)

1. **源文件管理与安全备份**：
   - 结构框图、系统架构图、控制流程图统一在 `Figure/` 目录下维护源文件（`.drawio` 或 `.svg`）。
   - **🚨 核心红线**：二次编辑修改前，**必须先复制一份到 `Figure/bak/` 并附带版本/时间戳后缀**（如 `Figure/bak/系统架构图_bak_20260401.drawio`）。
2. **格式导出流水线**：
   - 导出的生产产物统一输出到 `latex/fig/<chapter>/`。
   - 使用可复用自动化工具（如 `scripts/export_drawio_playwright.py`）进行导出，确保字体渲染一致且边缘无多余空白截断。
3. **视觉设计要求**：
   - 图中文字体与正文字体保持统一（中文宋体/黑体，西文 Times/Arial）。
   - 图框边框线宽统一（1.0 ~ 1.5 pt），连线遵循正交折线，避免交叉缠绕。
   - 模块色彩分层：同一功能模块（如驱动层、感知层、应用层）采用同色系低饱和度填充色（浅蓝、浅灰、浅米黄）。

---

## 6. 图片流转路径与 LaTeX 引用规范

```text
[原始数据] data/ (只读)
    ↓ (数据读取与分析)
[绘图脚本] scripts/ 或 temp/scripts_archive/ (调用 PUB_STYLE)
    ↓ (save_fig 双输出)
[矢量源件] Figure/ (编辑前备份至 Figure/bak/)
    ↓ (自动化导出)
[论文图库] latex/fig/<chapter>/<name>.pdf & <name>.png
    ↓ (LaTeX 引入)
[论文正文] \includegraphics[width=...]{fig/<chapter>/<name>.pdf}
```

- **LaTeX 引用首选 PDF**：由于已双格式输出，在 `.tex` 文件中通过 `\includegraphics` 引入时，**优先指定 PDF 矢量格式**，确保打印出版最高精度：

  ```latex
  \begin{figure}[htbp]
    \centering
    \includegraphics[width=0.8\textwidth]{fig/chapter3/motor_torque_curve.pdf}
    \caption{CoreXY 电机转矩-转速动态特性曲线}
    \label{fig:motor-torque-curve}
  \end{figure}
  ```
