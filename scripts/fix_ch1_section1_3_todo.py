"""
清理 chapter1.tex 第 1.3 节遗留的 TODO 注释。
使用 binary 模式读写，保护反斜杠。
"""
from pathlib import Path

src = Path(r'd:\DJTU\Lunwen\dalunwen\latex\chapters\chapter1.tex')

with open(src, 'rb') as f:
    raw = f.read().decode('utf-8')

# 统一换行
lines = raw.replace('\r\n', '\n').split('\n')

target = '% TODO: 补充本文主要研究内容和论文各章安排'
if target not in lines:
    print('[INFO] 未找到目标 TODO 行，可能已被清理。')
else:
    idx = lines.index(target)
    print(f'[INFO] 在第 {idx+1} 行找到 TODO 注释。')
    # 删除 TODO 行及其后紧邻的空行（如有）
    # 保留前面 section 标题后的结构
    new_lines = lines[:idx] + lines[idx+2:]  # 跳过 TODO 行 + 紧邻空行
    # 重新写回（保留原 \r\n 风格以与 Windows 编辑器兼容）
    content = '\r\n'.join(new_lines)
    with open(src, 'wb') as f:
        f.write(content.encode('utf-8'))
    print('[DONE] TODO 注释已清理。')

# 复核
with open(src, 'rb') as f:
    after = f.read().decode('utf-8')
assert target not in after, 'TODO 仍存在'
print('[VERIFY] TODO 已彻底移除。')
