# -*- coding: utf-8 -*-

with open('latex/chapters/chapter1.tex', 'rb') as f:
    content = f.read().decode('utf-8')

# Fix \textbf{\item ...} to \item \textbf{...}
content = content.replace(r'\textbf{\item 热端与腔体的高精度热管理困境}', r'\item \textbf{热端与腔体的高精度热管理困境}')
content = content.replace(r'\textbf{\item 高温高粘度熔体的动态挤出不稳定}', r'\item \textbf{高温高粘度熔体的动态挤出不稳定}')
content = content.replace(r'\textbf{\item 控制系统算力瓶颈与开源硬件可扩展性矛盾}', r'\item \textbf{控制系统算力瓶颈与开源硬件可扩展性矛盾}')

with open('latex/chapters/chapter1.tex', 'wb') as f:
    f.write(content.encode('utf-8'))
print('Successfully fixed enumerate items in latex/chapters/chapter1.tex')
