---
title: "高温 CoreXY 3D 打印机驱动系统动力学建模与电机选型计算"
author: "王云鹤"
date: "2026-09-04"
documentclass: ctexart
geometry: "left=2.5cm,right=2.5cm,top=2.5cm,bottom=2.5cm"
fontsize: 12pt
linestretch: 1.35
numbersections: true
header-includes:
  - \usepackage{amsmath,amssymb}
  - \usepackage{booktabs}
  - \usepackage{array}
  - \usepackage{siunitx}
  - \usepackage{caption}
  - \captionsetup[table]{skip=6pt}
---

# 引言与设计目标

在高温材料挤出（MEX）增材制造装备中，成型仓环境温度通常维持在 $70^\circ\mathrm{C}\sim150^\circ\mathrm{C}$。为保证聚醚醚酮（PEEK）等高性能聚合物在高速打印过程中的成型精度与层间结合质量，运动平台必须实现高动态响应（加速度 $a \ge 20\,\mathrm{m/s^2}$）与高稳态线速度（$v \ge 500\,\mathrm{mm/s}$）。

本报告针对 CoreXY 平面传动机构及 Z 轴垂直升降机构，建立精准解耦的动力学与摩擦力学模型。平面机构采用 **X 轴 1 根 MGN9 导轨配 2 只 MGN9C 中预紧滑块（承载 $m_h = 2.0\,\mathrm{kg}$ 打印头）**、**双 Y 轴 2 根 MGN12 导轨各配 1 只共 2 只 MGN12C 中预紧滑块（承载 $m_x = 6.0\,\mathrm{kg}$ 横梁总成）** 的导向拓扑。报告结合中预紧（Z1）接触接触应力、多源非线性摩擦阻力（双回路 10 惰轮皮带迟滞、高温密封圈、风琴罩及水冷拖链）、加减速动态阻力放大、电气停止精度及脉冲当量进行逐项解析推导。报告首先给出核心选型指标计算结果，随后展开详细的力学与动力学推导过程，每个公式均附有完备的参数物理意义及单位说明。

# X/Y 运动平台（CoreXY 传动）动力学建模与选型计算

## 核心选型指标与负载特性计算结果汇总

根据工业级高温 CoreXY 传动机构的物理设计参数与各向异性动态运行指标，经动力学建模、动态摩擦放大与安全系数校核后的核心驱动指标如表 1 所示。

\begin{table}[htbp]
\centering
\caption{X/Y 轴驱动电机核心负载特性与选型校核指标汇总表}
\label{tbl:xy_summary}
\begin{tabular}{llccp{5.8cm}}
\toprule
\textbf{动力学校核指标} & \textbf{符号} & \textbf{单机对称/纯X工况} & \textbf{最不利对角线/纯Y全载包络} & \textbf{工程定义与选型要求} \\
\midrule
电机额定工作转速 & $n$ & $750.0\,\mathrm{r/min}$ & $1500.0\,\mathrm{r/min}$ & $v = 500\,\mathrm{mm/s}$ 时的电机基准工作转速 \\
稳态巡航负载转矩 & $T_L$ & $0.218\,\mathrm{N\cdot m}$ & $0.436\,\mathrm{N\cdot m}$ & 匀速打印克服机械综合阻力所需持续力矩 \\
纯 X 轴加速峰值转矩 & $T_{\mathrm{peak},X}$ & $0.417\,\mathrm{N\cdot m}$ & $0.835\,\mathrm{N\cdot m}$ & 仅加速打印头（$m_h=2\,\mathrm{kg}$）时的单机驱动力矩 \\
纯 Y 轴加速峰值转矩 & $T_{\mathrm{peak},Y}$ & $0.820\,\mathrm{N\cdot m}$ & $1.639\,\mathrm{N\cdot m}$ & 加速横梁与打印头（$m_h+m_x=8\,\mathrm{kg}$）单机出力矩 \\
$45^\circ$ 对角线极限峰值转矩 & $T_{\mathrm{peak\_worst}}$ & $1.236\,\mathrm{N\cdot m}$ & $1.639\,\mathrm{N\cdot m}$ & 对角线加速（等效质量 $5\,\mathrm{kg}$）单机极限力矩 \\
运行均方根转矩 (RMS) & $T_{\mathrm{rms}}$ & $0.428\,\mathrm{N\cdot m}$ & $0.856\,\mathrm{N\cdot m}$ & 连续往复加减速周期的等效热负荷转矩 \\
选型设计安全转矩 & $T_{\mathrm{req}}$ & $1.434\,\mathrm{N\cdot m}$ & $2.868\,\mathrm{N\cdot m}$ & 计入安全系数 $K=1.75$ 后的电机选型额定转矩门槛 \\
纯 X 轴等效负载惯量 & $J_{L,X}$ & $0.405\,\mathrm{kg\cdot cm^2}$ & $0.811\,\mathrm{kg\cdot cm^2}$ & 仅打印头（$2\,\mathrm{kg}$）移动时折算至单电机的惯量 \\
纯 Y 轴等效负载惯量 & $J_{L,Y}$ & $1.621\,\mathrm{kg\cdot cm^2}$ & $3.242\,\mathrm{kg\cdot cm^2}$ & 整体移动（$8\,\mathrm{kg}$）折算至单电机的负载惯量 \\
对角线等效负载惯量 & $J_{L,\mathrm{diag}}$ & $1.013\,\mathrm{kg\cdot cm^2}$ & $2.026\,\mathrm{kg\cdot cm^2}$ & $45^\circ$ 对角线单电机等效负载惯量（$5\,\mathrm{kg}$ 折算） \\
系统惯量匹配比 & $\lambda_Y$ & $3.38$ & $6.75$ & 最重载 Y 轴惯量相对 57 步进 ($0.48\,\mathrm{kg\cdot cm^2}$) 的比值 \\
微步脉冲当量分辨率 & $\delta_{\mathrm{pulse}}$ & $12.50\,\mu\mathrm{m/step}$ & $12.50\,\mu\mathrm{m/step}$ & 16 细分驱动单脉冲对应的物理位移 \\
开环电气停止精度 & $\delta_{\mathrm{elec}}$ & $\pm 10.00\,\mu\mathrm{m}$ & $\pm 10.00\,\mu\mathrm{m}$ & 步距角 $\pm 5\%$ 固有误差下的开环停位精度 \\
\bottomrule
\end{tabular}
\end{table}

## 初始物理设计、工况与电气参数

初始设计与环境工况参数如表 2 所示。

