"""Build a real latexdiff PDF without changing any thesis source files."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess

from thesis_build_gate import log_errors

STYLES = ("UNDERLINE", "CFONT")


def build_diff(old: Path, new: Path, output_dir: Path | None = None) -> dict:
    old, new = old.resolve(), new.resolve()
    out = output_dir.resolve() if output_dir else new / "build" / "diff"
    out.mkdir(parents=True, exist_ok=True)
    final_pdf = out / "thesis-diff.pdf"
    final_pdf.unlink(missing_ok=True)
    status = {"ok": False, "style": None, "attempts": []}
    for style in STYLES:
        work = out / style.lower()
        if work.exists():
            shutil.rmtree(work)
        work.mkdir()
        tex = work / "thesis-diff.tex"
        pdf = work / "thesis-diff.pdf"
        attempt = {"style": style, "ok": False}
        try:
            with (work / "console.log").open("wb") as console:
                with tex.open("wb") as source:
                    subprocess.run(
                        ["latexdiff", "--encoding=utf8", "--flatten",
                         "--type=" + style, "--graphics-markup=none",
                         str(old / "main.tex"), str(new / "main.tex")],
                        cwd=new, stdout=source, stderr=console, check=True,
                        timeout=180,
                    )
                # Validate encoding rather than silently repairing Chinese text.
                generated = tex.read_text(encoding="utf-8")
                if not generated.strip():
                    raise ValueError("latexdiff produced an empty source")
                subprocess.run(
                    ["latexmk", "-xelatex", "-halt-on-error",
                     "-outdir=" + str(work), "-jobname=thesis-diff", str(tex)],
                    cwd=new, stdout=console, stderr=subprocess.STDOUT,
                    check=True, timeout=600,
                )
            log = (work / "thesis-diff.log").read_text(
                encoding="utf-8", errors="replace"
            )
            errors = log_errors(log)
            if errors:
                raise ValueError("Final log has unresolved references/errors: " + "; ".join(errors[:5]))
            with pdf.open("rb") as stream:
                if stream.read(5) != b"%PDF-":
                    raise ValueError("Invalid PDF header")
            shutil.copyfile(pdf, final_pdf)
            attempt["ok"] = True
            status["ok"] = True
            status["style"] = style
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            attempt["error"] = str(exc)
        status["attempts"].append(attempt)
        if status["ok"]:
            break
    (out / "diff-status.json").write_text(
        json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return status


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old_latex", type=Path)
    parser.add_argument("new_latex", type=Path)
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    result = build_diff(args.old_latex, args.new_latex, args.output_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["ok"] else 1)
