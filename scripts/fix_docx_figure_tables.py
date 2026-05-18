import re
import shutil
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import List, Optional, Tuple

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}
NAME_ATTR = f"{{{W}}}name"
VAL_ATTR = f"{{{W}}}val"
XML_SPACE_ATTR = "{http://www.w3.org/XML/1998/namespace}space"
HEADING_STYLE_IDS = {"10", "11", "12", "13", "14", "15"}

ET.register_namespace("w", W)
ET.register_namespace("m", "http://schemas.openxmlformats.org/officeDocument/2006/math")
ET.register_namespace("r", "http://schemas.openxmlformats.org/officeDocument/2006/relationships")
ET.register_namespace("o", "urn:schemas-microsoft-com:office:office")
ET.register_namespace("v", "urn:schemas-microsoft-com:vml")
ET.register_namespace("w10", "urn:schemas-microsoft-com:office:word")
ET.register_namespace("a", "http://schemas.openxmlformats.org/drawingml/2006/main")
ET.register_namespace("pic", "http://schemas.openxmlformats.org/drawingml/2006/picture")
ET.register_namespace("wp", "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing")


def make_paragraph_style(style_name: str, align: Optional[str] = None) -> ET.Element:
    p = ET.Element(f"{{{W}}}p")
    p_pr = ET.SubElement(p, f"{{{W}}}pPr")
    ET.SubElement(p_pr, f"{{{W}}}pStyle", {VAL_ATTR: style_name})
    if align:
        ET.SubElement(p_pr, f"{{{W}}}jc", {VAL_ATTR: align})
    return p


def append_text_run(paragraph: ET.Element, text: str) -> None:
    r = ET.SubElement(paragraph, f"{{{W}}}r")
    t = ET.SubElement(r, f"{{{W}}}t")
    if text.startswith(" ") or text.endswith(" "):
        t.attrib[XML_SPACE_ATTR] = "preserve"
    t.text = text


def paragraph_text(paragraph: ET.Element) -> str:
    return "".join(t.text or "" for t in paragraph.findall(".//w:t", NS))


def strip_literal_heading_number(paragraph: ET.Element) -> bool:
    p_style = paragraph.find("w:pPr/w:pStyle", NS)
    if p_style is None or p_style.attrib.get(VAL_ATTR, "") not in HEADING_STYLE_IDS:
        return False

    runs = paragraph.findall("w:r", NS)
    if not runs:
        return False

    full_text = paragraph_text(paragraph)
    if not full_text:
        return False

    new_text = re.sub(r"^(\d+(?:\.\d+)*[.)]?\s+|第[0-9一二三四五六七八九十百千]+章\s*)", "", full_text, count=1)
    if new_text == full_text:
        return False

    for child in list(paragraph):
        if child.tag == f"{{{W}}}r":
            paragraph.remove(child)

    append_text_run(paragraph, new_text)
    return True


def is_empty_paragraph(paragraph: ET.Element) -> bool:
    texts = "".join(t.text or "" for t in paragraph.findall(".//w:t", NS)).strip()
    return texts == ""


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


def extract_figure_block(tbl: ET.Element) -> List[ET.Element]:
    cell = tbl.find("w:tr/w:tc", NS)
    if cell is None:
        return [tbl]

    children = list(cell)
    leading = []
    body = []
    trailing = []

    seen_content = False
    for child in children:
        if child.tag == f"{{{W}}}tcPr":
            continue
        if child.tag == f"{{{W}}}bookmarkStart":
            leading.append(child)
            continue
        if child.tag == f"{{{W}}}bookmarkEnd":
            trailing.append(child)
            continue
        if child.tag == f"{{{W}}}p" and is_empty_paragraph(child):
            continue
        seen_content = True
        body.append(child)

    if not body:
        return [tbl]

    result: List[ET.Element] = []

    if leading:
        anchor_paragraph = make_paragraph_style("Compact", "center")
        for marker in leading:
            anchor_paragraph.append(marker)
        result.append(anchor_paragraph)

    result.extend(body)

    if trailing:
        trailing_paragraph = make_paragraph_style("Compact")
        for marker in trailing:
            trailing_paragraph.append(marker)
        result.append(trailing_paragraph)

    return result


def rewrite_document_xml(xml_bytes: bytes) -> Tuple[bytes, int, int]:
    root = ET.fromstring(xml_bytes)
    body = root.find("w:body", NS)
    if body is None:
        raise RuntimeError("word/document.xml 中未找到 w:body")

    original_children = list(body)
    new_children: List[ET.Element] = []
    figure_table_changes = 0
    heading_number_changes = 0

    for child in original_children:
        if child.tag == f"{{{W}}}tbl" and is_figure_container_table(child):
            new_children.extend(extract_figure_block(child))
            figure_table_changes += 1
        else:
            new_children.append(child)

    body[:] = new_children

    for paragraph in body.findall("w:p", NS):
        if strip_literal_heading_number(paragraph):
            heading_number_changes += 1

    return ET.tostring(root, encoding="utf-8", xml_declaration=True), figure_table_changes, heading_number_changes


def fix_docx(input_path: Path, output_path: Path) -> Tuple[int, int]:
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)
        with zipfile.ZipFile(input_path) as archive:
            archive.extractall(tmpdir_path)

        document_xml_path = tmpdir_path / "word" / "document.xml"
        xml_bytes = document_xml_path.read_bytes()
        new_xml, figure_table_changes, heading_number_changes = rewrite_document_xml(xml_bytes)
        document_xml_path.write_bytes(new_xml)

        temp_output = tmpdir_path / output_path.name
        with zipfile.ZipFile(temp_output, "w", zipfile.ZIP_DEFLATED) as archive:
            for file_path in sorted(tmpdir_path.rglob("*")):
                if file_path == temp_output or file_path.is_dir():
                    continue
                archive.write(file_path, file_path.relative_to(tmpdir_path).as_posix())

        output_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(temp_output, output_path)
        return figure_table_changes, heading_number_changes


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print("用法: python scripts/fix_docx_figure_tables.py <input.docx> [output.docx]")
        return 2

    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2]) if len(sys.argv) == 3 else input_path

    if not input_path.exists():
        print(f"文件不存在: {input_path}")
        return 1

    figure_table_changes, heading_number_changes = fix_docx(input_path, output_path)
    print(f"已处理 {figure_table_changes} 个图片容器表格，移除 {heading_number_changes} 个标题文本编号 -> {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
