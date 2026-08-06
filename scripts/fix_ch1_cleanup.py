"""收尾：清理 1.2 节顶部遗留的 TODO 注释（v3 - 逐行处理）"""
src = r'd:\DJTU\Lunwen\dalunwen\latex\chapters\chapter1.tex'
with open(src, 'rb') as f:
    raw = f.read().decode('utf-8')

# 统一换行符为 \n 处理
lines = raw.replace('\r\n', '\n').split('\n')
target = '% TODO: 补充国内外研究现状综述'
assert target in lines, "未找到目标 TODO 行"

# 找到 target 行，连同它前后的空行一起删除
idx = lines.index(target)
# 向前看：如果是空行则一并删除
start = idx
while start > 0 and lines[start - 1].strip() == '':
    start -= 1
# 向后看：如果是空行则一并删除
end = idx + 1
while end < len(lines) and lines[end].strip() == '':
    end += 1
# 但要保留 section 和 subsection 之间的一个空行
# 检查 start-1 是否是 \section{国内外研究现状}
# 检查 end 是否是 \subsection{高温FFF打印设备研究现状}
# 如果是，则在两者之间保留一个空行
new_lines = lines[:start] + [''] + lines[end:]
# 但如果 start 前一行是空行，避免双空行
# 简单处理：lines[:start] 末尾如果是空行，则 new_lines 开头不加空行
if lines[:start] and lines[:start][-1].strip() == '':
    new_lines = lines[:start] + lines[end:]
else:
    new_lines = lines[:start] + [''] + lines[end:]

content = '\n'.join(new_lines)
# 写回时用 \r\n 以保持 Windows 风格
content = content.replace('\n', '\r\n')

with open(src, 'wb') as f:
    f.write(content.encode('utf-8'))
print("已清理 1.2 节顶部遗留 TODO 注释")
