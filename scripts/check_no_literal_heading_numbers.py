import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}
VAL_ATTR = f"{{{W}}}val"

NUMBER_PREFIX_RE = re.compile(r"^(\d+(?:\.\d+)*[.)]?\s+|第[0-9一二三四五六七八九十百千]+章)")
HEADING_STYLE_IDS = {"10", "11", "12", "13", "14", "15"}


def paragraph_text(paragraph: ET.Element) -> str:
    return "".join(t.text or "" for t in paragraph.findall('.//w:t', NS)).strip()


def find_numbered_headings(docx_path: Path):
    with zipfile.ZipFile(docx_path) as archive:
        xml = archive.read("word/document.xml")

    root = ET.fromstring(xml)
    results = []
    for p in root.findall('.//w:p', NS):
        style = p.find('w:pPr/w:pStyle', NS)
        if style is None:
            continue
        style_id = style.attrib.get(VAL_ATTR, "")
        if style_id not in HEADING_STYLE_IDS:
            continue
        text = paragraph_text(p)
        if NUMBER_PREFIX_RE.match(text):
            results.append((style_id, text))
    return results


def main() -> int:
    if len(sys.argv) != 2:
        print("用法: python scripts/check_no_literal_heading_numbers.py <docx-path>")
        return 2

    docx_path = Path(sys.argv[1])
    if not docx_path.exists():
        raise AssertionError(f"文件不存在: {docx_path}")

    failures = find_numbered_headings(docx_path)
    assert not failures, "仍存在写入标题文本的编号: " + " | ".join(text for _, text in failures[:10])

    print(f"检查通过: {docx_path} 中标题文本不包含显式编号")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
