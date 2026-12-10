"""Inspect PDF page bounds, embedded fonts, unresolved marks, and render pages.

Reusable visual QA helper; never alters the input PDF.
Usage: uv run python scripts/quality-checks/audit_pdf.py latex/build/main.pdf
       --render-pages 1 10 --contains '图3.1' --out-dir temp/pdf_review
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import fitz


def audit(source: Path, out_dir: Path, pages: list[int], contains: list[str]) -> dict:
    doc = fitz.open(source)
    report = {"source": str(source.resolve()), "pages": len(doc),
              "outline": doc.get_toc(), "outside_page": [],
              "unresolved_marks": [], "unembedded_fonts": [], "rendered": []}
    fonts = {}
    selected = set(pages)
    for index, page in enumerate(doc):
        text = page.get_text()
        if "??" in text:
            report["unresolved_marks"].append(index + 1)
        if any(word.replace(" ", "") in text.replace(" ", "").replace("\n", "")
               for word in contains):
            selected.add(index + 1)
        for block in page.get_text("blocks"):
            if block[6] == 0 and not page.rect.contains(fitz.Rect(block[:4])):
                report["outside_page"].append({"page": index + 1,
                    "bbox": list(block[:4]), "text": block[4][:120]})
        for xref, _, kind, name, _, _ in page.get_fonts():
            fonts[xref] = (kind, name)
    for xref, (kind, name) in fonts.items():
        if xref and not doc.extract_font(xref)[3]:
            report["unembedded_fonts"].append({"name": name, "type": kind})
    out_dir.mkdir(parents=True, exist_ok=True)
    for number in sorted(selected):
        if not 1 <= number <= len(doc):
            raise ValueError(f"Page {number} outside 1..{len(doc)}")
        path = out_dir / f"page_{number:03d}.png"
        doc[number - 1].get_pixmap(matrix=fitz.Matrix(1.5, 1.5)).save(path)
        report["rendered"].append(str(path.resolve()))
    (out_dir / "audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2),
                                        encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--out-dir", type=Path, default=Path("temp/pdf_review"))
    parser.add_argument("--render-pages", type=int, nargs="*", default=[])
    parser.add_argument("--contains", nargs="*", default=[])
    args = parser.parse_args()
    print(json.dumps(audit(args.source, args.out_dir, args.render_pages, args.contains),
                     ensure_ascii=False, indent=2))
