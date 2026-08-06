"""
批次 B：1.2.1 + 1.2.2 撰写（v2 - 简化匹配逻辑）
只替换 TODO 注释行，保留 \subsection 标题不动。
"""
import re

src = r'd:\DJTU\Lunwen\dalunwen\latex\chapters\chapter1.tex'

with open(src, 'rb') as f:
    content = f.read().decode('utf-8')

# ============================================================
# 3.1 替换 1.2.1 节 TODO 注释
# ============================================================
old_121_todo = '% TODO: 补充高温打印设备的发展现状'
assert content.count(old_121_todo) == 1, f"1.2.1 TODO 应唯一，实际 {content.count(old_121_todo)} 次"

new_121_body = """高温FFF打印设备的发展经历了从桌面级低温机型向工业级高温专用设备演进的过程。围绕喷头温度、腔体温度与系统开放性三个核心维度，国内外研究现状可大致划分为商业封闭设备与开源改造方案两类。

商业封闭设备方面，国外厂商起步较早。德国BigRep公司推出的ALTRA 280工业级设备实现了$450^{\\circ}\\mathrm{C}$喷头与$180^{\\circ}\\mathrm{C}$腔体温度，可稳定打印PEEK与PEI制件，但售价超百万元人民币且软硬件完全封闭\\cite{longFDM3DPrinter2023}。国内厂商近年来亦推出多款高温机型，如远铸FUNMAT PRO 610HT（喷头$500^{\\circ}\\mathrm{C}$）、一迈MAGIC-HT-MAX（喷头$500^{\\circ}\\mathrm{C}$、腔体$150^{\\circ}\\mathrm{C}$）等\\cite{fangDevelopmentPolyetherEther2025a}，但这些设备普遍采用私有固件与定制驱动板，PID参数、运动时序与底层传感数据对用户封锁，难以作为控制理论研究的二次开发平台。此外，CreatBot PEEK-300等紧凑型商业机虽售价相对较低，但其8位ATmega2560微控制器算力严重受限，无法承载高级控制算法\\cite{PEEK3DPrinter2025}。

针对商业设备的封闭性与高成本问题，研究者们开始探索基于开源固件的高温FFF设备改造方案。Skrzypczak等人\\cite{skrzypczakOpenSourceHightemperature2020}基于RAMPS开源主板搭建了一台$500^{\\circ}\\mathrm{C}$喷头的高温FFF打印机，验证了开源方案在高温打印中的可行性，但其单MCU架构在多路传感采集与高级控制算法部署方面存在明显瓶颈。国内学者李超凡\\cite{LiChaoFanRongRongChenJiShiLuoGanJiChu3DDaYinJiSheJiJiShiYanYanJiu2023}基于CoreXY构型开发了高温3D打印机硬件平台，但控制系统仍采用传统Marlin固件，未能发挥分布式计算架构的优势。胡建新\\cite{HuJianXinWeiZhenDongFuZhuJiChuShiShuiNingXiao3DDaYinJiKongZhiXiTongYanJiu2024}在3D打印机控制系统研究中提出了多子系协同设计思路，但对高温工况下的热管理优化缺乏深入探讨。

近年来，以Klipper为代表的开源固件采用"上位机Linux+下位机MCU"计算与执行分离架构，为高温FFF设备的算力瓶颈提供了新思路\\cite{Klipper3dKlipper2026}。该架构将运动插补与高级控制算法部署于算力充沛的上位机，下位机仅负责实时脉冲生成与传感采集，显著提升了系统扩展性。然而，Klipper官方社区版主要面向桌面级低温打印机，缺乏针对$500^{\\circ}\\mathrm{C}$水冷热端、高温强迫风冷腔体及多路挤出力传感器的硬件适配与固件支持\\cite{luHighSpeed3DPrinting2024}。李晓童\\cite{LiXiaoTongFDMShi3DDaYinJiKongZhiXiTongSheJiJiGongYiCanShuYouHua2021}在FDM控制系统设计中亦指出，开源方案在高温场景下的算法扩展仍存在明显空白。

综上，现有高温FFF设备研究在硬件平台搭建方面已取得一定进展，但在控制系统开放性、算力可扩展性与高温算法部署能力方面仍存在显著不足，亟需构建一套既能满足高温打印硬件需求、又能支持高级控制算法二次开发的开源平台。"""

content = content.replace(old_121_todo, new_121_body, 1)
print("[3.1] 1.2.1 节正文已写入")

# ============================================================
# 3.2 替换 1.2.2 节 TODO 注释
# ============================================================
old_122_todo = '% TODO: 补充温度控制方法的研究进展'
assert content.count(old_122_todo) == 1, f"1.2.2 TODO 应唯一，实际 {content.count(old_122_todo)} 次"

