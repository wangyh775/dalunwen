"""Check tracked files and literal LaTeX figure dependencies; never delete files."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
FONT_SUFFIXES = {".ttf", ".otf", ".ttc", ".otc", ".woff", ".woff2", ".pfb", ".pfa"}
GRAPHICS = re.compile(r"\\(?:includegraphics|includepdf)\*?\s*(?:\[[^\]]*\]\s*)?\{([^{}]+)\}")
EXTENSIONS = (".pdf", ".png", ".jpg", ".jpeg", ".eps")


def git_paths(root: Path, *args: str) -> set[str]:
    data = subprocess.check_output(["git", "-C", str(root), "ls-files", "-z", *args])
    return {p.decode("utf-8") for p in data.split(b"\0") if p}


def inspect(root: Path, require_tracked_assets: bool = False) -> dict:
    errors, warnings = [], []
    tracked = git_paths(root)
    for path in sorted(git_paths(root, "-ci", "--exclude-per-directory=.gitignore")):
        errors.append("Tracked ignored file: " + path)

    manifest_path = root / "style/fonts/manifest.json"
    allowed = {}
    if require_tracked_assets and ("style/fonts/manifest.json" not in tracked or not manifest_path.is_file()):
        errors.append("Missing tracked font manifest")
    if manifest_path.exists():
        try:
            for entry in json.loads(manifest_path.read_text(encoding="utf-8"))["vendored"]:
                path, license_path = entry["path"], entry["license"]
                for item in (path, license_path):
                    pp = PurePosixPath(item)
                    if pp.is_absolute() or ".." in pp.parts or not item.startswith("style/fonts/") or item.startswith("style/fonts/local/"):
                        raise ValueError("Invalid font manifest path: " + item)
                    if item not in tracked or not (root / item).is_file():
                        raise ValueError("Untracked or missing font/license: " + item)
                if not entry["source"].startswith("https://"):
                    raise ValueError("Font source must be HTTPS")
                if hashlib.sha256((root / path).read_bytes()).hexdigest() != entry["sha256"]:
                    raise ValueError("Font checksum mismatch: " + path)
                allowed[path] = entry
        except (OSError, KeyError, TypeError, ValueError) as exc:
            errors.append("Font manifest: " + str(exc))
    for path in sorted(tracked):
        if PurePosixPath(path).suffix.lower() in FONT_SUFFIXES and path not in allowed:
            errors.append("Unregistered font binary: " + path)

    latex = root / "latex"
    assets = set()
    for source in sorted(latex.rglob("*.tex")):
        if "build" in source.relative_to(latex).parts:
            continue
        text = re.sub(r"(?<!\\)%[^\n]*", "", source.read_text(encoding="utf-8"))
        for match in GRAPHICS.finditer(text):
            name = match[1].strip()
            if "\\" in name or "#" in name:
                warnings.append("Dynamic graphic path; compiler must resolve: " + name)
                continue
            rel = PurePosixPath(name)
            if rel.is_absolute() or ".." in rel.parts or re.match(r"^[A-Za-z]:", name):
                errors.append("Nonportable graphic path: " + name)
                continue
            candidates = [latex / name] if rel.suffix else [latex / (name + ext) for ext in EXTENSIONS]
            found = next((p for p in candidates if p.is_file()), None)
            if not found:
                errors.append(f"Missing figure in {source.relative_to(root)}: {name}")
                continue
            path = found.relative_to(root).as_posix()
            assets.add(path)
            if path not in tracked:
                msg = "Untracked figure selected by local build: " + path
                (errors if require_tracked_assets else warnings).append(msg)
    # Duplicate assets and large data are intentionally NOT removed by this check.
    return {"ok": not errors, "errors": errors, "warnings": warnings,
            "tracked_count": len(tracked), "literal_assets": sorted(assets)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-tracked-assets", action="store_true")
    args = parser.parse_args()
    result = inspect(ROOT, args.require_tracked_assets)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
