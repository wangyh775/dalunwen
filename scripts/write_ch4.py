# -*- coding: utf-8 -*-

ch4 = r"""\chapter{成型腔体温度场建模与闭环控制}
\label{chap:chamber-control}

\section{引言}

在PEEK、PEI等高性能聚合物的熔融沉积成形过程中，大尺寸封闭成型腔体内的温度场分布不均和系统热惯性较大是导致打印件翘曲变形、层间剥离及结晶度衰减的关键因素。传统的加热热床方案在Z轴方向存在严重的辐射与传导衰减，难以维持零件上部的温度稳定性。为此，本章设计了一种基于对称式外部加热腔强迫热风自循环系统，建立三维非稳态流热耦合计算流体动力学（CFD）模型，分析腔内流场与温度场的空间分布演化规律。在此基础上，提出基于壁面多点静态加权的局域等效温度估算模型，结合双门限打印放行机制与PID闭环控制算法，实现打印成型核心区域温度的精准调控。

\section{强迫热风自循环腔体系统与传感器排布}

\subsection{硬件方案与强迫对流循环}

为消除传统热床方案在Z轴方向的传热衰减，本系统舍弃加热热床，采用对称式外部加热腔强迫对流自循环架构作为成型腔内的唯一热源。系统由中央的主打印舱（$500\,\mathrm{mm}\times500\,\mathrm{mm}\times500\,\mathrm{mm}$）和两侧对称的外部加热腔组成，最外层包覆气凝胶绝热保温材料。位于主打印舱底部两侧回风道处的循环风扇产生负压，将舱底冷空气抽入两侧加热腔；空气流经垂直排列的加热元件被高效加热后，从顶部送风口喷入主打印舱，向下流动与打印件及平台发生强迫对流换热，形成闭环空气自循环。硬件方案如图~\ref{fig:chamber-hardware}所示。

\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.8\textwidth]{fig/chapter4/加热方案.png}
  \caption{强迫热风自循环腔体结构与对流循环示意图}
  \label{fig:chamber-hardware}
\end{figure}

\subsection{传感器隐藏式排布方案}

为避免传感器探头及引线在高温高频往复运动中产生物理干涉与热疲劳断线，本设计在腔体十二个角落位置固定布置K型热电偶，探头距离相邻壁面$10\,\mathrm{mm}$。传感器在高度方向分为上、中、下三层（分别对应腔体高度的96\%、50\%和4\%处），每层4个传感器对称排布在水平面四角，如图~\ref{fig:sensor-array}所示。该方案完全避开了打印头运行轨迹，实现了多路温度信号的稳定并行采集。

\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.75\textwidth]{fig/chapter4/传感器排布.png}
  \caption{12路K型热电偶空间隐藏式角部排布示意图}
  \label{fig:sensor-array}
\end{figure}

\section{腔体流体传热三维CFD数值模拟}

\subsection{控制方程与网格划分}

建立三维非稳态流动与传热耦合数学模型。空气热传导过程中的控制能量方程可表示为：

\begin{equation}
\frac{\partial (\rho E)}{\partial t} + \nabla \cdot (\vec{v}(\rho E + p)) = \nabla \cdot (k_{eff} \nabla T - \sum_j h_j \vec{J}_j + (\bar{\bar{\tau}}_{eff} \cdot \vec{v})) + S_h
\label{eq:cfd-energy}
\end{equation}

采用两方程湍流模型求解紊流流动。利用Ansys Fluent进行有限元网格划分，提取内部空气流体域，网格总数为599,013个，正交质量达到0.75。加热管表面设定为300$^{\circ}\mathrm{C}$，底部风扇设定为等效动量源。CFD仿真工作流如图~\ref{fig:cfd-workflow}所示。

\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.8\textwidth]{fig/chapter4/cfd仿真.png}
  \caption{三维非稳态流热耦合CFD仿真工作流}
  \label{fig:cfd-workflow}
\end{figure}

\subsection{空间温度场与热流场分布特征}

稳态工况下的不同截面仿真结果如图~\ref{fig:cfd-sections}所示。

\begin{figure}[htbp]
  \centering
  \begin{subfigure}[b]{0.32\textwidth}
    \includegraphics[width=\textwidth]{fig/chapter4/截面一仿真结果.png}
    \caption{上层进风口截面}
  \end{subfigure}
  \hfill
  \begin{subfigure}[b]{0.32\textwidth}
    \includegraphics[width=\textwidth]{fig/chapter4/截面二仿真结果.png}
    \caption{中段截面}
  \end{subfigure}
  \hfill
  \begin{subfigure}[b]{0.32\textwidth}
    \includegraphics[width=\textwidth]{fig/chapter4/截面三仿真结果.png}
    \caption{下层回风口截面}
  \end{subfigure}
  \caption{不同水平截面下的热流场温度分布数值仿真结果}
  \label{fig:cfd-sections}
\end{figure}

仿真结果表明，在上层进风口截面，空气主流温度稳定在$221^{\circ}\mathrm{C}$左右；中段截面平均温度过渡至$215^{\circ}\mathrm{C}$；底部回风口截面衰减至$210^{\circ}\mathrm{C}$。12个壁面监测点数值分布在$210\sim221^{\circ}\mathrm{C}$范围内，最大空间温差为$10.23^{\circ}\mathrm{C}$，波动幅度仅占最高工作温度的4.87\%，表现出极佳的空间温度均匀性。

\section{壁面多点静态加权局域等效温度估算模型}

\subsection{模型推导与加权分配}

考虑到半结晶聚合物层间结合的物理窗口局限于当前沉积层及其下方有限层内，控制系统需关注的是打印核心区（喷嘴随动局域空间）的实际温度。

基于CFD仿真得出的稳态小温域线性耦合特征，建立与控制器解耦的静态加权估计模型：

\begin{equation}
T_e = \sum_{i=1}^{12} w_i T_i
\label{eq:weighted-temp-general}
\end{equation}

利用腔体水平对称先验，将12个权重因子简化为上、中、下三层静态权重$w_u$、$w_m$和$w_l$（满足$w_u + w_m + w_l = 1$）：

\begin{equation}
T_e = \frac{w_u}{4} \sum_{j=1}^{4} T_{u,j} + \frac{w_m}{4} \sum_{j=1}^{4} T_{m,j} + \frac{w_l}{4} \sum_{j=1}^{4} T_{l,j}
\label{eq:weighted-temp-three-layer}
\end{equation}

通过最小二乘法对全高度数据进行整体回归，解出全局最优静态权重分配。局域预测区域示意如图~\ref{fig:prediction-area}所示。

\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.75\textwidth]{fig/chapter4/模型预测区域说明.png}
  \caption{基于打印热端下方局域的预测区域示意图}
  \label{fig:prediction-area}
\end{figure}

\subsection{双门限打印放行机制}

为抑制冷腔预热初期的非稳态加权估算误差，设计双门限打印放行机制：
\begin{enumerate}
  \item **目标温度满足**：等效温度 $T_e(t)$ 达到目标打印温度并持续锁定数秒；
  \item **流场成型确认**：上下层温差 $\Delta T_{ul} = |\bar{T}_u(t) - \bar{T}_l(t)|$ 收敛至允许阈值（$\Delta T_{ul} \le 1.5 \times 10.23^{\circ}\mathrm{C}$），证明强迫对流循环已稳定建立。
\end{enumerate}

\section{腔体闭环温度控制实验与分析}

加权估算温度$T_e$作为虚拟反馈量输入带积分饱和抑制的PID控制器，调节双侧外部加热腔固态继电器PWM占空比及风扇风速。

\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.85\textwidth]{fig/chapter4/generated/response_curve_1500x750.png}
  \caption{腔体加权等效PID闭环控制响应与中心实测对比曲线}
  \label{fig:chamber-response}
\end{figure}

实验表明，加权等效温控系统在660s内使成型局域温度稳定在$200^{\circ}\mathrm{C}$以上，预热时间显著缩短；在冷空气扰动下，等效温度超调控制在$\pm2^{\circ}\mathrm{C}$以内，中心探头实测温度与估算值的拟合误差小于5\%。

\section{本章小结}

本章针对高温FFF大尺寸封闭腔体设计了强迫热风自循环加热方案，建立了三维流热耦合CFD模型，阐明了腔内稳态下最大空间温差仅为$10.23^{\circ}\mathrm{C}$（占最高工作温度4.87\%）的流热场分布规律。提出了基于12角部节点的壁面多点静态加权局域等效温度估算模型与双门限放行机制，结合PID闭环控制，实现了成型核心区温度在660s内快速预热与$\pm 2^{\circ}\mathrm{C}$的精确稳定，为高性能材料的低应力成形提供了可靠的环境热保障。
"""

with open('latex/chapters/chapter4.tex', 'w', encoding='utf-8') as f:
    f.write(ch4)
print('chapter4.tex written successfully!')