\begin{table}[htbp]
\centering
\caption{X/Y 轴（CoreXY 同步带传动）初始设计与环境参数表}
\label{tbl:xy_params}
\begin{tabular}{llcp{7.5cm}}
\toprule
\textbf{参数名称} & \textbf{符号} & \textbf{取值与单位} & \textbf{参数定义及工程选取依据} \\
\midrule
同步带齿节距 & $p$ & $2.0\,\mathrm{mm}$ & 选用 GT2 标准圆弧齿同步带，抗爬齿能力强、啮合间隙小 \\
同步轮齿数 & $z$ & $20$ 齿 & 避免 $<16$ 齿的多边形效应与折弯疲劳，兼顾寿命与整毫米导程 \\
每转线导程 & $s$ & $40.0\,\mathrm{mm/rev}$ & 同步轮旋转一周的线位移，$s = p \cdot z$ \\
同步轮等效节圆半径 & $r$ & $6.366\,\mathrm{mm}$ & 同步轮驱动力臂，$r = s / (2\pi) = 6.366 \times 10^{-3}\,\mathrm{m}$ \\
单轴最高运行速度 & $v_{\max}$ & $500.0\,\mathrm{mm/s}$ & 纯 X 或纯 Y 轴稳态最高线速度（$0.5\,\mathrm{m/s}$） \\
单轴最大加速度 & $a_{\max}$ & $20.0\,\mathrm{m/s^2}$ & 对应约 $2.04\,\mathrm{G}$ 高动态加减速指标 \\
打印头移动部件质量 & $m_h$ & $2.0\,\mathrm{kg}$ & 近程双齿轮挤出头、水冷散热块、加热块、喷嘴及 2 只 MGN9C 滑块 \\
X 轴横梁组件总质量 & $m_x$ & $6.0\,\mathrm{kg}$ & 加厚铝横梁、1 根 MGN9 导轨、拖链支架及双侧 2 只 MGN12C 滑块 \\
全系统移动总质量 & $m_{\mathrm{total}}$ & $8.0\,\mathrm{kg}$ & Y 轴整体联动移动总质量，$m_{\mathrm{total}} = m_h + m_x = 2.0 + 6.0 = 8.0\,\mathrm{kg}$ \\
X 轴导轨与滑块配置 & - & $\text{MGN9} \times 1 + \text{MGN9C} \times 2$ & 中预紧（Z1），保证 $a=20\,\mathrm{m/s^2}$ 下打印头无俯仰背隙 \\
Y 轴导轨与滑块配置 & - & $\text{MGN12} \times 2 + \text{MGN12C} \times 2$ & 中预紧（Z1），双 Y 轴单侧各 1 只滑块，承受横梁扭转刚度 \\
导轨微型滚珠摩擦系数 & $\mu_{\mathrm{guide}}$ & $0.005$ & 精密微型滚珠直线导轨纯滚动摩擦系数 \\
同步带安装初始预紧力 & $T_0$ & $100.0\,\mathrm{N}$ & 抑制高加减速皮带松弛抖动与跳齿（推荐 $80\sim120\,\mathrm{N}$） \\
单回路/全系统惰轮数 & $N_{\mathrm{idler}}$ & $5 / 10$ 个 & 单根皮带经 5 只惰轮，双回路系统共 10 只惰轮 \\
同步带系统机械传动效率 & $\eta_{\mathrm{belt}}$ & $0.95$ & 计入 GT2 同步带啮合损失与 10 组高速惰轮轴承黏滞阻尼 \\
动态摩擦放大系数 & $K_{\mathrm{dyn}}$ & $1.30$ & 补偿加减速倾覆力矩偏载、Stribeck 边界润滑突变及管线动态附加力 \\
步进电机物理步距角 & $\theta_{\mathrm{step}}$ & $1.8^\circ$ & 两相混合式步进电机固有物理步距角（整步 200 步/转） \\
驱动器微步细分数 & $N_{\mathrm{micro}}$ & $16$ 细分 & 主流 TMC 驱动器硬件细分数（内插至 256 细分） \\
步距角单步误差率 & $\mathrm{Err}_{\mathrm{step}}$ & $\pm 5\%$ & 工业级步进电机单步电气停位固有误差率（误差不逐级累积） \\
高温风琴防护罩阻力 & $F_{\mathrm{bellows}}$ & $15.0\,\mathrm{N}$ & 阻燃硅胶织物反复弯曲回弹阻力与高速压缩微气压阻力 \\
高温高刚性拖链阻力 & $F_{\mathrm{chain}}$ & $12.0\,\mathrm{N}$ & 双 PTFE 水冷管、加热电缆导致拖链弯曲刚度及导槽摩擦力 \\
导轨中预紧与密封阻力 & $F_{\mathrm{guide}}$ & $12.0\,\mathrm{N}$ & 2 只 MGN9C（$5.6\,\mathrm{N}$）+ 2 只 MGN12C（$6.4\,\mathrm{N}$）中预紧密封总阻力 \\
高张力皮带迟滞阻力 & $F_{\mathrm{belt}}$ & $13.0\,\mathrm{N}$ & 闭环同步带经 10 只惰轮的橡胶黏弹弯曲滞后与轴承摩擦（1.3N/只） \\
装配与偏载附加阻力 & $F_{\mathrm{install}}$ & $13.0\,\mathrm{N}$ & 双 Y 轴平行度公差及皮带偏角对滑块产生的倾覆附加侧向力 \\
转矩设计安全系数 & $K$ & $1.5 \sim 2.0$ & 补偿电机高速反电势矩频下垂、高温磁退化及 Jerk 力矩过冲 \\
\bottomrule
\end{tabular}
\end{table}

## 运动学映射与电机工作转速推导

CoreXY 机构采用两根封闭环形同步带，分别由固定在机架上的电机 A 与电机 B 驱动。根据传动几何拓扑，电机轴端线位移 $\Delta s_A,\Delta s_B$ 与打印头平面位移 $\Delta x,\Delta y$ 的映射方程为：

\begin{equation}
\begin{cases}
\Delta s_A = \Delta x + \Delta y \\
\Delta s_B = \Delta x - \Delta y
\end{cases}
\label{eq:corexy_kinematics}
\end{equation}

式中：
- $\Delta s_A$：电机 A 同步轮圆周表面输出的皮带线位移增量，单位为米（$\mathrm{m}$）；
- $\Delta s_B$：电机 B 同步轮圆周表面输出的皮带线位移增量，单位为米（$\mathrm{m}$）；
- $\Delta x$：打印头在笛卡尔坐标系下沿 X 轴的位移量，单位为米（$\mathrm{m}$）；
- $\Delta y$：打印头在笛卡尔坐标系下沿 Y 轴的位移量，单位为米（$\mathrm{m}$）。

对式 (\ref{eq:corexy_kinematics}) 关于时间 $t$ 求导，得到电机带速与末端执行器速度的转换关系：

\begin{equation}
\begin{bmatrix}
v_A \\
v_B
\end{bmatrix}
=
\begin{bmatrix}
1 & 1 \\
1 & -1
\end{bmatrix}
\begin{bmatrix}
v_x \\
v_y
\end{bmatrix}
\label{eq:corexy_velocity}
\end{equation}

