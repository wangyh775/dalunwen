"""Batch A: 删除 chapter2.tex 2.4 节中重复的简短 subsubsection (line 172-200)

删除内容：
- \subsubsection{风冷水冷组合式热端系统} (line 172-174 简短版)
- \subsubsection{基于风琴罩的运动部件热隔离} (line 176-187 简短版 + 重复 fig:bellows-cover)
- \subsubsection{基于气凝胶的机箱绝热与保温设计} (line 189-200 简短版 + 重复 fig:aerogel-insulation)

保留 line 202-241 的详尽版。

使用 rb/wb 模式，避免反斜杠转义损坏。
"""
import re

src = r'd:\DJTU\Lunwen\dalunwen\latex\chapters\chapter2.tex'

with open(src, 'rb') as f:
    raw = f.read().decode('utf-8')

# 统一换行符处理
content = raw.replace('\r\n', '\n')

# 精确定位删除范围：从第一个 \subsubsection{风冷水冷组合式热端系统} 开始
# 到 \subsubsection{风冷水冷组合式热端系统}（第二个详尽版）之前

# 标记：第一个简短版从 line 172 开始（\subsubsection{风冷水冷组合式热端系统}）
# 第二个详尽版从 line 210 开始（同样标题）
# 我们删除第一个及其后续两个简短 subsubsection，保留第二个

# 使用更可靠的锚点：从 \subsection{物理热隔离对后续控制系统的支撑作用} 之前的所有简短 subsubsection
# 实际上简短版在 \subsection{跨温区多级热隔离防护方案} 之后，详尽版在 \subsection{物理热隔离对后续控制系统的支撑作用} 之后

# 策略：找到 line 168 \subsection{跨温区多级热隔离防护方案} 之后的内容
# 删除从 \subsubsection{风冷水冷组合式热端系统}（第一个）到 \subsection{物理热隔离对后续控制系统的支撑作用} 之前的所有内容

# 锚点1：\subsection{跨温区多级热隔离防护方案} 后的引言段保留
# 锚点2：从第一个 \subsubsection 开始删除，直到 \subsection{物理热隔离对后续控制系统的支撑作用}

# 先找到 \subsection{跨温区多级热隔离防护方案} 后的引言段结束位置
# 引言段是 line 168-170
# 然后从 line 172 开始是第一个简短 \subsubsection

# 找到 \subsection{物理热隔离对后续控制系统的支撑作用}
target_subsection = '\\subsection{物理热隔离对后续控制系统的支撑作用}'
idx_target = content.find(target_subsection)
assert idx_target > 0, "未找到 物理热隔离对后续控制系统的支撑作用 subsection"

# 找到 \subsection{跨温区多级热隔离防护方案} 后的引言段
start_marker = '\\subsection{跨温区多级热隔离防护方案}'
idx_start_section = content.find(start_marker)
assert idx_start_section > 0, "未找到 跨温区多级热隔离防护方案 subsection"

# 在跨温区多级热隔离防护方案之后，找到第一个 \subsubsection
first_subsub_marker = '\\subsubsection{风冷水冷组合式热端系统}'
idx_first_subsub = content.find(first_subsub_marker, idx_start_section)
assert idx_first_subsub > 0, "未找到第一个风冷水冷 subsubsection"

# 删除范围：从 idx_first_subsub 到 idx_target（保留 \subsection{物理热隔离...}）
# 即删除第一个简短版三个 subsubsection 及其间的所有内容

# 验证：在删除范围内应该有 3 个 \subsubsection 和 2 个 figure 块
deleted_content = content[idx_first_subsub:idx_target]
subsub_count = deleted_content.count('\\subsubsection{')
figure_count = deleted_content.count('\\begin{figure}')
print(f"将删除范围长度: {len(deleted_content)} 字符")
print(f"删除范围内 \\subsubsection 数量: {subsub_count} (预期 3)")
print(f"删除范围内 figure 块数量: {figure_count} (预期 2)")
assert subsub_count == 3, f"预期删除 3 个 subsubsection，实际 {subsub_count}"
assert figure_count == 2, f"预期删除 2 个 figure 块，实际 {figure_count}"

# 执行删除：保留引言段（在 idx_first_subsub 之前），删除三个简短 subsubsection
new_content = content[:idx_first_subsub] + content[idx_target:]

# 转回 \r\n
new_content_crlf = new_content.replace('\n', '\r\n')

with open(src, 'wb') as f:
    f.write(new_content_crlf.encode('utf-8'))

print(f"\n删除完成。")
print(f"原文件长度: {len(raw)} 字节")
print(f"新文件长度: {len(new_content_crlf.encode('utf-8'))} 字节")
print(f"删除字符数: {len(raw) - len(new_content_crlf.encode('utf-8'))}")

# 验证 fig:bellows-cover 与 fig:aerogel-insulation 各只剩一处
new_raw = new_content_crlf
bellows_count = new_raw.count('\\label{fig:bellows-cover}')
aerogel_count = new_raw.count('\\label{fig:aerogel-insulation}')
print(f"\n验证图标签数量：")
print(f"  fig:bellows-cover: {bellows_count} (预期 1)")
print(f"  fig:aerogel-insulation: {aerogel_count} (预期 1)")
assert bellows_count == 1, f"fig:bellows-cover 剩余 {bellows_count} 处"
assert aerogel_count == 1, f"fig:aerogel-insulation 剩余 {aerogel_count} 处"

print("\n✓ Batch A 完成")
