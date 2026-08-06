# -*- coding: utf-8 -*-
with open('latex/chapters/chapter1.tex', 'r', encoding='utf-8') as f:
    text = f.read()

# Fix table syntax in chapter1.tex
old_line = r'兴秀 ibridger i341 & 20~30万元 & 440°C / 160°C / 125°C & ARM Cortex M3 + RK3288 & 商业封闭控制 & 无法提取高频实时状态或实现双传感闭环 \\'
new_line = r'兴秀 ibridger i341 & 20~30万元 & 440°C / 160°C / 125°C & ARM Cortex M3 + RK3288 (商业封闭控制) & 无法提取高频实时状态或实现双传感闭环 \\'

text = text.replace(old_line, new_line)

with open('latex/chapters/chapter1.tex', 'w', encoding='utf-8') as f:
    f.write(text)

print('Fixed chapter1.tex table syntax')