式中：
- $v_A$：电机 A 的同步带线速度，单位为米每秒（$\mathrm{m/s}$）；
- $v_B$：电机 B 的同步带线速度，单位为米每秒（$\mathrm{m/s}$）；
- $v_x$：末端执行器沿 X 轴方向的移动速度，单位为米每秒（$\mathrm{m/s}$）；
- $v_y$：末端执行器沿 Y 轴方向的移动速度，单位为米每秒（$\mathrm{m/s}$）。

20 齿 GT2 同步轮的旋转导程 $s$ 与节圆半径 $r$ 分别为：
\begin{align}
s &= p \cdot z = 2.0 \times 20 = 40.0\,\mathrm{mm/rev} = 0.040\,\mathrm{m/rev} \\
r &= \frac{s}{2\pi} = \frac{0.040}{2\pi} \approx 6.366 \times 10^{-3}\,\mathrm{m}
\end{align}

式中：
- $s$：同步轮旋转一周带动的皮带线位移导程，单位为米每转（$\mathrm{m/rev}$）或毫米每转（$\mathrm{mm/rev}$）；
- $p$：同步带齿节距，取 $p = 2.0\,\mathrm{mm}$；
- $z$：同步轮齿数，取 $z = 20$ 齿；
- $r$：同步轮节圆有效驱动半径（力臂），取 $r \approx 6.366 \times 10^{-3}\,\mathrm{m}$。

在纯 X 轴或纯 Y 轴联动运动时（$v_x = v_{\max}, v_y = 0$ 或 $v_x = 0, v_y = v_{\max}$），两台电机对称联动分担负载，电机带速等于平台线速度（$v_A = v_B = v_{\max} = 0.5\,\mathrm{m/s}$）。电机额定工作转速 $n$ 与转动角速度 $\omega$ 计算为：

\begin{equation}
n = \frac{v_{\max}}{s} \times 60 = \frac{500.0}{40.0} \times 60 = 750.0\,\mathrm{r/min}
\end{equation}

\begin{equation}
\omega = \frac{2\pi n}{60} = \frac{2\pi \times 750.0}{60} \approx 78.54\,\mathrm{rad/s}
\end{equation}

式中：
- $n$：电机在稳态最高速度下的额定工作转速，单位为转每分（$\mathrm{r/min}$）；
- $v_{\max}$：平台设定的单轴最高运行线速度，取 $v_{\max} = 500.0\,\mathrm{mm/s} = 0.5\,\mathrm{m/s}$；
- $\omega$：电机输出轴旋转角速度，单位为弧度每秒（$\mathrm{rad/s}$）。

在 $45^\circ$ 对角线极端运动工况下（$v_x = v_{\max}, v_y = v_{\max}$），仅单台电机高速旋转，另一台电机静止。单通道电机需输出双倍带速（$v_A = 2 v_{\max} = 1000.0\,\mathrm{mm/s}, v_B = 0$），对应单电机的极限工作转速 $n_{\mathrm{diag}}$ 与极限角速度 $\omega_{\mathrm{diag}}$ 分别达到：

\begin{equation}
n_{\mathrm{diag}} = \frac{2 v_{\max}}{s} \times 60 = 1500.0\,\mathrm{r/min}
\end{equation}

\begin{equation}
\omega_{\mathrm{diag}} = \frac{2\pi \times 1500.0}{60} \approx 157.08\,\mathrm{rad/s}
\end{equation}

式中：
- $n_{\mathrm{diag}}$：$45^\circ$ 对角线极限工况下单电机工作转速，单位为转每分（$\mathrm{r/min}$）；
- $\omega_{\mathrm{diag}}$：对角线极限工况下单电机旋转角速度，单位为弧度每秒（$\mathrm{rad/s}$）。

## 非惯性阻力精细拆解与加减速动态放大机理

### 各向异性纯惯性加速力与对角线等效质量推导

CoreXY 并联机构的动力学具有显著的方向各向异性特征：
1. **纯 X 轴移动**：电机 A 与电机 B 同速同向旋转，X 轴横梁在机架上保持静止，仅打印头（质量 $m_h = 2.0\,\mathrm{kg}$）在 2 只 MGN9C 滑块支撑下沿横梁导轨加速滑动。
2. **纯 Y 轴移动**：电机 A 与电机 B 同速反向旋转，X 轴横梁与打印头作为一个整体（总质量 $m_h + m_x = 8.0\,\mathrm{kg}$）在两侧 2 只 MGN12C 滑块支撑下沿 Y 轴导轨前后加速移动。
3. **$45^\circ$ 对角线移动**：电机 A 单独高速旋转，电机 B 静止锁死。打印头同时沿 X 轴和 Y 轴合成移动（$a_x = a_{\max}, a_y = a_{\max}$）。

#### 对角线等效质量 $m_{\mathrm{diag}} = \frac{2m_h + m_x}{2} = 5.0\,\mathrm{kg}$ 的严密力学推导

- **第一步：建立终端 X 向与 Y 向的牛顿第二定律方程**
  - X 方向仅打印头加速：$F_x = m_h \cdot a_x = m_h \cdot a_{\max}$；
  - Y 方向横梁与打印头整体加速：$F_y = (m_h + m_x) \cdot a_y = (m_h + m_x) \cdot a_{\max}$。
- **第二步：建立皮带驱动拉力与终端合力的解耦平衡关系**
  根据 CoreXY 环形带闭环张力矢量合成：
  \begin{equation}
  \begin{cases}
  F_x = F_A + F_B \\
  F_y = F_A - F_B
  \end{cases}
  \end{equation}
  将两式左右相加抵消静止的电机 B 皮带拉力 $F_B$：
  \begin{equation}
  F_x + F_y = 2 F_A \implies F_A = \frac{F_x + F_y}{2}
  \end{equation}
- **第三步：代入质量与加速度项推导单电机等效惯性质量**
  \begin{equation}
  F_A = \frac{m_h \cdot a_{\max} + (m_h + m_x) \cdot a_{\max}}{2} = \left(\frac{2m_h + m_x}{2}\right) \cdot a_{\max}
  \end{equation}
  上式括号内的物理质量项即为**电机 A 独立驱动时所感受到的等效惯性质量 $m_{\mathrm{diag}}$**：
  \begin{equation}
  m_{\mathrm{diag}} = \frac{2m_h + m_x}{2} = \frac{2 \times 2.0 + 6.0}{2} = 5.0\,\mathrm{kg}
  \end{equation}

#### 三个方向纯惯性加速力计算结果：

1. **纯 X 轴纯惯性加速力**：
   \begin{equation}
   F_{\mathrm{acc},X} = m_h \cdot a_{\max} = 2.0 \times 20.0 = 40.0\,\mathrm{N}
   \end{equation}
2. **纯 Y 轴纯惯性加速力**：
   \begin{equation}
   F_{\mathrm{acc},Y} = (m_h + m_x) \cdot a_{\max} = (2.0 + 6.0) \times 20.0 = 160.0\,\mathrm{N}
   \end{equation}
3. **$45^\circ$ 对角线纯惯性加速力（单电机通道）**：
   \begin{equation}
   F_{\mathrm{acc,diag}} = m_{\mathrm{diag}} \cdot a_{\max} = 5.0 \times 20.0 = 100.0\,\mathrm{N}
   \end{equation}

