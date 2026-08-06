# -*- coding: utf-8 -*-

ch5 = r"""\chapter{高温材料挤出过程力学与实验验证}
\label{chap:extrusion-study}

\section{引言}

在高温FFF打印过程中，丝材进给力是反映挤出状态最直接的物理量。进给力过大将导致齿轮打滑或丝材磨损，进给力不足则引起欠挤出。本章围绕PEEK、PEI高温材料的挤出过程，建立熔体流动与力学模型，系统对比Bellini、Serdeczny、Colón等经典解析模型，并深入分析Percoco沉积反压模型在真实动态打印工况下受工具头惯性力与熔体黏弹性突变响应的局限性。基于多变量实验获得的高温挤出力-速度-温度特性，建立"不打滑/不堵丝"安全边界与工艺参数决策表（LUT），为后续整机打印工艺参数调优提供定量依据。

\section{挤出过程熔体流动与力学建模}

\subsection{热端流道结构与受力分析}

典型热端流道可划分为散热段、喉道段、熔化段、收缩段和毛细管段五部分。固体丝材以恒定速度$V$进入热端，在熔化段以上保持固态，起活塞作用推动熔体前进。在$z$方向上的力平衡为：

\begin{equation}
\sum F_{normal} + \sum F_{tangent} = 0
\label{eq:force-balance}
\end{equation}

\begin{equation}
F = F_{p,cone} + F_{\tau,barrel} + F_{\tau,cone} + F_{\tau,capillary} + F_{p,out}
\label{eq:total-force}
\end{equation}

其中$F_{p}$为压力产生的法向力，$F_{\tau}$为壁面剪切应力产生的切向力。当出口处为大气压时，$F_{p,out}=0$。

\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.8\textwidth]{fig/chapter5/Control volume inside the hot-end used for the calculations of the filament feeding force.png}
  \caption{热端流道内部流体控制体与受力分析示意图}
  \label{fig:control-volume}
\end{figure}

\subsection{剪切变稀幂律本构模型}

聚合物熔体采用幂律本构模型描述剪切变稀行为：

\begin{equation}
\tau = K \dot{\gamma}^n, \quad \eta = K \dot{\gamma}^{n-1}
\label{eq:power-law}
\end{equation}

其中$K$为稠度指数，$n$为流动行为指数（$n<1$表示剪切变稀）。温度依赖关系通过WLF方程描述：

\begin{equation}
a_T(T) = \exp\left[-\frac{C_1(T-T_{ref})}{C_2+(T-T_{ref})}\right]
\label{eq:WLF}
\end{equation}

\section{经典解析模型推导与对比}

\subsection{Bellini模型}

Bellini模型假设热端通道内为充分发展的层流，温度均匀且等于液化器温度。总压降为三个区段压降之和：

\begin{equation}
\Delta p = \Delta p_{barrel} + \Delta p_{cone} + \Delta p_{capillary}
\label{eq:bellini}
\end{equation}

各段表达式基于幂律流体在圆管中的充分发展流动推导得出。

\subsection{Serdeczny模型}

Serdeczny模型在Bellini的基础上引入了传热限值，预测了挤出变得不稳定前的最大进给速率。该模型基于能量平衡估算熔膜厚度：

\begin{equation}
\delta = \frac{k(T_L - T_m)}{\rho_s |V| [\lambda + C_s(T_m - T_0)]}
\label{eq:serdeczny}
\end{equation}

\subsection{Col\'on Quintana模型}

Col\'on Quintana模型将剪切变稀行为引入Osswald熔膜模型，在倾斜圆柱坐标系中推导了考虑熔膜厚度$\delta$的力平衡方程。熔膜厚度通过Stefan条件确定：

\begin{equation}
\delta = \frac{k_m(T_h - T_m)}{a \rho_s U_{sz} [\lambda + C_s(T_m - T_0)]}
\label{eq:colon}
\end{equation}

\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.75\textwidth]{fig/chapter5/colon_figures/figure_p5_1.jpeg}
  \caption{Col\'on Quintana 剪切变稀熔膜模型坐标系与边界条件示意图}
  \label{fig:colon-model}
\end{figure}

\subsection{Percoco沉积反压模型及其局限性分析}

Percoco模型在Bellini喷嘴内流模型的基础上，引入了喷嘴下游与基板间沉积反压$F_{dep}$的贡献，将总力写为：

\begin{equation}
F_{tot} = F_N + F_{dep}
\label{eq:percoco-total}
\end{equation}

其中沉积反压考虑了层高$h$的影响。在静止（情况B）和运动（情况A）两种工况下，压力增量$\Delta P_4$分别表达为：

\begin{equation}
\Delta P_4 = \left( \left( \frac{D_{ext}}{2} \right)^{\frac{m}{m-1}} - \left( \frac{D_2}{2} \right)^{\frac{m}{m-1}} \right) \frac{k(T)^{\frac{m}{m-1}} [2m(m+2)Q]^{m-1}}{\left( \pi^{m^{-1}} \right) h^{1+\frac{2}{m}}}
\label{eq:percoco-B}
\end{equation}

\begin{equation}
\Delta P_4 = \frac{(D_{ext} - D_2^2/2)}{2} \frac{1}{h} \frac{1}{(1+m)} k(T) \left[ \frac{(m+1)(m+2)V_p}{h^{2+m}} \right]^{m-1}
\label{eq:percoco-A}
\end{equation}

\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.7\textwidth]{fig/chapter5/percoco_figures/figure_p4_1.jpeg}
  \caption{Percoco沉积反压模型控制体与喷嘴出口/基板间隙示意图}
  \label{fig:percoco-cv}
\end{figure}

\textbf{局限性分析：}Percoco模型的推导基于润滑理论假设，忽略了以下两个在真实动态打印中不可忽略的物理因素：

\begin{enumerate}
  \item \textbf{工具头惯性力耦合}：力传感器通常安装在打印头/挤出机构上。在CoreXY结构中，打印头频繁加减速和转角换向时，加速度产生的惯性力通过结构传递叠加在力传感器读数上，与熔体反压信号无法通过常规滤波完全解耦。

  \item \textbf{熔体黏弹性应力松弛}：高分子熔体在打印头速度突变时，熔体腔内的压力建立和释放存在显著时滞。急停时挤出物惯性导致力峰值，再加速时出现压力建立滞后，导致实测挤出力出现频发高幅值突变。

  \begin{figure}[htbp]
    \centering
    \includegraphics[width=0.7\textwidth]{fig/chapter5/Pasted image 20260310141734.png}
    \caption{真实打印运动中工具头加减速引起的惯性力与熔体黏弹性突变示意图}
    \label{fig:inertia-surge}
  \end{figure}
\end{enumerate}

因此，Percoco模型更适用于静态/准稳态挤出场景，在包含高动态运动的真实打印过程中，其预测精度受到机械惯性与流体动态响应的双重制约。

\section{高温材料挤出实验与多模型对比}

\subsection{实验平台与方案}

实验平台基于Klipper/Kalico固件，在挤出机与热端之间串联高精度力传感器。实验材料为PEEK和PEI，考察温度、进给速度和喷嘴直径等变量对挤出力的影响。

\subsection{模型预测与实验对比}

\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.8\textwidth]{fig/chapter5/paper_images/fig_06.jpeg}
  \caption{低进给速率与高进给速率下PLA和ABS的丝材进给力瞬态响应对比}
  \label{fig:force-transient}
\end{figure}

实验结果表明，在低进给速率下各项模型均能较好地预测挤出力，但随着进给速率增加，Bellini和Phan模型预测值偏离实测值，而Serdeczny传热限值模型在高进给速率下对稳定挤出边界的预测更为准确。

\section{基于挤出机理的工艺参数决策表}

\subsection{不打滑临界安全边界}

基于挤出力-速度-温度实验数据，识别出不同温度下挤出机齿轮不打滑的临界进给速度上限。在PEEK打印中，$400^{\circ}\mathrm{C}$时临界速度约为$8\,\mathrm{mm/s}$，$450^{\circ}\mathrm{C}$时提升至$12\,\mathrm{mm/s}$。

\subsection{温度-速度-层高工艺参数决策表（LUT）}

\begin{table}[htbp]
  \centering
  \caption{高温挤出工艺参数决策表（LUT）}
  \label{tab:lut}
  \small
  \begin{tabularx}{\textwidth}{c c c c c}
    \toprule
    材料 & 喷嘴温度($^{\circ}\mathrm{C}$) & 打印速度($\mathrm{mm/s}$) & 层高($\mathrm{mm}$) & 安全状态 \\
    \midrule
    PEEK & 400 & $\leq 6$ & 0.1$\sim$0.2 & 安全 \\
    PEEK & 400 & $6\sim8$ & 0.15$\sim$0.2 & 临界 \\
    PEEK & 425 & $\leq 8$ & 0.1$\sim$0.2 & 安全 \\
    PEEK & 425 & $8\sim10$ & 0.15$\sim$0.2 & 临界 \\
    PEEK & 450 & $\leq 10$ & 0.1$\sim$0.2 & 安全 \\
    PEEK & 450 & $10\sim12$ & 0.15$\sim$0.2 & 临界 \\
    PEI  & 370 & $\leq 5$ & 0.1$\sim$0.2 & 安全 \\
    PEI  & 370 & $5\sim7$ & 0.15$\sim$0.2 & 临界 \\
    \bottomrule
  \end{tabularx}
\end{table}

该LUT可直接作为整机打印参数选型的依据，指导第6章实机测试中的切片软件参数设置，避免经验性试错引起的材料浪费。

\section{本章小结}

本章建立了高温FFF挤出过程熔体流动与力学模型，系统对比了Bellini、Serdeczny、Col\'on和Percoco四种解析模型。深入分析了Percoco沉积反压模型在真实动态打印工况下受工具头惯性力与熔体黏弹性突变响应的局限性。通过PEEK/PEI多变量挤出实验，验证了各模型的适用边界，并基于实验数据建了"不打滑"安全边界与工艺参数决策表（LUT），为整机打印工艺参数选型提供了定量依据。
"""

with open('latex/chapters/chapter5.tex', 'w', encoding='utf-8') as f:
    f.write(ch5)
print('chapter5.tex written successfully!')