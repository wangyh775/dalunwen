"""
批次 A：1.1 修订（v2 - 使用更短锚点）
- 2.1 在 1.1.2 enumerate 末尾补写第 (3) 项
- 2.2 修改 1.1.3 节指标表述为克制版本
使用 rb/wb 模式保护 LaTeX 反斜杠。
"""
import re

src = r'd:\DJTU\Lunwen\dalunwen\latex\chapters\chapter1.tex'

with open(src, 'rb') as f:
    content = f.read().decode('utf-8')

# ============================================================
# 改动 2.1：在 \end{enumerate} 前补写第 (3) 项
# 使用 "破坏制件尺寸精度。\n\end{enumerate}" 作为唯一锚点
# ============================================================
# 先确认锚点唯一
anchor_count = content.count('破坏制件尺寸精度。\n\\end{enumerate}')
print(f"[debug] 锚点出现次数: {anchor_count}")
assert anchor_count == 1, f"锚点应唯一出现，实际 {anchor_count} 次"

old_tail = '破坏制件尺寸精度。\n\\end{enumerate}'
new_tail = (
    '破坏制件尺寸精度。\n'
    '    \\item \\textbf{系统集成与多子系协同问题}：高温FFF打印是机械、电气、控制、传感多子系深度耦合的复杂装备系统。'
    '高温工况下电子元件（MCU、驱动器、传感器）易产生温漂与信号干扰；'
    '运动控制、温度调控、挤出送料与多路传感数据需在严格时序下协同运行；'
    '长时间高温打印中失步、堵料、断电等异常风险显著上升\\cite{skrzypczakOpenSourceHightemperature2020}。'
    '现有开源固件（如Marlin）采用单MCU单线程架构，'
    '难以同时承载高频运动插补、多路传感采集与高级控制算法部署，'
    '构成了制约高温FFF装备从实验室样机走向工业应用的第三重物理瓶颈\\cite{Klipper3dKlipper2026}。\n'
    '\\end{enumerate}'
)

content = content.replace(old_tail, new_tail, 1)
print("[2.1] 1.1.2 enumerate 第 (3) 项已补写")

# ============================================================
# 改动 2.2：修改 1.1.3 节指标表述
# ============================================================
old_sentence = '实现了喷头温度$\\pm1^{\\circ}\\mathrm{C}$的无超调调控'
new_sentence = '目标实现喷头温度$\\pm1^{\\circ}\\mathrm{C}$级高精度调控'

sent_count = content.count(old_sentence)
print(f"[debug] 指标句子出现次数: {sent_count}")
assert sent_count == 1, f"指标句子应唯一出现，实际 {sent_count} 次"

content = content.replace(old_sentence, new_sentence, 1)
print("[2.2] 1.1.3 节指标表述已改为克制版本")

# ============================================================
# 写回文件
# ============================================================
with open(src, 'wb') as f:
    f.write(content.encode('utf-8'))
print("文件已写回：", src)
