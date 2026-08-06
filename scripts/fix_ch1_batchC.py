"""
批次 C：1.2.3 + 1.2.4 撰写
- 4.1 撰写 1.2.3 节 "FFF挤出过程控制研究现状"（~2k 字）
- 4.2 撰写 1.2.4 节 "文献综述总结"（~0.5k 字）
只替换 TODO 注释行。
"""
import re

src = r'd:\DJTU\Lunwen\dalunwen\latex\chapters\chapter1.tex'

with open(src, 'rb') as f:
    content = f.read().decode('utf-8')

# ============================================================
# 4.1 替换 1.2.3 节 TODO 注释
# ============================================================
old_123_todo = '% TODO: 补充挤出控制技术的研究进展'
assert content.count(old_123_todo) == 1, f"1.2.3 TODO 应唯一，实际 {content.count(old_123_todo)} 次"

new_123_body = """挤出过程是FFF打印中决定制件尺寸精度与力学性能的另一核心环节。高温高黏度聚合物熔体在狭长热端流道内表现出强烈的非牛顿流变特性与动态迟滞，使得"进给-挤出"映射关系严重非线性。国内外研究者围绕挤出过程建模、挤出力传感、流量闭环控制与压力模型四个层面开展了大量研究。

在挤出过程建模方面，Bellini\\cite{belliniLiquefierDynamicsFused2004}较早建立了FFF熔融器的动力学模型，将热端抽象为"固体输送-熔融-挤出"三阶段系统，奠定了挤出建模的理论基础。Serdeczny等人\\cite{serdecznyExperimentalAnalyticalStudy2020a,serdecznyExperimentalValidationNumerical2018}通过实验与解析方法系统研究了聚合物熔体在喷嘴内的流动行为，提出了熔体黏度、流道阻力与挤出力的解析关系\\cite{serdecznyNumericalModelingPolymer2020}。进一步，Serdeczny等人\\cite{serdecznyViscoelasticSimulationOptimisation2022}基于粘弹性仿真优化了流道几何参数。Phan等人\\cite{phanRheologicalHeatTransfer2018,phanComputationalFluidDynamics2020}从流变学与CFD角度分析了熔体传热与流动耦合。Kattinger等人\\cite{kattingerNumericalSimulationComplex2022,kattingerAnalysisMeltingFlow2023}对复杂流道内的熔融流动进行了数值模拟。Wolff等人\\cite{wolffExperimentallyValidatedNumerical2023a}基于实验验证的数值模型对挤出过程进行了高保真建模。Oehlmann\\cite{oehlmannModelingFusedFilament2021}与Luan等人\\cite{luanModelingAnalysisNonisothermal2026}分别从不同角度对FFF丝材熔融与非等温过程进行了建模分析。Pigeonneau等人\\cite{pigeonneauHeatingFlowComputations2020}、Liu等人\\cite{liuMeltFlowAnalysis2024}与Xu等人\\cite{xuNumericalModellingViscoelastic2024}进一步丰富了熔体流动与粘弹性建模方法。

在挤出力传感与直接测量方面，Greeff等人\\cite{greeffClosedLoopControl2017}率先提出了基于挤出力直接测量的闭环控制方案，通过在喷嘴与挤出机之间安装测力传感器，实现了挤出力的实时反馈，为后续挤出闭环控制研究奠定了基础。Guidetti等人\\cite{guidettiDataDrivenExtrusionForce2024,guidettiForceControlledPrinting2024a}进一步发展了数据驱动的挤出力测量方法，提升了传感精度与鲁棒性。Fischer等人\\cite{fischerInlineMeasurementExtrusion2023}实现了挤出过程的在线测量，为工艺监控提供了硬件支持。Hong等人\\cite{hongInsituObservationExtrusion2022}通过原位观测揭示了挤出过程的动态特性。

在流量闭环与丝材传输控制方面，Moretti等人\\cite{morettiClosedLoopFilamentFeed2023,morettiDevelopmentSmartFused2020}开发了基于丝料进给闭环的智能FFF系统，通过监测丝材进给量实现了流量自适应补偿。Rossi等人\\cite{rossiFilamentTransportControl2022}研究了丝材在Bowden管中的传输动力学，揭示了传输迟滞对挤出稳定性的影响。Kim等人\\cite{kimRealtimeInprocessControl2024}提出了基于实时传感的过程控制方法。Li等人\\cite{liFeedbackControlBased3d2024}从反馈控制角度对3D打印过程进行了系统分析。

在挤出压力模型与先进控制方面，Vries等人\\cite{vriesPressureDropNonlinearities2024,vriesPressureMonitoringNozzle}研究了喷嘴压力降的非线性特性，为压力前馈控制提供了模型基础。Luo等人\\cite{luoNewPressureModel2025}提出了一种新的挤出压力模型，提升了变工况下的预测精度。Tronvoll等人\\cite{tronvollInvestigatingPressureAdvance2019}系统研究了开源固件中"压力提前"（Pressure Advance）算法的机理与局限性，指出其依赖经验整定、缺乏物理模型的不足。此外，Comminal等人\\cite{comminalNumericalModelingStrand2018,comminalMotionPlanningNumerical2019}从运动规划与数值建模角度分析了挤出过程的几何精度问题。Estelle等人\\cite{estellePrecisionFlowRate2024}对挤出流量精度进行了基准测试。

综上，FFF挤出过程控制已从开环送料发展到力传感直接测量、流量闭环与压力模型预测，但现有研究多聚焦于单一传感维度（力或流量），针对高温高黏度工况下"挤出力-流量"双传感融合的闭环控制研究仍较为匮乏，构成了本文"力/流量双传感挤出闭环"的重要研究切入点。"""