式中：
- $F_{\mathrm{acc},X}, F_{\mathrm{acc},Y}, F_{\mathrm{acc,diag}}$：分别为 X 轴、Y 轴及对角线方向的动态纯惯性加速力，单位为牛顿（$\mathrm{N}$）；
- $m_h$：打印头移动部件总质量，取 $m_h = 2.0\,\mathrm{kg}$；
- $m_x$：X 轴横梁及两端滑块组件总质量，取 $m_x = 6.0\,\mathrm{kg}$；
- $m_{\mathrm{diag}}$：$45^\circ$ 对角线单电机等效惯性质量，计算值为 $m_{\mathrm{diag}} = 5.0\,\mathrm{kg}$；
- $a_{\max}$：设定的最大运动加速度，取 $a_{\max} = 20.0\,\mathrm{m/s^2}$。

### 稳态非惯性综合阻力机理分解与导轨中预紧模型 ($F_{\mathrm{res,cruise}}$)

稳态巡航运行阶段（匀速运动，$a = 0$）的非惯性综合阻力由 5 部分构成：
1. **直线导轨中预紧与密封摩擦阻力 $F_{\mathrm{rail}}$**：
   全机平面机构共配置 **4 只中预紧（Z1 预紧）滑块**（X 轴 2 只 MGN9C，双 Y 轴共 2 只 MGN12C）。中预紧使滑块内部滚珠与哥特式滚道处于微弹性过盈状态（$0.02C\sim0.05C$），彻底消除换向背隙并提高动态抗振刚度。
   单个滑块阻力由法向纯滚动摩擦、中预紧接触内应力摩擦及耐高温双唇氟橡胶（FKM）端部密封圈刮屑阻力叠加构成：
   - 2 只 MGN9C 滑块（X 轴）：单只阻力约为 $2.8\,\mathrm{N}$，合计 $F_{\mathrm{guide},X} = 2 \times 2.8 = 5.6\,\mathrm{N}$；
   - 2 只 MGN12C 滑块（Y 轴）：单只阻力约为 $3.2\,\mathrm{N}$，合计 $F_{\mathrm{guide},Y} = 2 \times 3.2 = 6.4\,\mathrm{N}$；
   - 导轨副总摩擦阻力为：
     \begin{equation}
     F_{\mathrm{guide}} = F_{\mathrm{guide},X} + F_{\mathrm{guide},Y} = 5.6\,\mathrm{N} + 6.4\,\mathrm{N} = 12.0\,\mathrm{N}
     \end{equation}
2. **高温风琴防护罩阻力 $F_{\mathrm{bellows}}$**：硅胶涂层织物折痕弹性弯折恢复力与微气压活塞阻力，标称取 $F_{\mathrm{bellows}} = 15.0\,\mathrm{N}$。
3. **高刚性水冷拖链阻力 $F_{\mathrm{chain}}$**：2 根耐压 PTFE 水冷管与加热电缆在导槽内的弯折摩擦阻力，标称取 $F_{\mathrm{chain}} = 12.0\,\mathrm{N}$。
4. **高张力皮带迟滞与 10 惰轮阻力模型 $F_{\mathrm{belt}}$**：
   在初始安装张力 $T_0 = 100.0\,\mathrm{N}$ 下，单回路 5 只惰轮、双回路系统共 10 只惰轮。单只惰轮综合阻力 $\Delta F_i = \Delta F_{\mathrm{hysteresis}} (\text{橡胶弯曲迟滞}) + \Delta F_{\mathrm{bearing}} (\text{轴承径向重载摩擦}) \approx 0.80\,\mathrm{N} + 0.50\,\mathrm{N} = 1.30\,\mathrm{N/只}$：
   \begin{equation}
   F_{\mathrm{belt}} = 10 \times 1.30\,\mathrm{N} = 13.0\,\mathrm{N}
   \end{equation}
5. **装配超静定与偏载阻力 $F_{\mathrm{install}}$**：双 Y 轴平行度公差引起的楔紧力及皮带偏拉力矩附加阻力，标称取 $F_{\mathrm{install}} = 13.0\,\mathrm{N}$。

稳态巡航非惯性总阻力 $F_{\mathrm{res,cruise}}$ 为：
\begin{equation}
F_{\mathrm{res,cruise}} = F_{\mathrm{bellows}} + F_{\mathrm{chain}} + F_{\mathrm{guide}} + F_{\mathrm{belt}} + F_{\mathrm{install}} = 15.0 + 12.0 + 12.0 + 13.0 + 13.0 = 65.0\,\mathrm{N}
\end{equation}

式中：
- $F_{\mathrm{res,cruise}}$：稳态匀速巡航阶段运动平台克服的非惯性机械总阻力，单位为牛顿（$\mathrm{N}$）；
- $F_{\mathrm{guide}}$：2 只 MGN9C 与 2 只 MGN12C 中预紧滑块密封摩擦总阻力，取 $F_{\mathrm{guide}} = 12.0\,\mathrm{N}$；
- $F_{\mathrm{belt}}$：高张力同步带系统经 10 只惰轮的综合迟滞损耗与轴承阻力总和，单位为牛顿（$\mathrm{N}$）；
- $T_0$：同步带安装初始预紧张力，取 $T_0 = 100.0\,\mathrm{N}$。

### 加减速瞬态动态阻力非线性放大机理 ($K_{\mathrm{dyn}}$)

在 $a_{\max} = 20.0\,\mathrm{m/s^2}$（约 $2.04\,\mathrm{G}$）高动态加减速瞬态阶段，机械阻力产生显著放大，主要物理成因包括：
1. **惯性力矩引起的导轨法向力重分配**：打印头质心与导轨面存在高度力臂 $h \approx 45\,\mathrm{mm}$。加速瞬间水平惯性力产生倾覆力矩 $M_{\mathrm{pitch}} = m_h \cdot a \cdot h$，使 MGN9C 滑块前后排滚珠接触载荷产生转移（$\Delta N = m_h a h / L_{\mathrm{spacing}}$）。根据滚珠 Hertz 接触理论，中预紧滑块重载侧滚珠形变与密封圈受挤压后摩擦增量远大于轻载侧减量，导致导轨滑动阻力瞬时激增。
2. **换向零速穿越时的 Stribeck 边界润滑突变**：在拐弯换向点，速度瞬态穿越 $v \to 0$。润滑脂动压油膜瞬时破裂，滚珠与滚道表面粗糙微观凹凸体直接咬合，摩擦状态由流体润滑跌入边界润滑，静摩擦系数飙升至动摩擦的 3~5 倍。
3. **管线动态附加力**：充液水冷管线与风琴罩自身具有质量（拖链及管内液体约 $1.2\,\mathrm{kg}$），在高速加减速时产生附加惯性反作用力与弯折弹性阻抗。

