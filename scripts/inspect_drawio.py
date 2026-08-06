import re

with open('Figure/diagram/高温3D打印机_系统总体构成图_五层架构.drawio', 'r', encoding='utf-8') as f:
    text = f.read()

print("Current Draw.io XML Structure Analysis:")
for line in text.split('\n'):
    if 'value=' in line and ('layer' in line or 'card' in line):
        print(line.strip())
