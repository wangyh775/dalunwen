# -*- coding: utf-8 -*-
import re

with open('latex/chapters/chapter1.tex', 'rb') as f:
    content = f.read().decode('utf-8')

sec1_humanized = r'''\section{研究背景与意义}

\subsection{高性能材料FFF打印的工程需求}

熔融沉积成形（Fused Filament Fabrication, FFF）作为一种材料挤出增材制造（MEX）技术，打破了传统模具对复杂拓扑结构与内部空心结构的加工限制，在工业制造领域得到了广泛应用\cite{zanjanijamFusedFilamentFabrication2020}。随着航空航天轻量化件、生物医疗植入物及高端装备制造对材料耐极端环境性能的要求提高，常规工程塑料（如PA、PC）以及通用塑料（如PLA、ABS）在耐热极限、力学强度和化学稳定性上的短板日益凸显。

以聚醚醚酮（PEEK）、聚醚酰亚胺（PEI）为代表的高性能特种工程塑料，其主链中引入了刚性苯环与柔性醚键/酰亚胺键，赋予了材料极高的比强度、耐辐射性、自润滑性与耐化学腐蚀性能\cite{duaApplications3DPrintedPEEK2021}。在航空航天领域，PEEK和PEI复合材料被用于替代传统铝合金和钛合金制造轻量化支架及风道件，显著降低飞行器自重；在生物医疗领域，PEEK的弹性模量（3.7~4.0 GPa）接近人类皮质骨，能有效缓解传统金属植入物导致的“应力遮蔽”效应。然而，PEEK等材料硬度高、热导率低，采用切削、铣削等减材加工时刀具磨损严重，且材料去除率常超80\%，造成极大的成本浪费。利用FFF增材制造实现PEEK/PEI复杂件的高效近净成形，具有直接的工程应用价值。

但这类聚合物特有的分子结构对FFF成形装备的热管理能力与工艺控制提出了极高的物理约束。以半结晶聚合物PEEK为例，其玻璃化转变温度（$T_g$）为$143^{\circ}\mathrm{C}$，熔点（$T_m$）达$343^{\circ}\mathrm{C}$\cite{esmailPEEKBest3D2021}。为保证高分子链段充分熔融流动及跨界面缠结重组，喷头工作温度需高达$380\sim500^{\circ}\mathrm{C}$。同时，半结晶聚合物在冷却结晶过程中体积收缩明显，若成形腔体温度过低，沉积层急剧冷却，不仅分子链来不及扩散而削弱层间结合力，还会累积巨大的各向异性残余热应力，诱发制件翘曲、剥离开裂甚至脱床失效\cite{gaoFusedFilamentFabrication2021}。因此，构建能维持$150\sim200^{\circ}\mathrm{C}$的高温封闭腔体与热床，实现全域热平衡调控与高精度挤出闭环，是突破特种工程塑料3D打印瓶颈的核心工程需求。

\subsection{高温FFF打印装备与控制系统面临的关键瓶颈}

将低温通用FFF技术向极端高温打印跨越，装备开发与控制系统面临着商业设备价格昂贵且系统封闭、开源固件算力不足以及热-力物理缺陷三重瓶颈。

首先，商业高温3D打印装备存在高昂的“经济成本”与“私有技术黑箱”壁垒。目前能满足PEEK/PEI打印要求（喷头$\ge500^{\circ}\mathrm{C}$、热床$\ge150^{\circ}\mathrm{C}$、腔室$\ge120^{\circ}\mathrm{C}$）的设备普遍售价高昂。表~\ref{tab:market-compare}整理了市场主流机型的调研数据：远铸FUNMAT PRO 610HT、BigRep ALTRA 280等工业级大型设备售价在100万至150万元人民币；一迈MAGIC-HT-MAX、兴秀ibridger i341等中型设备售价在20万至40万元；即便 CreatBot PEEK-300、佰韧BR-PEEK-4040等紧凑型商业机售价也达11万至15万元。如此高的成本限制了高温3D打印在科研院所及中小企业的推广。更关键的是，商业设备普遍采用私有封闭固件，PID参数、驱动时序和底层传感数据对用户完全封锁，无法接入自定义传感器或嵌入高级控制算法，难以作为开展控制理论研究的科研平台。

\begin{table}[htbp]
  \centering
  \caption{主流商业高温FFF 3D打印机与本论文系统对比}
  \label{tab:market-compare}
  \small
  \begin{tabularx}{\textwidth}{l c c c >{\raggedright\arraybackslash}X}
    \toprule
    \textbf{设备机型 / 方案} & \textbf{参考售价} & \textbf{喷头/热床/腔室温度} & \textbf{控制系统架构} & \textbf{开放性与算法扩展能力} \\
    \midrule
    远铸 FUNMAT PRO 610HT & ~150万元 & 500°C / 300°C / 50°C & 商业私有伺服 & 封闭黑箱，无法修改算法或接入传感器 \\
    德国 BigRep ALTRA 280 & 100万元+ & 450°C / 180°C / 180°C & 商业工业级系统 & 封闭系统，硬件与软件均不可扩展 \\
    一迈 MAGIC-HT-MAX & ~40万元 & 500°C / 200°C / 150°C & STM32 + RK3588 (Marlin二次开发) & 商业定制，固件封闭，无法运行高级控制算法 \\
    兴秀 ibridger i341 & 20~30万元 & 440°C / 160°C / 125°C & ARM Cortex M3 + RK3288 & 商业封闭，无法提取高频数据或实现闭环 \\
    佰韧科技 BR-PEEK-4040 & 15.8万元 & 450°C / 120°C / 120°C & 商业集成控制板 & 封闭黑箱，无法修改底层控制策略 \\
    CreatBot PEEK-300 & 11.9万元 & 480°C / 200°C / 120°C & ATmega2560 (Marlin) & 8位MCU算力受限，无MPC/EKF算法支持 \\
    \midrule
    \textbf{本文设计系统} & \textbf{低成本开源} & \textbf{500°C / 200°C / 200°C} & \textbf{Klipper (RK3588 + STM32H7)} & \textbf{完全开源开放，支持EKF-NMPC温控与双传感闭环} \\
    \bottomrule
  \end{tabularx}
\end{table}

其次，开源控制固件面临“算力瓶颈与高温适配空白”。传统开源3D打印机多采用Marlin或Repetier等运行在单颗微控制器（MCU，如ATmega2560或普通STM32）上的单板固件。由于MCU算力有限，在处理高频脉冲与运动插补的同时，无法实时运行非线性模型预测控制（NMPC）、扩展卡尔曼滤波（EKF）等高复杂度算法。虽然Klipper固件采用了“上位机Linux+下位机MCU”的计算与执行分离架构，但官方社区版主要面向低温桌面级打印机，缺乏针对500°C水冷热端、200°C气凝胶隔热腔体、22路全域温场及共位差分挤出力传感器的硬件适配与固件支持。

最后，高温打印跨越了复杂的“热-力-流”多物理场耦合，面临着严峻的物理控制难题：
\begin{enumerate}[label=(\arabic*)]
    \item \textbf{高温热端与腔体的高精度热管理困境}：在$400^{\circ}\mathrm{C}$以上高温工况下，热端辐射与强迫对流热损失呈非线性剧增；动态挤出时常温丝材吸热造成变流量热耗散，传统PID极易产生温度下冲或超调\cite{gaoFusedFilamentFabrication2021}，引发未充分熔融堵头或高分子热降解。同时，大尺寸腔体内三维流场与温度场分布不均，导致制件局部冷却速率失控，诱发翘曲变形与层间剥离。
    \item \textbf{高温高黏度熔体的动态挤出不稳定}：PEEK/PEI熔体具备高黏度与剪切变稀非牛顿流体特性\cite{serdecznyExperimentalAnalyticalStudy2020a}。狭长热端流道内数兆帕的熔体阻力要求进给电机提供极大推力，进给丝材的弹性形变与熔腔可压缩性使得“进给-挤出”存在严重的动态响应迟滞。在拐角变速或回退丝工况下，易发生送丝齿轮打滑磨丝、欠挤出或过挤出，破坏制件尺寸精度。
\end{enumerate}

\subsection{研究切入点与研究意义}

针对商业设备昂贵封闭、开源固件算力不足以及高温热-力控制瓶颈三大难题，本文搭建了一套基于Klipper分布式架构的高温FFF 3D打印机硬件实机平台，并围绕控制系统设计与挤出稳定性开展研究，其必要性与切入点体现在两个同等重要的维度：

在\textbf{控制系统设计维度}：为打破商业高价封闭设备的壁垒并克服开源单板固件的算力限制，本文基于RK3588上位机与STM32H7下位机构建了四层分布式控制架构，结合CAN总线工具板与48V/24V双电压隔离供电设计，搭建了一套低成本、高扩展性、全参数可调的开源高温FFF打印机实机平台。该平台集成了500°C水冷热端、200°C强迫热风自循环腔体、22路全域温度传感及共位差分挤出力传感器，为后续高级控制算法的部署与挤出工艺研究奠定了硬件与软件框架。

在\textbf{挤出稳定性研究维度}：针对高温热端大热惯性与高黏度熔体动态迟滞难题，本文建立了热端三节点热网络模型，提出了EKF-NMPC非线性模型预测控制算法，实现了喷头温度$\pm1^{\circ}\mathrm{C}$的无超调调控；建立了腔体三维流热耦合CFD模型与局域等效加权温控策略；开展了PEEK/PEI高温材料挤出力-速度流变特性实验，建立了基于力/流量双传感的挤出闭环控制方案，提升了高温打印的挤出稳定性与成形质量。

综上所述，本研究的学术理论意义在于揭示了高温热端传热与高黏度聚合物动态挤出的物理响应机制，建立了EKF-NMPC与双传感闭环控制理论；工程实用意义在于提供了一套高性价比、全开放的高温FFF打印机整机控制系统解决方案，为国产特种工程塑料增材制造装备的高精度控制与产业化应用提供了工程验证与实物支撑。'''

idx_start = content.find(r'\section{研究背景与意义}')
idx_end = content.find(r'\section{国内外研究现状}')

if idx_start != -1 and idx_end != -1:
    new_content = content[:idx_start] + sec1_humanized + '\n\n' + content[idx_end:]
    with open('latex/chapters/chapter1.tex', 'wb') as f:
        f.write(new_content.encode('utf-8'))
    print('Successfully applied humanizer-zh and fixed table in latex/chapters/chapter1.tex')
else:
    print('Error: Could not locate section markers')
