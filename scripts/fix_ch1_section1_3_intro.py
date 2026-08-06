"""
为 1.3 节补充"研究内容"概述段，使其与章节标题匹配并衔接 1.1.3。
使用 binary 模式读写，保护反斜杠。
"""
from pathlib import Path

src = Path(r'd:\DJTU\Lunwen\dalunwen\latex\chapters\chapter1.tex')

with open(src, 'rb') as f:
    raw = f.read().decode('utf-8')

lines = raw.replace('\r\n', '\n').split('\n')

# 锚点：1.3 节 section 标题后的首段（"本论文共分为六章..."）
anchor = '本论文共分为六章，各章主要内容安排如下：'
if anchor not in lines:
    raise SystemExit('未找到 1.3 节锚点段落')

idx = lines.index(anchor)
# 在锚点前插入研究内容概述段（两段：研究主线 + 研究内容四项）
new_block = [
    '围绕上述三方面研究切入点，本文以"控制系统设计"与"挤出稳定性研究"为两条主线开展研究工作。在控制系统设计主线中，本文基于Klipper分布式架构搭建高温FFF打印机硬件与控制平台，并建立热端三节点热网络模型，提出基于扩展卡尔曼滤波（EKF）状态估计的非线性模型预测控制（NMPC）温度调控算法，以突破高温热端大热惯性、强非线性带来的温控精度瓶颈。在挤出稳定性研究主线中，本文针对PEEK/PEI高温高黏度熔体开展挤出力-速度流变特性实验，建立多解析模型对比验证框架，提出基于力/流量双传感的挤出闭环控制方案，以提升高温变工况下的挤出稳定性与制件成形质量。基于上述两条主线，本文的主要研究内容可归纳为以下四个方面：',
    '',
    '\\begin{enumerate}[label=(\\arabic*)]',
    '    \\item \\textbf{高温FFF打印机控制系统总体设计}：基于Klipper"上位机Linux+下位机MCU"分布式架构，搭建低成本、高扩展性、全参数可调的高温FFF打印机硬件实机平台，集成$500^{\\circ}\\mathrm{C}$水冷热端、$200^{\\circ}\\mathrm{C}$强迫热风自循环腔体、22路全域温场传感及共位差分挤出力传感器，为后续算法部署奠定软硬件框架；',
    '    \\item \\textbf{热端传热建模与EKF-NMPC温度控制}：建立热端三节点集总参数热网络模型，基于EKF实时估计不可测热状态（内部温度、热损失），反馈至NMPC进行滚动优化求解，实现喷头温度$\\pm 1^{\\circ}\\mathrm{C}$级高精度调控；',
    '    \\item \\textbf{高温材料挤出过程实验与双传感闭环控制}：开展PEEK、PEI等高温材料的挤出力-速度流变特性实验，建立多解析模型对比验证框架，提出基于力/流量双传感的挤出闭环控制方案，揭示高温高黏度工况下"进给-挤出"动态迟滞机理；',
    '    \\item \\textbf{系统集成与整机测试}：完成软硬件系统集成与综合性能测试，基于工艺参数决策表（LUT）开展PEEK/PEI典型零件实机打印验证，评估整机控制系统与算法的工程实用性。',
    '\\end{enumerate}',
    '',
    '在上述研究内容的基础上，本论文共分为六章，各章主要内容安排如下：',
    '',
]

# 替换原锚点为新块（保留原有章节列表）
new_lines = lines[:idx] + new_block + lines[idx+2:]  # 跳过原锚点行 + 紧邻空行

content = '\r\n'.join(new_lines)
with open(src, 'wb') as f:
    f.write(content.encode('utf-8'))

print('[DONE] 1.3 节研究内容概述段已补写。')

# 验证
with open(src, 'rb') as f:
    after = f.read().decode('utf-8')
assert '研究内容可归纳为以下四个方面' in after, '补写未成功'
assert anchor in after, '原锚点应保留'
print('[VERIFY] 补写成功，原章节列表保留。')
