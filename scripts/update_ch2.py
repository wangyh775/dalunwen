# -*- coding: utf-8 -*-

with open('latex/chapters/chapter2.tex', 'r', encoding='utf-8') as f:
    text = f.read()

# Replace png/jpg reference to PNG
text = text.replace('fig/chapter2/系统组成图_四扇区.jpg', 'fig/chapter2/系统组成图_四扇区.png')

with open('latex/chapters/chapter2.tex', 'w', encoding='utf-8') as f:
    f.write(text)

print('Updated image reference in chapter2.tex')
