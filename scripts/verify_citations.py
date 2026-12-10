#!/usr/bin/env python3
r"""
通用 \cite 引用合法性验证工具
=============================
检查 .tex 文件中所有 \cite{key} 引用是否在 .bib 文件中存在定义。

用法：
    # 默认检查 latex/chapters/ 下所有 chapter*.tex，对照 latex/references.bib
    python verify_citations.py

    # 检查单个 .tex 文件
    python verify_citations.py latex/chapters/chapter1.tex

    # 指定 .tex 与 .bib（支持多文件）
    python verify_citations.py file1.tex file2.tex -b path/to/references.bib

    # 递归检查目录（排除 build/ 编译产物）
    python verify_citations.py latex/chapters/

退出码：
    0 — 全部 key 合法
    1 — 存在缺失 key 或发生错误
"""

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

# 默认路径（相对项目根）
DEFAULT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BIB = DEFAULT_ROOT / "latex" / "references.bib"
DEFAULT_TEX_DIR = DEFAULT_ROOT / "latex" / "chapters"

# 匹配各类引用宏：\cite / \autocite / \parencite / \textcite / \citet / \citep 等
CITE_PATTERN = re.compile(r"\\[a-zA-Z]*cite[a-zA-Z]*\s*(?:\[[^\]]*\])*\s*\{([^}]+)\}")
# 匹配 @article{key, / @inproceedings{key, 等
BIB_KEY_PATTERN = re.compile(r"@\w+\s*\{\s*([^,\s]+)\s*,", re.MULTILINE)


def collect_tex_files(args_files: list[str] | None) -> list[Path]:
    """根据命令行参数收集待检查的 .tex 文件列表。"""
    if not args_files:
        # 默认：latex/chapters/chapter*.tex
        if DEFAULT_TEX_DIR.is_dir():
            files = sorted(DEFAULT_TEX_DIR.glob("chapter*.tex"))
            if not files:
                print(
                    f"[WARN] 默认目录 {DEFAULT_TEX_DIR} 下无 chapter*.tex",
                    file=sys.stderr,
                )
            return files
        print(f"[ERROR] 默认目录不存在：{DEFAULT_TEX_DIR}", file=sys.stderr)
        sys.exit(2)

    result: list[Path] = []
    for item in args_files:
        p = Path(item)
        if p.is_dir():
            result.extend(sorted(candidate for candidate in p.rglob("*.tex")
                                 if "build" not in {part.lower() for part in candidate.relative_to(p).parts}))
        elif p.is_file() and p.suffix == ".tex":
            result.append(p)
        else:
            print(f"[WARN] 跳过非 .tex 或不存在：{item}", file=sys.stderr)
    return sorted({path.resolve() for path in result})


def extract_cites(tex_text: str) -> tuple[list[str], dict[str, list[int]]]:
    """提取全部 \\cite key 及其出现行号。"""
    all_keys: list[str] = []
    key_to_lines: dict[str, list[int]] = defaultdict(list)
    for m in CITE_PATTERN.finditer(tex_text):
        keys_str = m.group(1)
        keys = [k.strip() for k in keys_str.split(",") if k.strip()]
        line_no = tex_text.count("\n", 0, m.start()) + 1
        for k in keys:
            all_keys.append(k)
            key_to_lines[k].append(line_no)
    return all_keys, key_to_lines


def load_bib_keys(bib_path: Path) -> set[str]:
    if not bib_path.is_file():
        print(f"[ERROR] .bib 文件不存在：{bib_path}", file=sys.stderr)
        sys.exit(2)
    bib_text = bib_path.read_bytes().decode("utf-8")
    return set(BIB_KEY_PATTERN.findall(bib_text))


def check_one(tex_path: Path, bib_keys: set[str]) -> tuple[int, int, list[str]]:
    """检查单个 .tex 文件，返回 (总引用次数, 唯一key数, 缺失key列表)。"""
    text = tex_path.read_bytes().decode("utf-8")
    all_keys, key_to_lines = extract_cites(text)
    unique_keys = sorted(set(all_keys))
    missing = [k for k in unique_keys if k not in bib_keys]

    print("=" * 70)
    print(f"文件：{tex_path}")
    print("=" * 70)
    print(f"  总引用次数: {len(all_keys)}")
    print(f"  唯一 key 数: {len(unique_keys)}")
    print(f"  缺失 key 数: {len(missing)}")
    print()
    print("  --- 引用清单（key → 出现行号） ---")
    for k in unique_keys:
        status = "OK" if k in bib_keys else "MISSING"
        print(f"    [{status}] {k} (×{len(key_to_lines[k])}): 行 {key_to_lines[k]}")
    print()
    if missing:
        print("  !!! 缺失 key 列表 !!!")
        for k in missing:
            print(f"    - {k}")
    else:
        print("  [OK] 本文件所有 \\cite key 合法。")
    print()
    return len(all_keys), len(unique_keys), missing


def main() -> int:
    ap = argparse.ArgumentParser(
        description=r"验证 .tex 文件中 \cite 引用是否在 .bib 中存在"
    )
    ap.add_argument(
        "files",
        nargs="*",
        help="待检查的 .tex 文件/目录；省略时默认检查 latex/chapters/chapter*.tex",
    )
    ap.add_argument(
        "-b",
        "--bib",
        default=str(DEFAULT_BIB),
        help=f".bib 文件路径（默认 {DEFAULT_BIB}）",
    )
    args = ap.parse_args()

    bib_path = Path(args.bib)
    bib_keys = load_bib_keys(bib_path)
    print(f"[INFO] .bib: {bib_path}（共 {len(bib_keys)} 条 key）\n")

    tex_files = collect_tex_files(args.files)
    if not tex_files:
        print("[ERROR] 未找到任何待检查的 .tex 文件", file=sys.stderr)
        return 2

    total_missing = 0
    for tex_path in tex_files:
        _, _, missing = check_one(tex_path, bib_keys)
        total_missing += len(missing)

    print("=" * 70)
    print("汇总")
    print("=" * 70)
    print(f"  检查文件数: {len(tex_files)}")
    print(f"  缺失 key 总数: {total_missing}")
    if total_missing:
        print("  [FINAL] 存在缺失引用，请补全 references.bib。")
        return 1
    print("  [FINAL] 全部 \\cite key 合法。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