工程上引入动态摩擦放大系数 $K_{\mathrm{dyn}} = 1.30$，加减速瞬态的实际综合机械阻力 $F_{\mathrm{res,dyn}}$ 计算为：
\begin{equation}
F_{\mathrm{res,dyn}} = K_{\mathrm{dyn}} \cdot F_{\mathrm{res,cruise}} = 1.30 \times 65.0 = 84.5\,\mathrm{N}
\end{equation}

各工况在加减速瞬间的切向总需求推力峰值分别为：
\begin{align}
F_{\mathrm{total},X} &= F_{\mathrm{acc},X} + F_{\mathrm{res,dyn}} = 40.0 + 84.5 = 124.5\,\mathrm{N} \\
F_{\mathrm{total},Y} &= F_{\mathrm{acc},Y} + F_{\mathrm{res,dyn}} = 160.0 + 84.5 = 244.5\,\mathrm{N} \\
F_{\mathrm{total,diag}} &= F_{\mathrm{acc,diag}} + F_{\mathrm{res,dyn}} = 100.0 + 84.5 = 184.5\,\mathrm{N}
\end{align}

式中：
- $K_{\mathrm{dyn}}$：加减速动态摩擦放大系数，取 $K_{\mathrm{dyn}} = 1.30$；
- $F_{\mathrm{res,dyn}}$：加减速瞬态阶段的综合非惯性阻力，单位为牛顿（$\mathrm{N}$）；
- $F_{\mathrm{total},X}, F_{\mathrm{total},Y}, F_{\mathrm{total,diag}}$：分别为 X 轴、Y 轴及对角线加速瞬态系统所需的切向总驱动力峰值，单位为牛顿（$\mathrm{N}$）。

## 计入机械效率 $\eta$ 的电机负载扭矩、RMS 与转动惯量推导

引入同步带机械传动效率 $\eta_{\mathrm{belt}} = 0.95$（95%），推导电机轴端驱动转矩。

### 各工况动态输出力矩计算

1. **稳态巡航持续转矩（单电机分担）**：
   \begin{equation}
   T_L = \frac{(F_{\mathrm{res,cruise}} / 2) \cdot r}{\eta_{\mathrm{belt}}} = \frac{32.5 \times (6.366 \times 10^{-3})}{0.95} \approx 0.218\,\mathrm{N\cdot m}
   \end{equation}
2. **纯 X 轴加速峰值转矩（单电机对称出力）**：
   \begin{equation}
   T_{\mathrm{peak},X} = \frac{(F_{\mathrm{total},X} / 2) \cdot r}{\eta_{\mathrm{belt}}} = \frac{62.25 \times (6.366 \times 10^{-3})}{0.95} \approx 0.417\,\mathrm{N\cdot m}
   \end{equation}
3. **纯 Y 轴加速峰值转矩（单电机对称出力，全载基准）**：
   \begin{equation}
   T_{\mathrm{peak},Y} = \frac{(F_{\mathrm{total},Y} / 2) \cdot r}{\eta_{\mathrm{belt}}} = \frac{122.25 \times (6.366 \times 10^{-3})}{0.95} \approx 0.820\,\mathrm{N\cdot m}
   \end{equation}
4. **$45^\circ$ 对角线加速极限转矩（单电机独立出力全载工况）**：
   \begin{equation}
   T_{\mathrm{peak\_worst}} = \frac{F_{\mathrm{total,diag}} \cdot r}{\eta_{\mathrm{belt}}} = \frac{184.5 \times (6.366 \times 10^{-3})}{0.95} \approx 1.236\,\mathrm{N\cdot m}
   \end{equation}
   若考虑极端最不利包络（单电机独立承担 Y 向全部 $8\,\mathrm{kg}$ 加速），单机峰值转矩上限为 $T_{\mathrm{peak\_worst,max}} = \frac{244.5 \times (6.366 \times 10^{-3})}{0.95} \approx 1.639\,\mathrm{N\cdot m}$。

式中：
- $T_L$：稳态巡航阶段单电机克服机械阻力所需持续保持力矩，单位为牛·米（$\mathrm{N\cdot m}$）；
- $T_{\mathrm{peak},X}, T_{\mathrm{peak},Y}, T_{\mathrm{peak\_worst}}$：分别为纯 X 轴、纯 Y 轴及对角线加速工况下单电机输出轴端的峰值力矩，单位为牛·米（$\mathrm{N\cdot m}$）；
- $\eta_{\mathrm{belt}}$：同步带系统传动机械效率，取 $\eta_{\mathrm{belt}} = 0.95$。

### 选型安全转矩门槛与均方根转矩 (RMS)

引入电机安全系数 $K = 1.75$（补偿高速矩频特性下垂、高温磁退化及 Jerk 冲击）：
\begin{align}
T_{\mathrm{req}} &= K \cdot T_{\mathrm{peak},Y} = 1.75 \times 0.820 \approx 1.434\,\mathrm{N\cdot m} \\
T_{\mathrm{peak\_req}} &= K \cdot T_{\mathrm{peak\_worst,max}} = 1.75 \times 1.639 \approx 2.868\,\mathrm{N\cdot m}
\end{align}

在典型加减速运动周期（加速 $20\%$、匀速巡航 $60\%$、减速 $20\%$）中，减速制动力矩 $T_{\mathrm{dec},Y} = |(F_{\mathrm{acc},Y} - F_{\mathrm{res,dyn}})/2| \cdot r / \eta_{\mathrm{belt}} \approx 0.253\,\mathrm{N\cdot m}$，电机连续运行的等效均方根热负荷转矩 $T_{\mathrm{rms}}$ 为：
\begin{equation}
T_{\mathrm{rms}} = \sqrt{\frac{T_{\mathrm{peak},Y}^2 \cdot 0.2 + T_L^2 \cdot 0.6 + T_{\mathrm{dec},Y}^2 \cdot 0.2}{1.0}} \approx 0.428\,\mathrm{N\cdot m}
\end{equation}

式中：
- $T_{\mathrm{req}}$：计入安全系数后的单电机选型额定转矩门槛值，单位为牛·米（$\mathrm{N\cdot m}$）；
- $T_{\mathrm{peak\_req}}$：对角线极端全载加速工况下的选型峰值转矩校验门槛值，单位为牛·米（$\mathrm{N\cdot m}$）；
- $T_{\mathrm{rms}}$：连续往复打印运行周期中的等效均方根热负荷转矩，单位为牛·米（$\mathrm{N\cdot m}$）；
- $K$：电机转矩设计安全系数，取 $K = 1.75$。

### 各向异性负载转动惯量折算与惯量匹配比