new_122_body = """温度控制是高温FFF打印中影响制件质量的核心环节之一。针对热端与腔体两类受控对象，国内外研究者围绕控制算法的精度、响应速度与鲁棒性开展了大量研究，整体技术路径经历了从经典PID到模型前馈、再到模型预测控制（MPC）与基于扩展卡尔曼滤波（EKF）的状态估计控制演进。

经典PID控制因其结构简单、易于实现，在早期FFF温控中应用最为广泛。Liu等人\\cite{liuPracticalNozzleTemperature2019}针对喷嘴温度的实用控制需求，分析了PID参数整定对打印质量的影响，指出传统PID在热惯性较大的高温热端中易产生温度下冲或超调。Mousakazemi等人\\cite{mousakazemiComparisonErrorintegralPerformance2021}对比了不同误差积分准则下的PID改进算法，表明模糊PID与自适应PID在变工况下具备一定优势，但仍难以应对高温段强烈的非线性热损失\\cite{el-fakharanyFuzzyControllerAlgorithm2017}。刘金昆\\cite{LiuJinKunXianJinPIDKongZhiMATLABFangZhen2023}系统总结了先进PID控制方法，为FFF温控算法改进提供了理论基础。

为克服纯反馈控制的滞后问题，研究者引入基于热模型的前馈补偿。Gerling等人\\cite{gerlingNovelLumpedparameterThermal2005}较早提出集总参数热网络模型，将加热块、热端与喷嘴抽象为多节点热容-热阻网络，为前馈控制提供了物理基础。Mishra等人\\cite{mishraLumpedElectrochemicalthermalModel2024}进一步扩展了集总参数模型的应用场景。Tichy\\cite{tichyMathematicalModellingTemperature2021}建立了喷嘴传热的数学模型，通过有限元仿真揭示了热端内部温度分布的非均匀性。Wolff等人\\cite{wolffHeatTransferModelling2024}基于实验验证的传热模型对热端进行了优化设计。此外，Pollard\\cite{pollardFilamentTemperatureDynamics2017}与Zhang等人\\cite{zhangLinearTimeThermalSimulation2018,zhangTemperatureGradientNozzle2023}分别从丝材温度动力学与喷嘴温度梯度角度，分析了动态挤出对热端温度场的扰动。Shanmugam等人\\cite{shanmugamThermalPropertiesFDM2024}与Ufodike等人\\cite{ufodikeInvestigationThermalEvolution2022}研究了FDM工艺中的热性质演化与温度场演变。然而，模型前馈方法对参数辨识精度要求较高，且难以处理不可测扰动。

随着控制理论的发展，模型预测控制（MPC）因其能显式处理约束、多变量耦合与未来工况，逐渐被引入FFF温控领域。Schmidtke等人\\cite{schmidtkeModelPredictiveControl2023}将MPC应用于3D打印喷头温度控制，相比PID显著降低了超调与稳态误差。Vanblitterswijk等人\\cite{vanblitterswijkModelPredictiveControl2024}对比了线性与非线性MPC在增材制造温控中的性能。Tombrazier\\cite{tombrazierModelPredictiveTemperature2025}进一步将MPC推广至喷嘴温度预测控制。Oskolkov等人\\cite{oskolkovRapidTemperatureControl2022,oskolkovIndirectTemperatureMeasurement2021}研究了快速温度控制与间接温度测量方法，为高温场景下的传感融合提供了参考。Santos等人\\cite{santosControlTemperatureDistribution2025}针对温度分布不均问题提出了分布式温度控制策略。Gao等人\\cite{gaoFusedFilamentFabrication2021}结合FFF工艺特点分析了温度控制对制件质量的影响。然而，传统MPC依赖精确的机理模型，对参数不确定性与不可测状态的处理能力有限。

针对模型不确定性与不可测状态问题，基于扩展卡尔曼滤波（EKF）的状态估计控制成为近年研究热点。Zhang等人\\cite{zhangEKFEnhancedMPC2023}提出了一种EKF增强的MPC温控方法，通过EKF实时估计热端不可测状态（如内部温度、热损失），反馈给MPC进行优化求解，在桌面级FFF中验证了相较于PID与纯MPC的优越性。Zhang等人\\cite{zhangEKFEnhancedMPC2023a}进一步将该方法推广至变工况场景。Miao等人\\cite{miaoCyberphysicalSystemThermal2019}从信息物理系统角度构建了热端数字孪生模型。Ma等人\\cite{maWideTemperatureRange2023}与Mi等人\\cite{miSimulationAnalysisTemperature2025}分别在宽温度范围控制与仿真分析方面进行了探索。Zhang等人\\cite{zhangInvestigationTemperatureControl2022}对温度控制方法进行了系统综述。

综上，FFF温度控制技术已从经典PID发展到EKF-MPC融合控制，但现有研究主要面向低温桌面级设备，针对$400^{\\circ}\\mathrm{C}$以上高温热端与高温腔体的EKF-NMPC应用研究仍较为匮乏，构成了本文的重要研究切入点。"""

content = content.replace(old_122_todo, new_122_body, 1)
print("[3.2] 1.2.2 节正文已写入")

# ============================================================
# 写回文件
# ============================================================
with open(src, 'wb') as f:
    f.write(content.encode('utf-8'))
print("文件已写回：", src)
