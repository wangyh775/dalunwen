# -*- coding: utf-8 -*-

with open('latex/chapters/chapter1.tex', 'rb') as f:
    content = f.read().decode('utf-8')

sec1 = r'''\section{研究背景与意义}

\subsection{高性能材料FFF打印的工程需求}

熔融沉积成形（Fused Filament Fabrication, FFF）作为材料挤出增材制造技术的典型代表，凭借其材料利用率高、无需复杂模具及能够直接成形复杂拓扑结构的优势，在工业制造领域得到了广泛应用\cite{zanjanijamFusedFilamentFabrication2020}。随着航空航天、生物医疗和高端装备制造等领域对结构件轻量化、耐高温及生物相容性要求的不断提高，常规特种工程塑料（如聚酰胺PA、聚碳酸酯PC）及通用塑料（如PLA、ABS）在耐热性、机械强度和化学稳定性方面的局限渐趋明显。以聚醚醚酮（PEEK）、聚醚酰亚胺（PEI）为代表的高性能热塑性聚合物，凭借其极高的比强度、出色的耐辐射与耐腐蚀性能，成为替代铝合金、钛合金等金属结构件的最佳候选材料之一\cite{duaApplications3DPrintedPEEK2021}。

然而，高性能聚合物的分子结构特征对其FFF成形装备的热管理能力与工艺控制提出了极其苛刻的要求。以半结晶聚合物PEEK为例，其玻璃化转变温度（$T_g$）高达$143^{\circ}\mathrm{C}$，熔点（$T_m$）达$343^{\circ}\mathrm{C}$\cite{esmailPEEKBest3D2021}。为实现高分子链段的充分流动与跨界面扩散重组，挤出热端最高工作温度需达到$380\sim500^{\circ}\mathrm{C}$。同时，为抑制大尺寸薄壁件在快速冷却过程中的剧烈体积收缩与热应力集中，构建高温封闭成形腔体并维持$150\sim200^{\circ}\mathrm{C}$的热环境成为确保层间粘结强度与控制结晶度的关键物理条件。因此，研发能够稳定工作于高温环境、具备全域热平衡调控与高精度熔体挤出闭环能力的高温FFF打印装备，是突破特种工程塑料增材制造技术瓶颈的迫切工程需求。

\subsection{高温FFF打印面临的关键问题}

与低温材料打印相比，高温FFF打印过程跨越了高粘度高分子流变学、非稳态传热学以及多轴高动态运动学，其设备研发与控制过程面临以下三大核心技术难题：

\begin{enumerate}[label=(\arabic*)]
    \textbf{\item 热端与腔体的高精度热管理困境}：在$400^{\circ}\mathrm{C}$以上的高温工况下，热端向外界环境的热辐射与强迫对流热损失显著剧增，呈现高度的非线性与大热惯性特征。动态挤出过程中，常温丝材连续进入熔腔吸热会导致显著的变流量热耗散，传统PID控制算法极易产生剧烈的温度下冲与超调\cite{gaoFusedFilamentFabrication2021}，引发材料未充分熔融堵头或高温热降解。此外，大尺寸成形腔体内的流场与温度场分布不均，极易导致制件局部冷却速率不一致，从而诱发严重的翘曲变形与层间开裂。

    \textbf{\item 高温高粘度熔体的动态挤出不稳定}：PEEK、PEI等熔体具有高黏度与显著的剪切变稀非牛顿流体特性\cite{serdecznyExperimentalAnalyticalStudy2020a}。在狭长热端流道内，高熔体阻力要求进给电机提供极大的推力，进给丝材的弹性形变与熔腔可压缩性使得“进给-挤出”过程存在严重的动态响应迟滞。当打印速度频繁变迁或回退丝时，常发生进给齿轮打滑、耗材磨损断裂以及过挤出/欠挤出等现象，严重破坏打印质量。

    \textbf{\item 控制系统算力瓶颈与开源硬件可扩展性矛盾}：传统开源3D打印固件（如Marlin等）受限于单片机（MCU）算力，无法实时运行高级模型预测控制（MPC）算法与复杂流体/应力补偿模型；而现有的工业级高温3D打印设备大多系统封闭、工艺参数不可调且成本高昂，难以作为基础科研与算法验证的开发平台。
\end{enumerate}

\subsection{研究意义}

针对上述关键技术难题，本文搭建了一套基于Klipper固件分布式架构的高温FFF 3D打印机硬件实机平台，并围绕热端传热建模、成形腔体温度场加权控制以及高温熔体挤之力学与闭环控制开展深入研究，其研究意义体现在理论与工程两个层面：

在\textbf{理论学术层面}，建立热端三节点热网络模型与扩展卡尔曼滤波-非线性模型预测控制（EKF-NMPC）温控框架，揭示了高温热端非线性热动态响应特征；建立了基于强迫热风自循环的三维腔体流热耦合CFD模型与局域等效加权温控策略；探讨了PEEK/PEI材料在动态挤出工况下的力学响应规律与双传感闭环调控机制，丰富了材料挤出增材制造的控制理论体系。

在\textbf{工程实用层面}，基于“上位机Linux+下位机MCU”的协同架构，实现了低成本、高扩展性、多传感融合的高温3D打印控制系统设计。实机测试成功实现了PEEK与PEI高质量零件的稳定打印，打破了国外商用封闭设备的技术垄断，为国产高性能材料增材制造装备的高精度控制与产业化应用提供了坚实的工程验证与实物支撑。
'''

idx_start = content.find(r'\section{研究背景与意义}')
idx_end = content.find(r'\section{国内外研究现状}')

if idx_start != -1 and idx_end != -1:
    new_content = content[:idx_start] + sec1 + '\n\n' + content[idx_end:]
    with open('latex/chapters/chapter1.tex', 'wb') as f:
        f.write(new_content.encode('utf-8'))
    print('Successfully replaced section 1.1 in latex/chapters/chapter1.tex')
else:
    print('Error: Could not locate sections in file')
