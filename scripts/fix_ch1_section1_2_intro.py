"""
为 1.2 节补写引言段，承接 1.1.2 末尾"三重瓶颈"并预告 1.2 四个子节。
使用 binary 模式读写，保护反斜杠。
"""
from pathlib import Path

src = Path(r'd:\DJTU\Lunwen\dalunwen\latex\chapters\chapter1.tex')

with open(src, 'rb') as f:
    raw = f.read().decode('utf-8')

lines = raw.replace('\r\n', '\n').split('\n')

# 锚点：1.2 节 section 标题
sec_anchor = '\\section{国内外研究现状}'
sub_anchor = '\\subsection{高温FFF打印设备研究现状}'

if sec_anchor not in lines or sub_anchor not in lines:
    raise SystemExit('未找到 1.2 节锚点')

sec_idx = lines.index(sec_anchor)
sub_idx = lines.index(sub_anchor)

# 在 section 与 subsection 之间插入引言段
intro_block = [
    '',
    '针对前述商业设备高价封闭、开源固件算力不足以及高温热-力-流耦合控制三大瓶颈，本节从高温FFF打印设备、温度控制技术、挤出过程控制三个维度梳理国内外研究进展，并在 1.2.4 节归纳现有工作的三方面不足，为本文研究内容的展开提供研究现状依据。',
    '',
]

new_lines = lines[:sec_idx+1] + intro_block + lines[sec_idx+1:]
# 去重连续空行
cleaned = []
for ln in new_lines:
    if cleaned and ln == '' and cleaned[-1] == '':
        continue
    cleaned.append(ln)

content = '\r\n'.join(cleaned)
with open(src, 'wb') as f:
    f.write(content.encode('utf-8'))

print('[DONE] 1.2 节引言段已补写。')

with open(src, 'rb') as f:
    after = f.read().decode('utf-8')
assert '为本文研究内容的展开提供研究现状依据' in after, '补写未成功'
print('[VERIFY] 补写成功。')
