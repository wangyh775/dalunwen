# -*- coding: utf-8 -*-

with open('latex/chapters/chapter1.tex', 'rb') as f:
    content = f.read().decode('utf-8')

# Remove the third \item about 算力瓶颈
old = r'''    \textbf{\item 控制系统算力瓶颈与开源硬件可扩展性矛盾}：传统开源3D打印固件（如Marlin等）受限于单片机（MCU）算力，无法实时运行高级模型预测控制（MPC）算法与复杂流体/应力补偿模型；而现有的工业级高温3D打印设备大多系统封闭、工艺参数不可调且成本高昂，难以作为基础科研与算法验证的开发平台。
'''

content = content.replace(old, '')

with open('latex/chapters/chapter1.tex', 'wb') as f:
    f.write(content.encode('utf-8'))
print('Removed third item from 1.1.2')