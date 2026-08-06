"""
全章 \cite 合法性最终验证：
1. 提取 chapter1.tex 中所有 \cite{key} 引用（支持多 key 逗号分隔）
2. 对每个 key 在 references.bib 中用 `@xxx{key,` 模式确认存在
3. 输出引用清单 + 缺失项报告
"""
import re
from pathlib import Path
from collections import defaultdict

ch1 = Path(r'd:\DJTU\Lunwen\dalunwen\latex\chapters\chapter1.tex')
bib = Path(r'd:\DJTU\Lunwen\dalunwen\latex\references.bib')

ch1_text = ch1.read_bytes().decode('utf-8')
bib_text = bib.read_bytes().decode('utf-8')

# 提取所有 \cite{...} 中的 key（支持 \cite{a,b,c} 多 key）
cite_pattern = re.compile(r'\\cite\{([^}]+)\}')
all_keys = []
key_to_lines = defaultdict(list)

for m in cite_pattern.finditer(ch1_text):
    keys_str = m.group(1)
    keys = [k.strip() for k in keys_str.split(',')]
    # 计算行号
    start = m.start()
    line_no = ch1_text.count('\n', 0, start) + 1
    for k in keys:
        all_keys.append(k)
        key_to_lines[k].append(line_no)

# 验证每个 key
# 匹配 @article{key, / @inproceedings{key, 等
bib_key_pattern = re.compile(r'@\w+\s*\{\s*([^,\s]+)\s*,', re.MULTILINE)
bib_keys = set(bib_key_pattern.findall(bib_text))

unique_keys = sorted(set(all_keys))
missing = [k for k in unique_keys if k not in bib_keys]

# 输出报告
print('='*70)
print('Ch1 全章引用合法性验证报告')
print('='*70)
print(f'总引用次数: {len(all_keys)}')
print(f'唯一 key 数: {len(unique_keys)}')
print(f'缺失 key 数: {len(missing)}')
print()
print('--- 引用清单（key → 出现行号） ---')
for k in unique_keys:
    lines = key_to_lines[k]
    status = 'OK' if k in bib_keys else 'MISSING'
    print(f'  [{status}] {k} (×{len(lines)}): 行 {lines}')

print()
if missing:
    print('!!! 缺失 key 列表 !!!')
    for k in missing:
        print(f'  - {k}')
    raise SystemExit(1)
else:
    print('[FINAL] 全章所有 \\cite key 合法，全部能在 references.bib 中匹配。')
