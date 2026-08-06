# -*- coding: utf-8 -*-

with open('latex/chapters/chapter1.tex', 'rb') as f:
    content = f.read().decode('utf-8')

sec1_expanded = r'''\section{研究背景与意义}

\subsection{高性能材料FFF打印的工程需求}

熔融沉积成形（Fused Filament Fabrication, FFF）作为材料挤出增材制造（Material Extrusion Additive Manufacturing, MEX）技术的典型代表，凭借其材料利用率高、无需高成本模具、能够直接成形复杂空心及拓扑优化结构的独特优势，已从最初的快速原型制造（Rapid Prototyping）跨越发展为直接数字制造（Direct Digital Manufacturing）的重要手段\cite{zanjanijamFusedFilamentFabrication2020}。随着航空航天、生物医疗、轨道交通及高端装备制造等领域对结构件轻量化、耐极端环境及生物相容性要求的日益苛刻，常规工程塑料（如聚酰胺PA、聚碳酸酯PC）及通用塑料（如PLA、ABS）在耐热极限、机械拉伸/弯曲强度以及化学稳定性方面的物理局限渐趋明显。

以聚醚醚酮（Polyether Ether Ketone, PEEK）、聚醚酰亚胺（Polyetherimide, PEI/ULTEM）为代表的高性能特种热塑性聚合物，凭借其主链中刚性苯环与柔性醚键/酮键/酰亚胺键构成的独特化学结构，展现出极高的比强度、卓越的耐辐射性、自润滑性与耐化学腐蚀性能\cite{duaApplications3DPrintedPEEK2021}。在航空航天领域，PEEK和PEI复合材料被广泛用于替代传统铝合金和钛合金制造轻量化支架、风道和舱内结构件，在保证力学强度的同时显著降低飞行器自重；在生物医疗领域，PEEK的弹性模量（3.7~4.0 GPa）与人类皮质骨极其接近，能够有效避免传统金属植入物引起的“应力遮蔽”（Stress Shielding）效应，成为个性化骨科植入物与颅骨修补件的最佳替代材料。然而，传统减材制造（如铣削、车削）在加工PEEK等高硬度特种工程塑料时，不仅刀具磨损剧烈、加工成本高昂，且材料去除率往往高达80%以上，造成极大的原料浪费。引入FFF增材制造技术实现PEEK/PEI复杂结构的高效近净成形，具有巨大的工程应用价值。

然而，高性能聚合物特有的分子链结构对其FFF成形装备的热管理能力与工艺控制提出了极其苛刻的物理约束。以半结晶聚合物PEEK为例，其玻璃化转变温度（$T_g$）高达$143^{\circ}\mathrm{C}$，熔点（$T_m$）达到$343^{\circ}\mathrm{C}$\cite{esmailPEEKBest3D2021}。为实现高分子链段在热端流道内的充分熔融流动以及沉积后熔珠跨界面的分子链缠结重组，挤出喷头最高工作温度需维持在$380\sim500^{\circ}\mathrm{C}$的极高区间。同时，半结晶聚合物在由熔融态向固态冷却结晶过程中存在显著的体积收缩。若成形环境温度过低，沉积层将经历急剧的非稳态热传导与剧烈冷却，这不仅会导致高分子链段来不及扩散重组而严重削弱层间结合强度，更会在制件内部累积巨大的各向异性残余热应力，诱发大尺寸薄壁制件的翘曲变形、剥离开裂乃至脱床失效\cite{gaoFusedFilamentFabrication2021}。因此，构建能够维持$150\sim200^{\circ}\mathrm{C}$的高温封闭成形腔体与$150\sim200^{\circ}\mathrm{C}$的高温热床，维持全域热平衡环境，是保证高性能材料成形质量的物理硬约束。综上所述，研发能够稳定工作于极端高温环境、具备全域热平衡精细调控与高精度熔体挤出闭环能力的高温FFF打印装备，是突破特种工程塑料增材制造技术瓶颈的迫切工程需求。

\subsection{高温FFF打印装备与控制系统面临的关键瓶颈}

尽管高性能材料FFF打印具有广阔的应用前景，但将低温通用打印技术向极端高温打印跨越的过程中，装备开发与控制系统面临着来自“市场商业壁垒”、“开源算力瓶颈”以及“热-力物理缺陷”三重维度的关键技术瓶颈。

首先，商业高温3D打印装备面临严重的“高成本与技术黑箱”壁垒。目前市场上能够满足PEEK/PEI打印需求（喷头$\ge500^{\circ}\mathrm{C}$、热床$\ge150^{\circ}\mathrm{C}$、腔室$\ge120^{\circ}\mathrm{C}$）的高温FFF打印设备普遍售价高昂。如表~\ref{tab:market-compare}的市场调研数据所示，工业级大型高温设备（如上海远铸FUNMAT PRO 610HT、BigRep ALTRA 280）参考售价高达100万至150万元人民币；中型工业级设备（如一迈MAGIC-HT-MAX、兴秀ibridger i341）售价也在20万至40万元之间；即便是紧凑型商业机（如CreatBot PEEK-300、佰韧BR-PEEK-4040），其售价亦高达11万至15万元。如此昂贵的设备成本严重制约了高温3D打印技术在高校科研院所及中小型企业中的普及。更严重的是，商业设备普遍采用私有封闭的固件与控制器，系统参数（如PID控制参数、电机驱动时序、底层传感器数据）对用户完全黑箱，无法接入自定义的多路传感器，更无法嵌入高级控制算法，难以作为开展控温与挤出闭环理论研究的科研平台。

\begin{table}[htbp]
  \centering
  \caption{主流商业高温FFF 3D打印机与本论文系统参数与成本对比}
  \label{tab:market-compare}
  \small
  \begin{tabularx}{\textwidth}{l c c c >{\raggedright\arraybackslash}X}
    \toprule
    \textbf{设备机型 / 方案} & \textbf{参考售价} & \textbf{喷头/热床/腔室最高温度} & \textbf{控制系统架构与固件} & \textbf{系统开放性与算法扩展能力} \\
    \midrule
    上海远铸 FUNMAT PRO 610HT & ~150万元 & 500°C / 300°C / 50°C & 商业私有伺服控制系统 & 封闭黑箱，参数不可调，无法接入自定义算法 \\
    德国 BigRep ALTRA 280 & 100万元+ & 450°C / 180°C / 180°C & 商业工业级控制系统 & 封闭系统，专有闭环，硬件与软件均不可扩展 \\
    一迈 MAGIC-HT-MAX & ~40万元 & 500°C / 200°C / 150°C & STM32F4 + RK3588 (Marlin二次开发) & 商业定制，固件封闭，无法运行外部高级预测控制 \\
    兴秀 ibridger i341 & 20~30万元 & 440°C / 160°C / 125°C & ARM Cortex M3 + RK3288 & 商业封闭控制 & 无法提取高频实时状态或实现双传感闭环 \\
    佰韧科技 BR-PEEK-4040 & 15.8万元 & 450°C / 120°C / 120°C & 商业集成控制板 & 封闭黑箱，无法修改底层控制策略 \\
    CreatBot PEEK-300 & 11.9万元 & 480°C / 200°C / 120°C & ATmega2560 (开源Marlin) & 半开放，但8位单片机算力极度受限，无MPC/EKF支持 \\
    \midrule
    \textbf{本文设计系统} & \textbf{低成本开源} & \textbf{500°C / 200°C / 200°C} & \textbf{Klipper (RK3588 Host + STM32H7 MCU)} & \textbf{完全开源开放，支持EKF-NMPC温控、CFD加权与力/流量双传感闭环} \\
    \bottomrule
  \end{tabularx}
\end{table}

其次，开源控制固件存在严重的“算力瓶颈与高温适配空白”。传统开源3D打印机多采用Marlin或Repetier等运行在单颗微控制器（MCU，如ATmega2560或普通STM32F1/F4）上的单板固件。由于单片机算力极其有限，在处理高频脉冲生成与运动插补的同时，无法实时运行非线性模型预测控制（NMPC）、扩展卡尔曼滤波（EKF）以及流场加权计算等高复杂度算法。此外，修改Marlin固件参数需重新编译刷写，调试繁琐。虽然近年来出现的Klipper固件采用了“上位机Linux+下位机MCU”的计算与执行分离架构，但官方社区版Klipper主要面向低温桌面级打印机，缺乏针对500°C水冷热端、200°C气凝胶隔热腔体、22路全域分布温场以及共位差分挤出力传感器的系统级硬件适配与功能支持。

最后，高温打印过程跨越了复杂的“热-力-流”多物理场耦合，面临着严峻的物理控制瓶颈：
\begin{enumerate}[label=(\arabic*)]
    \item \textbf{高温热端与大尺寸腔体的高精度热管理困境}：在$400^{\circ}\mathrm{C}$以上高温工况下，热端向环境的热辐射与强迫对流热损失呈高度非线性变化；动态挤出时常温丝材吸热造成变流量热耗散，传统PID控制极易产生剧烈温度下冲或超调\cite{gaoFusedFilamentFabrication2021}，引发未充分熔融堵头或高分子热降解。同时，大尺寸高温腔体内三维流场与温度场分布不均，导致制件局部冷却速率失控，诱发严重的翘曲变形与层间剥离。
    \item \textbf{高温高黏度熔体的动态挤出不稳定}：PEEK/PEI熔体具备高黏度与剪切变稀非牛顿流体特性\cite{serdecznyExperimentalAnalyticalStudy2020a}。狭长热端流道内高达数兆帕的熔体阻力要求进给电机提供极大的推力，进给丝材的弹性形变与熔腔可压缩性使得“进给-挤出”存在严重的动态响应迟滞。在拐角变速或回退丝工况下，极易发生送丝齿轮打滑磨丝、欠挤出或过挤出，严重破坏制件尺寸精度与致密性。
\end{enumerate}

\subsection{研究切入点与研究意义}

针对商业设备高昂封闭、开源固件算力不足以及高温热-力控制瓶颈三大核心难题，本文搭建了一套基于Klipper分布式架构的高温FFF 3D打印机硬件实机平台，并围绕控制系统设计与挤出稳定性开展深入研究，其研究必要性与切入点体现在“打印机控制系统设计”与“挤出稳定性研究”两个同等重要的维度：

在\textbf{控制系统设计维度}：为打破国外商业高价封闭设备的壁垒并克服开源单板固件的算力限制，本文基于RK3588上位机与STM32H7下位机构建了四层分布式控制架构，结合CAN总线工具板与48V/24V双电压隔离供电设计，成功搭建了一套低成本、高扩展性、全参数可调的开源高温FFF打印机实机平台。该平台集成了500°C水冷热端、200°C强迫热风自循环腔体、22路全域温度传感及共位差分挤出力传感器，为后续高级控制算法的部署与挤出工艺研究奠定了统一的硬件与软件框架。

在\textbf{挤出稳定性研究维度}：针对高温热端大热惯性与高黏度熔体动态迟滞难题，本文建立了热端三节点热网络模型，提出了EKF-NMPC非线性模型预测控制算法，实现了喷头温度$\pm1^{\circ}\mathrm{C}$的高精度无超调调控；建立了腔体三维流热耦合CFD模型与局域等效加权温控策略；开展了PEEK/PEI高温材料挤出力-速度流变特性实验，建立了基于力/流量双传感的挤出闭环控制方案，显著提升了高温打印的挤出稳定性与成形质量。

综上所述，本研究的学术理论意义在于揭示了高温热端传热与高黏度聚合物动态挤出的物理响应机制，建立了EKF-NMPC与双传感闭环控制理论；工程实用意义在于提供了一套高性价比、全开放的高温FFF打印机整机控制系统解决方案，为国产特种工程塑料增材制造装备的高精度控制与产业化应用提供了坚实的工程验证与实物支撑。'''

idx_start = content.find(r'\section{研究背景与意义}')
idx_end = content.find(r'\section{国内外研究现状}')

if idx_start != -1 and idx_end != -1:
    new_content = content[:idx_start] + sec1_expanded + '\n\n' + content[idx_end:]
    with open('latex/chapters/chapter1.tex', 'wb') as f:
        f.write(new_content.encode('utf-8'))
    print('Successfully expanded section 1.1 in latex/chapters/chapter1.tex')
else:
    print('Error: Could not locate section markers')
