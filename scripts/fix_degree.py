# -*- coding: utf-8 -*-

with open('latex/chapters/chapter1.tex', 'rb') as f:
    content = f.read().decode('utf-8')

content = content.replace(r'\degree C', r'^\circ\mathrm{C}')

with open('latex/chapters/chapter1.tex', 'wb') as f:
    f.write(content.encode('utf-8'))
print('Successfully fixed \degree in latex/chapters/chapter1.tex')