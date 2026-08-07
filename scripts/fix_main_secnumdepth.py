"""在 main.tex 中启用 subsubsection 编号（secnumdepth=3）

仅影响 chapter2（唯一含 subsubsection 的章节），其他章节无 subsubsection 不受影响。
"""
src = r'd:\DJTU\Lunwen\dalunwen\latex\main.tex'

with open(src, 'rb') as f:
    raw = f.read().decode('utf-8')

content = raw.replace('\r\n', '\n')

# 在 \ctexset{...} 块之后插入 \setcounter{secnumdepth}{3}
# 锚点：\ctexset 块结束的右大括号
anchor = """  subsection={format=\\heiti\\zihao{-4}\\setstretch{1.5},beforeskip=6pt,afterskip=6pt},
}"""

assert anchor in content, "未找到 ctexset 块结束锚点"

insertion = anchor + "\n\\setcounter{secnumdepth}{3}  % 启用 subsubsection 编号（2.4.1.1 形式）"

content = content.replace(anchor, insertion, 1)

# 转回 \r\n
content_crlf = content.replace('\n', '\r\n')

with open(src, 'wb') as f:
    f.write(content_crlf.encode('utf-8'))

# 验证
assert '\\setcounter{secnumdepth}{3}' in content, "secnumdepth 设置未写入"
print("✓ main.tex 已添加 \\setcounter{secnumdepth}{3}")
print("  位置：\\ctexset{...} 块之后")