不同运动方向折算至单电机输出轴端的等效负载转动惯量分别为：
\begin{align}
J_{L,X} &= \frac{1}{2} m_h r^2 = \frac{1}{2} \times 2.0 \times (0.006366)^2 \approx 0.405 \times 10^{-4}\,\mathrm{kg\cdot m^2} = 0.405\,\mathrm{kg\cdot cm^2} \\
J_{L,Y} &= \frac{1}{2} (m_h + m_x) r^2 = \frac{1}{2} \times 8.0 \times (0.006366)^2 \approx 1.621 \times 10^{-4}\,\mathrm{kg\cdot m^2} = 1.621\,\mathrm{kg\cdot cm^2} \\
J_{L,\mathrm{diag}} &= \frac{2m_h + m_x}{4} r^2 = \frac{2 \times 2.0 + 6.0}{4} \times (0.006366)^2 \approx 1.013\,\mathrm{kg\cdot cm^2}
\end{align}
选用 57 步进电机（转子惯量 $J_{\mathrm{rotor}} = 0.48\,\mathrm{kg\cdot cm^2} = 480\,\mathrm{g\cdot cm^2}$），X 轴惯量比 $\lambda_X = 0.405 / 0.48 \approx 0.84 \le 1.0$；最重载 Y 轴惯量比 $\lambda_Y = 1.621 / 0.48 \approx 3.38$（直驱推荐 $\lambda \le 3 \sim 5$），直驱状态下动态抗扰性能优异。

式中：
- $J_{L,X}, J_{L,Y}, J_{L,\mathrm{diag}}$：分别为 X 轴、Y 轴及对角线工况折算至单电机的等效负载转动惯量，单位为千克·平方厘米（$\mathrm{kg\cdot cm^2}$）；
- $J_{\mathrm{rotor}}$：电机转子自身固有转动惯量，取 $J_{\mathrm{rotor}} = 0.48\,\mathrm{kg\cdot cm^2}$；
- $\lambda_X, \lambda_Y$：系统负载惯量与电机转子惯量匹配比，无量纲。

## 脉冲当量与电气停止精度 $\delta$ 理论校核

### 微步脉冲当量分辨率 ($\delta_{\mathrm{pulse}}$)

在 $1.8^\circ$ 步距角与 16 微步细分驱动配置下，单脉冲对应理论物理位移 $\delta_{\mathrm{pulse}}$ 为：
\begin{equation}
\delta_{\mathrm{pulse}} = \frac{s}{\left(\frac{360^\circ}{\theta_{\mathrm{step}}}\right) \cdot N_{\mathrm{micro}}} = \frac{40.0\,\mathrm{mm}}{200 \times 16} = 0.0125\,\mathrm{mm/step} = 12.50\,\mu\mathrm{m/step}
\end{equation}

式中：
- $\delta_{\mathrm{pulse}}$：控制器发出单个驱动微步脉冲时执行器的理论物理位移分辨率，单位为微米每步（$\mu\mathrm{m/step}$）；
- $\theta_{\mathrm{step}}$：步进电机物理整步步距角，取 $\theta_{\mathrm{step}} = 1.8^\circ$（对应整步 200 步/转）；
- $N_{\mathrm{micro}}$：驱动器微步细分数，取 $N_{\mathrm{micro}} = 16$ 细分。

### 开环电气停止精度 ($\delta_{\mathrm{elec}}$)

两相混合式步进电机单步电气角度固有误差为 $\pm 5\%$。由于定转子极齿的周期性几何对称性，**该停位误差在每转 200 个整步位置间不产生逐级累积**，末端执行器开环静态停位精度 $\delta_{\mathrm{elec}}$ 为：
\begin{equation}
\delta_{\mathrm{elec}} = \pm \left(\frac{\theta_{\mathrm{step}} \cdot \mathrm{Err}_{\mathrm{step}}}{360^\circ}\right) \cdot s = \pm \left(\frac{1.8^\circ \times 0.05}{360^\circ}\right) \times 40.0\,\mathrm{mm} = \pm 0.010\,\mathrm{mm} = \pm 10.00\,\mu\mathrm{m}
\end{equation}

式中：
- $\delta_{\mathrm{elec}}$：开环步进电机在整步定位点的最大静态电气停止精度误差，单位为微米（$\mu\mathrm{m}$）；
- $\mathrm{Err}_{\mathrm{step}}$：单步步距角固有误差百分比，标称取 $\pm 5\%$。

## 选型结论与方案对比

\begin{table}[htbp]
\centering
\caption{驱动电机方案性能与选型对比表}
\label{tbl:motor_compare}
\begin{tabular}{lccccp{4.2cm}}
\toprule
\textbf{电机类型与规格} & \textbf{额定扭矩} & \textbf{峰值扭矩} & \textbf{额定转速} & \textbf{转子惯量} & \textbf{适用性评估与选型建议} \\
\midrule
57 步进 (NEMA 23, 2.5 N$\cdot$m) & $1.80\,\mathrm{N\cdot m}$ & $2.50\,\mathrm{N\cdot m}$ & $800\,\mathrm{rpm}$ & $0.48\,\mathrm{kg\cdot cm^2}$ & 需 48V 供电抑制高速矩频衰减，对角线峰值裕量充沛 \\
40 法兰低压伺服 (100W, 48V) & $0.32\,\mathrm{N\cdot m}$ & $0.96\,\mathrm{N\cdot m}$ & $3000\,\mathrm{rpm}$ & $0.05\,\mathrm{kg\cdot cm^2}$ & 惯量极小响应快，全速恒扭矩输出，需配合 1:2 减速 \\
60 法兰交流伺服 (200W, 220V) & $0.64\,\mathrm{N\cdot m}$ & $1.91\,\mathrm{N\cdot m}$ & $3000\,\mathrm{rpm}$ & $0.22\,\mathrm{kg\cdot cm^2}$ & 直驱满足峰值 $2.87\,\mathrm{N\cdot m}$ 需求，动态抗扰能力最强 \\
\bottomrule
\end{tabular}
\end{table}

# Z 轴垂直升降机构动力学建模与选型计算

## 核心选型指标与负载特性计算结果汇总

Z 轴滚珠丝杠垂直传动系统的动力学与选型计算结果如表 4 所示。

