import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}
NAME_ATTR = f"{{{W}}}name"
VAL_ATTR = f"{{{W}}}val"


def is_figure_container_table(tbl: ET.Element) -> bool:
    rows = tbl.findall("w:tr", NS)
    if len(rows) != 1:
        return False

    cells = rows[0].findall("w:tc", NS)
    if len(cells) != 1:
        return False

    cell = cells[0]

    for bookmark in cell.findall(".//w:bookmarkStart", NS):
        name = bookmark.attrib.get(NAME_ATTR, "")
        if name.startswith("fig-"):
            return True

    for style in cell.findall(".//w:pStyle", NS):
        if style.attrib.get(VAL_ATTR) == "ImageCaption":
            return True

    return False


def count_figure_container_tables(docx_path: Path) -> int:
    with zipfile.ZipFile(docx_path) as archive:
        xml = archive.read("word/document.xml")

    root = ET.fromstring(xml)
    body = root.find("w:body", NS)
    if body is None:
        raise AssertionError("word/document.xml 中未找到 w:body")

    return sum(1 for child in body if child.tag == f"{{{W}}}tbl" and is_figure_container_table(child))


def main() -> int:
    if len(sys.argv) != 2:
        print("用法: python scripts/check_no_figure_tables.py <docx-path>")
        return 2

    docx_path = Path(sys.argv[1])
    if not docx_path.exists():
        raise AssertionError(f"文件不存在: {docx_path}")

    count = count_figure_container_tables(docx_path)
    assert count == 0, f"仍发现 {count} 个图片/图题容器表格"

    print(f"检查通过: {docx_path} 中不存在图片容器表格")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
