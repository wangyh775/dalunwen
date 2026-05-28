import re
import sys
from pathlib import Path

HEADING_NUMBER_RE = re.compile(r"^(#{1,6})\s+(第[0-9一二三四五六七八九十百千]+章\s+|[0-9]+(?:\.[0-9]+)*[.)]?\s+)")


def find_numbered_headings(root: Path):
    failures = []
    for file_path in sorted(root.glob("chapter*.qmd")):
        for line_number, line in enumerate(file_path.read_text(encoding="utf-8").splitlines(), start=1):
            if HEADING_NUMBER_RE.match(line):
                failures.append((file_path.name, line_number, line.strip()))
    return failures


def main() -> int:
    if len(sys.argv) != 2:
        print("用法: python scripts/check_no_source_heading_numbers.py <repo-root>")
        return 2

    root = Path(sys.argv[1])
    if not root.exists():
        raise AssertionError(f"目录不存在: {root}")

    failures = find_numbered_headings(root)
    assert not failures, "源文件标题仍包含手工编号: " + " | ".join(
        f"{name}:{line}:{text}" for name, line, text in failures[:20]
    )

    print("检查通过: 各 chapter*.qmd 标题不包含手工编号")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