\begin{table}[htbp]
\centering
\caption{Z 轴驱动电机核心负载特性与选型校核指标汇总表}
\label{tbl:z_summary}
\begin{tabular}{llcp{6.8cm}}
\toprule
\textbf{动力学校核指标} & \textbf{符号} & \textbf{计算数值及单位} & \textbf{工程定义与选型要求} \\
\midrule
电机最高工作转速 & $n_z$ & $360.0\,\mathrm{r/min}$ & $v_{z\max} = 30\,\mathrm{mm/s}$ 时的丝杠工作转速 \\
加速上升最不利轴向力 & $F_{z\_\mathrm{axial}}$ & $212.15\,\mathrm{N}$ & 垂直加速上升瞬态克服重力、惯性与导轨摩擦的总载荷 \\
稳态上升持续提升转矩 & $T_{z\_\mathrm{cruise}}$ & $0.148\,\mathrm{N\cdot m}$ & 匀速上升时克服重力与导轨摩擦力的持续保持扭矩 \\
加速上升理论提升转矩 & $T_z$ & $0.1876\,\mathrm{N\cdot m}$ & 垂直向上加速瞬态克服重力、惯性与摩擦的总驱动转矩 \\
选型设计安全转矩 & $T_{z\_\mathrm{req}}$ & $0.375\,\mathrm{N\cdot m}$ & 计入安全系数 $K_z=2.0$ 后的电机选型额定转矩门槛 \\
总等效负载转动惯量 & $J_{z,\mathrm{total}}$ & $0.398\,\mathrm{kg\cdot cm^2}$ & 质量折算($0.095$) + 丝杠($0.253$) + 联轴器($0.05$) \\
系统惯量匹配比 & $\lambda_z$ & $0.83$ & 相对 57 步进 ($0.48\,\mathrm{kg\cdot cm^2}$) 的惯量比 ($\le 1.0$) \\
垂直微步脉冲当量 & $\delta_{z\_\mathrm{pulse}}$ & $1.5625\,\mu\mathrm{m/step}$ & 16 细分下单脉冲对应的垂直微步位移 \\
垂直开环电气停止精度 & $\delta_{z\_\mathrm{elec}}$ & $\pm 1.25\,\mu\mathrm{m}$ & 单步 $\pm 5\%$ 误差下的垂直静态停位误差 \\
机构静态自锁判据 & $\gamma \text{ vs } \varphi$ & $\gamma=5.86^\circ \gg \varphi\approx0.57^\circ$ & 完全不可自锁，必须配置 DC 24V 断电安全制动抱闸 \\
\bottomrule
\end{tabular}
\end{table}

## 初始设计与环境工况参数

Z 轴采用 1605 精密滚珠丝杠副直连驱动，初始设计参数如表 5 所示。

\begin{table}[htbp]
\centering
\caption{Z 轴（滚珠丝杠升降）初始设计与环境参数表}
\label{tbl:z_params}
\begin{tabular}{llcp{7.5cm}}
\toprule
\textbf{参数名称} & \textbf{符号} & \textbf{取值与单位} & \textbf{参数定义及工程选取依据} \\
\midrule
滚珠丝杠公称导程 & $P_h$ & $5.0\,\mathrm{mm}$ ($0.005\,\mathrm{m}$) & 较小导程兼顾提升分辨率与静态自锁安全性 \\
滚珠丝杠公称外径 & $d$ & $16.0\,\mathrm{mm}$ & 选用 1605 规格丝杠，保证长行程受压工况下的抗弯刚度 \\
丝杠有效螺纹长度 & $l$ & $500.0\,\mathrm{mm}$ & 对应垂直有效成型行程与两端轴承支撑固定间距 \\
丝杠传动机械效率 & $\eta$ & $0.90$ ($90\%$) & 精密研磨滚珠丝杠正向传动效率典型值 \\
Z 轴最大垂直加速度 & $a_{z\max}$ & $3.0\,\mathrm{m/s^2}$ & 满足变层厚快速跳步及网格调平动态响应 \\
Z 轴最大升降速度 & $v_{z\max}$ & $30.0\,\mathrm{mm/s}$ & 快速归零与层间升降最大稳态线速度 \\
热床移动部件总质量 & $M_z$ & $15.0\,\mathrm{kg}$ & 含铸铝加热基板、硅胶加热垫、高温保温层与支撑型材 \\
导轨密封与垂直预紧阻力 & $F_{z\_\mathrm{guide}}$ & $20.0\,\mathrm{N}$ & 双侧 MGN15 导轨 4 只滑块的高温密封圈与预紧摩擦力 \\
导轨微型滚珠摩擦系数 & $\mu_{z\mathrm{guide}}$ & $0.005$ & MGN15 精密微型直线导轨滚动摩擦系数 \\
Z 轴步进物理步距角 & $\theta_{z\mathrm{step}}$ & $1.8^\circ$ & 两相混合式步进电机固有物理步距角 \\
Z 轴微步驱动细分数 & $N_{z\mathrm{micro}}$ & $16$ 细分 & 硬件微步细分数配置 \\
Z 轴安全系数 & $K_z$ & $1.8 \sim 2.0$ & 滚珠丝杠导程角大不可自锁，保证加减速与断电不滑坠 \\
\bottomrule
\end{tabular}
\end{table}

## 垂直轴向受力平衡与提升转矩推导

在 Z 轴加速上升过程中，电机需克服垂直重力、向上加速惯性力及导轨导向摩擦阻力，总等效垂直轴向载荷 $F_{z\_\mathrm{axial}}$ 为：

\begin{equation}
F_{z\_\mathrm{axial}} = M_z \cdot (g + a_{z\max}) + F_{z\_\mathrm{guide}} = 15.0 \times (9.81 + 3.0) + 20.0 = 212.15\,\mathrm{N}
\label{eq:fz_axial}
\end{equation}

式中：
- $F_{z\_\mathrm{axial}}$：Z 轴加速上升瞬间丝杠承受的垂直总轴向载荷峰值，单位为牛顿（$\mathrm{N}$）；
- $M_z$：热床及升降移动部件总质量，取 $M_z = 15.0\,\mathrm{kg}$；
- $g$：重力加速度常数，取 $g = 9.81\,\mathrm{m/s^2}$；
- $a_{z\max}$：Z 轴最大垂直加速度，取 $a_{z\max} = 3.0\,\mathrm{m/s^2}$；
- $F_{z\_\mathrm{guide}}$：垂直导向双侧导轨密封及预紧摩擦阻力，取 $F_{z\_\mathrm{guide}} = 20.0\,\mathrm{N}$。

根据螺旋传动力学关系，计入正向传动效率 $\eta = 0.90$，将垂直轴向力转换为丝杠轴端驱动力矩 $T_z$：

\begin{equation}
T_z = \frac{F_{z\_\mathrm{axial}} \cdot P_h}{2\pi \eta} = \frac{212.15 \times 0.005}{2\pi \times 0.90} \approx 0.1876\,\mathrm{N\cdot m}
\label{eq:tz_screw}
\end{equation}

引入安全系数 $K_z = 2.0$：
\begin{equation}
T_{z\_\mathrm{req}} = K_z \cdot T_z = 2.0 \times 0.1876 \approx 0.375\,\mathrm{N\cdot m}
\end{equation}

式中：
- $T_z$：Z 轴加速上升时丝杠轴端的理论驱动力矩，单位为牛·米（$\mathrm{N\cdot m}$）；
- $P_h$：滚珠丝杠公称导程，取 $P_h = 5.0\,\mathrm{mm} = 0.005\,\mathrm{m}$；
- $\eta$：滚珠丝杠正向传动效率，取 $\eta = 0.90$；
- $K_z$：垂直提升机构安全系数，取 $K_z = 2.0$；
- $T_{z\_\mathrm{req}}$：计入安全系数后的 Z 轴电机选型额定转矩门槛值，单位为牛·米（$\mathrm{N\cdot m}$）。

## 丝杠转动惯量折算与惯量匹配推导