content = content.replace(old_123_todo, new_123_body, 1)
print("[4.1] 1.2.3 节正文已写入")

# ============================================================
# 4.2 替换 1.2.4 节 TODO 注释
# ============================================================
old_124_todo = '% TODO: 补充文献综述的总结与不足分析'
assert content.count(old_124_todo) == 1, f"1.2.4 TODO 应唯一，实际 {content.count(old_124_todo)} 次"

new_124_body = """综合上述国内外研究现状，现有工作在高温FFF设备搭建、温度控制算法与挤出过程建模方面取得了显著进展，但仍存在以下三方面不足：

其一，设备层面，商业高温FFF设备普遍存在"高价封闭"问题，开源改造方案受限于单MCU架构的算力瓶颈，缺乏既满足高温硬件需求、又支持高级控制算法二次开发的开放性平台。本文将在第\\ref{chap:system-design}章针对该问题构建基于Klipper分布式架构的高温FFF打印机控制系统。

其二，温度控制层面，现有EKF-MPC研究主要面向低温桌面级设备，针对$400^{\\circ}\\mathrm{C}$以上高温热端大热惯性、大滞后、强非线性工况的EKF-NMPC应用研究仍较为匮乏。本文将在第\\ref{chap:mpc-temperature}章建立热端三节点热网络模型，提出并验证EKF-NMPC高温温控算法。

其三，挤出控制层面，现有研究多聚焦于挤出力或流量单一传感维度，针对高温高黏度工况下"挤出力-流量"双传感融合的闭环控制研究尚未充分展开。本文将在第\\ref{chap:extrusion-study}章开展PEEK/PEI高温材料挤出力-速度流变特性实验，建立基于双传感的挤出闭环控制方案。

上述三方面不足构成了本文的研究切入点，也决定了本文"控制系统设计+挤出稳定性研究"两条主线的章节安排。"""

content = content.replace(old_124_todo, new_124_body, 1)
print("[4.2] 1.2.4 节正文已写入")

# ============================================================
# 写回文件
# ============================================================
with open(src, 'wb') as f:
    f.write(content.encode('utf-8'))
print("文件已写回：", src)
