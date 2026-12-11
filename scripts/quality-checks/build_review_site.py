"""Assemble a static, allowlisted review site from trusted source + PDF snapshot.

Never execute files from the preview branch. All labels are JSON data, not HTML.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[2]
SHA = re.compile(r"^[0-9a-f]{40}$")
TAG = re.compile(r"^v[0-9A-Za-z][0-9A-Za-z._-]*$")
FILES = {"full": "thesis.pdf", "diff": "thesis-diff.pdf", "base": "base.pdf",
         "previous": "previous.pdf", "incremental": "incremental.pdf"}
MAX_PDF = 100 * 1024**2
MAX_SITE = 800 * 1024**2
MAX_MERGED = 10
HISTORY_BUDGET = 600 * 1024**2


def sha(value):
    return value if isinstance(value, str) and SHA.fullmatch(value) else ""


def safe_file(root: Path, relative: str) -> Path | None:
    pp = PurePosixPath(relative)
    if pp.is_absolute() or ".." in pp.parts:
        raise ValueError("Unsafe relative path")
    path = root
    for part in pp.parts:
        path = path / part
        if path.is_symlink():
            raise ValueError("Symlink in preview: " + relative)
    return path if path.is_file() else None


def small_text(root: Path, relative: str) -> str:
    path = safe_file(root, relative)
    if path is None:
        return ""
    if path.stat().st_size > 16384:
        raise ValueError("Oversized metadata: " + relative)
    return path.read_text(encoding="utf-8").strip()


def copy_pdf(root: Path, out: Path, relative: str, dest: str) -> dict | None:
    source = safe_file(root, relative)
    if source is None:
        return None
    if source.stat().st_size > MAX_PDF:
        raise ValueError("Oversized PDF: " + relative)
    with source.open("rb") as stream:
        if stream.read(5) != b"%PDF-":
            raise ValueError("Invalid PDF: " + relative)
    target = out / dest
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    with target.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"path": dest, "sha": digest}


def copy_build(preview: Path, out: Path, prefix: str, ident: str, mode: str) -> dict | None:
    if safe_file(preview, prefix + "/thesis.pdf") is None:
        return None
    source = sha(small_text(preview, prefix + "/source-commit.txt"))
    raw = small_text(preview, prefix + "/build-meta.json")
    meta = json.loads(raw) if raw else {}
    if raw and (meta.get("schema") != 1 or meta.get("mode") != mode or
                not source or source != sha(meta.get("source"))):
        raise ValueError("Inconsistent build metadata: " + prefix)
    if not source:
        return None
    base = sha(meta.get("base"))
    previous = sha(small_text(preview, prefix + "/previous-source.txt"))
    if previous == source or safe_file(preview, prefix + "/previous.pdf") is None:
        previous = ""
    files = {}
    for key, filename in FILES.items():
        if key != "full" and mode == "quick":
            continue
        if key == "base" and not base:
            continue
        if key in ("previous", "incremental") and not previous:
            continue
        item = copy_pdf(preview, out, prefix + "/" + filename,
                        "pdf/" + ident + "/" + mode + "/" + filename)
        if item:
            files[key] = item
    run = str(meta.get("run", ""))
    when = str(meta.get("built_at", ""))
    return {"mode": mode, "source": source, "head": sha(meta.get("head")),
            "base": base, "previous_source": previous, "run": run if run.isdigit() else "",
            "built_at": when if re.fullmatch(r"[0-9T:.+Z-]{10,40}", when) else "",
            "files": files}


def build_site(preview: Path, out: Path, source: Path, prs: list[dict], main_sha: str) -> dict:
    if out.exists() and any(out.iterdir()):
        raise ValueError("Output directory must be empty")
    out.mkdir(parents=True, exist_ok=True)
    # Content-address the coupled HTML/CSS/JS release. A new HTML must never
    # fetch a stale, unversioned application bundle.
    asset_dir = out / "assets"
    asset_dir.mkdir()
    template = (source / "index.html").read_text(encoding="utf-8")
    assets = {}
    release_hash = hashlib.sha256(template.encode("utf-8"))
    for name in ("style.css", "app.js"):
        content = (source / name).read_bytes()
        release_hash.update(content)
        digest = hashlib.sha256(content).hexdigest()
        stem, suffix = name.rsplit(".", 1)
        relative = f"assets/{stem}.{digest[:16]}.{suffix}"
        (out / relative).write_bytes(content)
        assets[name] = relative
    release = release_hash.hexdigest()[:16]
    html = template.replace("__REVIEW_RELEASE__", release)
    for name, relative in assets.items():
        html = html.replace('href="' + name + '"', 'href="' + relative + '"')
        html = html.replace('src="' + name + '"', 'src="' + relative + '"')
    (out / "index.html").write_text(html, encoding="utf-8")
    (out / ".nojekyll").touch()
    (out / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    entries = [{"id": "main", "kind": "main", "title": "main · 最新稳定版",
                "head": sha(main_sha), "base": "", "full": copy_build(preview, out, "main", "main", "full")}]
    for pr in sorted((p for p in prs if not p.get("merged_at")), key=lambda p: p["number"]):
        number = pr["number"]
        if type(number) is not int or number < 1:
            raise ValueError("Invalid PR number")
        ident = "pr-" + str(number)
        title = str(pr.get("title", ""))[:250]
        entries.append({"id": ident, "kind": "pr", "number": number,
                        "title": f"PR #{number} · {title}", "draft": bool(pr.get("draft")),
                        "head": sha(pr.get("head")), "base": sha(pr.get("base")),
                        "full": copy_build(preview, out, "pr/" + str(number), ident, "full"),
                        "quick": copy_build(preview, out, "quick/" + str(number), ident, "quick")})
    tags = preview / "tags"
    if tags.is_symlink():
        raise ValueError("Symlink tags directory")
    if tags.is_dir():
        for folder in sorted(tags.iterdir(), reverse=True):
            if folder.is_symlink():
                raise ValueError("Symlink tag folder")
            if not folder.is_dir() or not TAG.fullmatch(folder.name):
                continue
            ident = "tag-" + folder.name
            build = copy_build(preview, out, "tags/" + folder.name, ident, "full")
            if build:
                entries.append({"id": ident, "kind": "tag", "title": "里程碑 · " + folder.name,
                                "head": build["source"], "base": "", "full": build})
    # Keep active PRs and milestone archives ahead of optional merged history.
    history = sorted((p for p in prs if p.get("merged_at")), key=lambda p: (str(p["merged_at"]), p["number"]), reverse=True)
    used = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    retained = 0
    for pr in history:
        if retained >= MAX_MERGED:
            break
        number = pr["number"]
        if type(number) is not int or number < 1:
            raise ValueError("Invalid merged PR number")
        ident = "pr-" + str(number)
        prefix = "pr/" + str(number)
        if not safe_file(preview, prefix + "/thesis.pdf"):
            continue
        size = sum(p.stat().st_size for name in FILES.values() if (p := safe_file(preview, prefix + "/" + name)))
        if used + size > HISTORY_BUDGET:
            continue
        full = copy_build(preview, out, prefix, ident, "full")
        if not full:
            continue
        entries.append({"id": ident, "kind": "merged_pr", "number": number,
                        "title": f"PR #{number} · {str(pr.get('title', ''))[:250]}",
                        "head": sha(pr.get("head")), "base": sha(pr.get("base")),
                        "merged_at": str(pr["merged_at"]), "full": full})
        used += size
        retained += 1
    data = {"schema": 1, "release": release, "assets": assets, "generated_at": datetime.now(timezone.utc).isoformat(), "entries": entries}
    (out / "manifest.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return data


def install_pdfjs(source: Path, out: Path) -> None:
    lock = json.loads((source / "pdfjs-lock.json").read_text(encoding="utf-8"))
    version = lock["version"]
    expected = f"https://github.com/mozilla/pdf.js/releases/download/v{version}/pdfjs-{version}-dist.zip"
    if not re.fullmatch(r"\d+\.\d+\.\d+", version) or lock["url"] != expected:
        raise ValueError("Unexpected PDF.js release URL")
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / "pdfjs.zip"
        with urllib.request.urlopen(expected, timeout=60) as response, archive.open("wb") as target:
            shutil.copyfileobj(response, target)
        with archive.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != lock["sha256"]:
                raise ValueError("PDF.js release checksum mismatch")
        vendor = out / "vendor" / "pdfjs"
        vendor.mkdir(parents=True)
        with zipfile.ZipFile(archive) as z:
            for item in z.infolist():
                pp = PurePosixPath(item.filename)
                if pp.is_absolute() or ".." in pp.parts or "\\" in item.filename or stat.S_ISLNK(item.external_attr >> 16):
                    raise ValueError("Unsafe PDF.js archive member")
            z.extractall(vendor)
        for name in ("web/viewer.html", "build/pdf.mjs", "build/pdf.worker.mjs"):
            if not (vendor / name).is_file():
                raise ValueError("Incomplete PDF.js viewer: " + name)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--prs", type=Path, required=True)
    parser.add_argument("--main-sha", required=True)
    parser.add_argument("--without-viewer", action="store_true", help="Index-only local test")
    args = parser.parse_args()
    data = build_site(args.preview, args.out, ROOT / "site",
                      json.loads(args.prs.read_text(encoding="utf-8")), args.main_sha)
    if not args.without_viewer:
        install_pdfjs(ROOT / "site", args.out)
    size = sum(p.stat().st_size for p in args.out.rglob("*") if p.is_file())
    if size > MAX_SITE:
        raise ValueError("Review site exceeds 800 MiB soft limit; archive/prune deliberately")
    print(f"Packaged {len(data['entries'])} entries, {size / 1024**2:.2f} MiB")


if __name__ == "__main__":
    main()
