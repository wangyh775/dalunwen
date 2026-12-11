"""Basic PDF and final log validation for non-gating preview builds."""
from pathlib import Path
import sys

from thesis_build_gate import log_errors


def validate(pdf: Path, log: Path) -> None:
    if pdf.stat().st_size > 104857600:
        raise ValueError("PDF exceeds 100 MiB publishing limit")
    with pdf.open("rb") as stream:
        if stream.read(5) != b"%PDF-":
            raise ValueError("Not a PDF")
    errors = log_errors(log.read_text(encoding="utf-8", errors="replace"))
    if errors:
        raise ValueError("Final log: " + "; ".join(errors[:8]))


if __name__ == "__main__":
    validate(Path(sys.argv[1]), Path(sys.argv[2]))
