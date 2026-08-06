"""
对 1.2 节进行 humanizer-zh 润色：
1. 差异化 1.2.1/1.2.2/1.2.3 末段"构成了本文的重要研究切入点"句式
2. 删除/替换 AI 词汇："奠定了基础""开展了大量研究""显著"等
3. 保留所有技术术语与 \cite
使用 binary 模式读写，保护反斜杠。
"""
from pathlib import Path

src = Path(r'd:\DJTU\Lunwen\dalunwen\latex\chapters\chapter1.tex')

with open(src, 'rb') as f:
    raw = f.read().decode('utf-8')

# 替换映射（精确匹配，避免误伤）
replacements = [
    # 1.2.1 末段：原"亟需构建一套..."略带宣传腔，保留核心意思改为更直接
    (
        '亟需构建一套既能满足高温打印硬件需求、又能支持高级控制算法二次开发的开源平台。',
        '后续研究有必要搭建兼顾高温硬件与算法可扩展性的开源平台。'
    ),
    # 1.2.2 末段：差异化"构成了本文的重要研究切入点"
    (
        '针对$400^{\\circ}\\mathrm{C}$以上高温热端与高温腔体的EKF-NMPC应用研究仍较为匮乏，构成了本文的重要研究切入点。',
        '针对$400^{\\circ}\\mathrm{C}$以上高温热端与高温腔体的EKF-NMPC应用研究仍较为匮乏，这一空白对应本文第\\ref{chap:mpc-temperature}章的研究内容。'
    ),
    # 1.2.3 末段：差异化
    (
        '针对高温高黏度工况下"挤出力-流量"双传感融合的闭环控制研究仍较为匮乏，构成了本文"力/流量双传感挤出闭环"的重要研究切入点。',
        '针对高温高黏度工况下"挤出力-流量"双传感融合的闭环控制研究尚不多见，本文第\\ref{chap:extrusion-study}章将就此展开。'
    ),
    # "奠定了挤出建模的理论基础" → 更具体
    (
        '奠定了挤出建模的理论基础。',
        '为后续挤出建模工作提供了参照。'
    ),
    # "为后续挤出闭环控制研究奠定了基础" → 更具体
    (
        '为后续挤出闭环控制研究奠定了基础。',
        '后续闭环控制研究多沿用此思路。'
    ),
    # "开展了大量研究" → 更具体
    (
        '国内外研究者围绕控制算法的精度、响应速度与鲁棒性开展了大量研究，整体技术路径经历了从经典PID到模型前馈、再到模型预测控制（MPC）与基于扩展卡尔曼滤波（EKF）的状态估计控制演进。',
        '研究路径整体经历了从经典PID到模型前馈、再到模型预测控制（MPC）与基于扩展卡尔曼滤波（EKF）的状态估计控制演进。'
    ),
    (
        '国内外研究者围绕挤出过程建模、挤出力传感、流量闭环控制与压力模型四个层面开展了大量研究。',
        '相关研究主要分布在挤出过程建模、挤出力传感、流量闭环控制与压力模型四个层面。'
    ),
    # "显著"过度使用 — 1.2.2 第84行
    (
        '相比PID显著降低了超调与稳态误差。',
        '相较PID降低了超调与稳态误差。'
    ),
    # 1.2.1 第72行
    (
        '显著提升了系统扩展性。',
        '提升了系统扩展性。'
    ),
    # 1.2.4 第106行"取得了显著进展" → 更克制
    (
        '现有工作在高温FFF设备搭建、温度控制算法与挤出过程建模方面取得了显著进展，但仍存在以下三方面不足：',
        '现有工作在高温FFF设备搭建、温度控制算法与挤出过程建模方面已有较多积累，但仍存在以下三方面不足：'
    ),
    # "进一步，" → 减少AI腔
    (
        '进一步，Serdeczny等人',
        '随后Serdeczny等人'
    ),
    # "Guidetti等人进一步发展了" → 减少重复
    (
        'Guidetti等人\\cite{guidettiDataDrivenExtrusionForce2024,guidettiForceControlledPrinting2024a}进一步发展了数据驱动的挤出力测量方法',
        'Guidetti等人\\cite{guidettiDataDrivenExtrusionForce2024,guidettiForceControlledPrinting2024a}转向数据驱动的挤出力测量方法'
    ),
]

count = 0
for old, new in replacements:
    if old in raw:
        raw = raw.replace(old, new, 1)
        count += 1
        print(f'[OK] 替换: {old[:40]}...')
    else:
        print(f'[MISS] 未找到: {old[:40]}...')

# 写回
with open(src, 'wb') as f:
    f.write(raw.encode('utf-8'))

print(f'\n[DONE] 共完成 {count}/{len(replacements)} 处润色。')