Z 轴电机轴端的总等效转动惯量 $J_{z,\mathrm{total}}$ 由移动质量等效惯量 $J_{mz}$、丝杠钢轴固有转动惯量 $J_{\mathrm{screw}}$ 及联轴器惯量 $J_{\mathrm{coup}}$ 叠加构成：
\begin{align}
J_{mz} &= M_z \left(\frac{P_h}{2\pi}\right)^2 \times 10^4 = 15.0 \times \left(\frac{0.005}{2\pi}\right)^2 \times 10^4 \approx 0.095\,\mathrm{kg\cdot cm^2} \\
J_{\mathrm{screw}} &= \frac{1}{2} \left[\rho_{\mathrm{steel}} \pi \left(\frac{d}{2}\right)^2 l\right] \left(\frac{d}{2}\right)^2 \times 10^4 = \frac{\pi \cdot 7850 \times 0.5 \times (0.008)^4}{2} \times 10^4 \approx 0.253\,\mathrm{kg\cdot cm^2} \\
J_{\mathrm{coup}} &\approx 0.050\,\mathrm{kg\cdot cm^2}
\end{align}

总等效负载惯量 $J_{z,\mathrm{total}} = 0.095 + 0.253 + 0.050 = 0.398\,\mathrm{kg\cdot cm^2} = 397.5\,\mathrm{g\cdot cm^2}$。选用 57 步进电机（$J_{\mathrm{rotor}} = 0.48\,\mathrm{kg\cdot cm^2}$），惯量匹配比 $\lambda_z = 0.398 / 0.48 \approx 0.83 \le 1.0$，满足高精度垂直定位标准。

式中：
- $J_{mz}$：热床移动部件直线质量折算至丝杠轴端的等效转动惯量，单位为千克·平方厘米（$\mathrm{kg\cdot cm^2}$）；
- $J_{\mathrm{screw}}$：1605 滚珠丝杠钢轴本体的固有转动惯量，单位为千克·平方厘米（$\mathrm{kg\cdot cm^2}$）；
- $J_{\mathrm{coup}}$：膜片联轴器固有转动惯量，取 $J_{\mathrm{coup}} = 0.050\,\mathrm{kg\cdot cm^2}$；
- $\rho_{\mathrm{steel}}$：丝杠合金结构钢材料密度，取 $\rho_{\mathrm{steel}} = 7850.0\,\mathrm{kg/m^3}$；
- $d$：滚珠丝杠公称外径，取 $d = 16.0\,\mathrm{mm} = 0.016\,\mathrm{m}$；
- $l$：丝杠有效螺纹长度，取 $l = 500.0\,\mathrm{mm} = 0.5\,\mathrm{m}$；
- $J_{z,\mathrm{total}}$：折算至 Z 轴电机轴端的总等效负载转动惯量，单位为千克·平方厘米（$\mathrm{kg\cdot cm^2}$）；
- $\lambda_z$：Z 轴系统负载转动惯量与电机转子惯量比，无量纲。

## 滚珠丝杠摩擦角 $\mu$、升角 $\gamma$ 与失电自锁失效机理

滚珠丝杠螺旋升角（导程角）$\gamma$ 计算为：
\begin{equation}
\gamma = \arctan\left(\frac{P_h}{\pi d_m}\right) = \arctan\left(\frac{5.0}{\pi \times 15.5}\right) \approx 5.86^\circ
\end{equation}
滚珠丝杠副为滚动摩擦，摩擦系数 $\mu \approx 0.005 \sim 0.010$，当量摩擦角 $\varphi = \arctan(\mu) \approx 0.29^\circ \sim 0.57^\circ$。显然满足：
\begin{equation}
\gamma \gg \varphi
\end{equation}
传动完全可逆，逆向传动效率高达 $85\%\sim90\%$。在系统断电瞬态，热床将在 $147.15\,\mathrm{N}$ 重力作用下反推丝杠高速坠落。因此，Z 轴驱动电机必须集成 **DC 24V 断电电磁抱闸制动器**（保持力矩 $\ge 1.5 T_z \approx 0.60\,\mathrm{N\cdot m}$，制动响应时间 $<30\,\mathrm{ms}$）。

式中：
- $\gamma$：滚珠丝杠螺旋升角（导程角），单位为度（$^\circ$）；
- $d_m$：滚珠中心节圆直径，取 $d_m \approx 15.5\,\mathrm{mm}$；
- $\varphi$：滚动摩擦当量摩擦角，单位为度（$^\circ$）；
- $\mu$：滚珠与滚道间滚动摩擦系数，取 $\mu = 0.005 \sim 0.010$。

## Z 轴脉冲当量与垂直电气停止精度 $\delta_z$ 校核

在 16 微步细分驱动配置下，Z 轴单脉冲垂直位移当量 $\delta_{z\_\mathrm{pulse}}$ 为：
\begin{equation}
\delta_{z\_\mathrm{pulse}} = \frac{P_h}{\left(\frac{360^\circ}{\theta_{z\mathrm{step}}}\right) \cdot N_{z\mathrm{micro}}} = \frac{5.0\,\mathrm{mm}}{200 \times 16} = 0.0015625\,\mathrm{mm/step} = 1.5625\,\mu\mathrm{m/step}
\end{equation}

单步 $\pm 5\%$ 固有电气步距角误差对应的垂直停位误差 $\delta_{z\_\mathrm{elec}}$ 为：
\begin{equation}
\delta_{z\_\mathrm{elec}} = \pm \left(\frac{1.8^\circ \times 0.05}{360^\circ}\right) \times 5.0\,\mathrm{mm} = \pm 0.00125\,\mathrm{mm} = \pm 1.25\,\mu\mathrm{m}
\end{equation}
表明垂直方向的物理定位停止精度达到 $\pm 1.25\,\mu\mathrm{m}$，远优于 $50\,\mu\mathrm{m}\sim200\,\mu\mathrm{m}$ 的常规分层厚度控制要求。

式中：
- $\delta_{z\_\mathrm{pulse}}$：Z 轴单脉冲对应的垂直微步位移当量，单位为微米每步（$\mu\mathrm{m/step}$）；
- $\delta_{z\_\mathrm{elec}}$：Z 轴开环步进电机的静态电气停止精度误差，单位为微米（$\mu\mathrm{m}$）；
- $\theta_{z\mathrm{step}}$：Z 轴步进电机步距角，取 $\theta_{z\mathrm{step}} = 1.8^\circ$；
- $N_{z\mathrm{micro}}$：Z 轴驱动微步细分数，取 $N_{z\mathrm{micro}} = 16$ 细分。

## 选型结论

综合考虑垂直提升力矩需求（$T_{z\_\mathrm{req}} = 0.375\,\mathrm{N\cdot m}$）、低速大扭矩特性及断电防坠安全性，推荐选用 **57 系列混合式步进电机（额定保持转矩 $\ge 1.2\,\mathrm{N\cdot m}$，尾端集成失电电磁抱闸）** 或 **40 法兰 50W/100W 交流伺服电机（带电磁制动抱闸）**。
