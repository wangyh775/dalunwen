"""Compile changed thesis inputs before delivery; also usable as a Codex Stop hook.

The gate uses the standard library; the SSOT checker requires PyYAML.
State and command output stay in latex/build. Source files are never rewritten.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

from check_repository import inspect as inspect_repository

ROOT = Path(__file__).resolve().parents[2]
SOURCE_SUFFIXES = {".tex", ".bib", ".sty", ".cls", ".bbx", ".cbx", ".def",
                   ".cfg", ".png", ".jpg", ".jpeg", ".pdf", ".eps", ".svg"}


def fingerprint(root: Path) -> str:
    """Include source paths and bytes; exclude generated build output."""
    latex = root / "latex"
    paths = [p for p in latex.rglob("*") if p.is_file()
             and "build" not in p.relative_to(latex).parts
             and (p.suffix.lower() in SOURCE_SUFFIXES or p.name == "latexmkrc")]
    paths += [p for p in (root / "style" / "latex").rglob("*") if p.is_file()]
    paths += [root / "style" / "fonts" / "manifest.json", root / ".gitignore",
              root / "scripts" / "quality-checks" / "check_repository.py"]
    paths += [p for p in (root / "data" / "ssot").rglob("*.yaml") if p.is_file()]
    paths += [root / "data" / "ssot.yaml", root / "scripts" / "verify_citations.py",
              root / "scripts" / "ssot_manager.py",
              root / "scripts" / "quality-checks" / "thesis_build_gate.py",
              root / "scripts" / "quality-checks" / "invoke_thesis_build.ps1"]
    digest = hashlib.sha256()
    for path in sorted(set(paths)):
        if path.is_file():
            digest.update(path.relative_to(root).as_posix().encode("utf-8") + b"\0")
            digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def read_state(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def log_errors(text: str) -> list[str]:
    patterns = (r"^!", r"Citation .+ undefined", r"Reference .+ undefined",
                r"There were undefined (?:citations|references)",
                r"Please \(re\)run Biber", r"Rerun to get cross-references right")
    return [line.strip() for line in text.splitlines()
            if any(re.search(pattern, line, re.I) for pattern in patterns)]


def outputs(root: Path) -> dict:
    result = {}
    for name in ("main.pdf", "main.log"):
        path = root / "latex" / "build" / name
        if path.is_file():
            result[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def source_pollution(root: Path) -> list[str]:
    """Detect stray compiler outputs, including when the cached build is unchanged."""
    suffixes = {".aux", ".log", ".bcf", ".bbl", ".blg", ".fls", ".xdv", ".toc", ".out",
                ".lof", ".lot", ".fdb_latexmk"}
    return [str(p) for p in (root / "latex").iterdir() if p.is_file()
            and (p.suffix.lower() in suffixes or p.name == "main.pdf" or p.name.endswith(".synctex.gz"))]


@contextmanager
def build_lock(path: Path):
    """OS releases this lock if the process exits, including interrupted builds."""
    stream = path.open("a+b")
    if not path.stat().st_size:
        stream.write(b"0")
        stream.flush()
    stream.seek(0)
    try:
        if os.name == "nt":
            import msvcrt
            deadline = time.monotonic() + 600
            while True:
                try:
                    msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError:
                    if time.monotonic() >= deadline:
                        raise RuntimeError("Another thesis build still holds the build lock")
                    time.sleep(1)
        else:
            import fcntl
            fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        yield
    finally:
        stream.close()


def verify(root: Path, force: bool = False, mode: str = "preview", require_tracked_assets: bool = False) -> dict:
    if mode not in {"preview", "release"}:
        raise ValueError("Invalid font mode")
    build = root / "latex" / "build"
    build.mkdir(exist_ok=True)
    state_path = build / "build_verification.json"
    console_path = build / "build_verification_console.log"
    with build_lock(build / "build_verification.lock"):
        # Always recheck Git policy before a cached success, including staged files.
        repo_check = inspect_repository(root, require_tracked_assets) if (root / ".git").exists() else {"ok": True, "warnings": [], "errors": [], "skipped": True}
        (build / "repository-check.json").write_text(json.dumps(repo_check, ensure_ascii=False, indent=2), encoding="utf-8")
        source_hash = fingerprint(root)
        previous = read_state(state_path)
        mode_file = build / "font-mode.tex"
        mode_text = r"\def\ThesisFontMode{" + mode + "}\n"
        mode_changed = not mode_file.exists() or mode_file.read_text(encoding="utf-8") != mode_text
        if mode_changed:
            mode_file.write_text(mode_text, encoding="utf-8")
        force = force or mode_changed or previous.get("font_mode") != mode
        if not repo_check["ok"]:
            result = {"ok": False, "font_mode": mode, "errors": repo_check["errors"], "repository": repo_check}
            state_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
            return result
        if (not force and previous.get("ok")
                and not source_pollution(root)
                and previous.get("source_hash") == source_hash
                and set(previous.get("outputs", {})) == {"main.pdf", "main.log"}
                and previous["outputs"] == outputs(root)):
            return {**previous, "cached": True, "repository": repo_check}
        result = {"ok": False, "source_hash": source_hash, "cached": False,
                  "console_log": str(console_path), "errors": [], "font_mode": mode, "repository": repo_check}
        checker = root / "scripts" / "verify_citations.py"
        ssot_checker = root / "scripts" / "ssot_manager.py"
        commands = [[sys.executable, str(ssot_checker), "export-latex", "--check"],
                    [sys.executable, str(checker), str(root / "latex")],
                    ["latexmk", "-xelatex", *(["-g"] if force else []), "main.tex"]]
        result["commands"] = commands
        try:
            env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
            with console_path.open("w", encoding="utf-8") as console:
                for command in commands:
                    console.write(json.dumps(command, ensure_ascii=False) + "\n")
                    console.flush()
                    process = subprocess.run(command, cwd=root / "latex", env=env,
                                             stdout=console, stderr=subprocess.STDOUT)
                    if process.returncode:
                        raise RuntimeError(f"Command failed ({process.returncode}); see {console_path}")
            log = build / "main.log"
            if not log.is_file() or not (build / "main.pdf").is_file():
                raise RuntimeError("Build did not produce main.log and main.pdf")
            log_text = log.read_text(encoding="utf-8", errors="replace")
            result["errors"] = log_errors(log_text)
            if (root / "style" / "latex" / "thesis-fonts.tex").is_file() and "THESIS-FONT-MODE: " + mode not in log_text:
                result["errors"].append("Requested font mode not confirmed by LaTeX log")
            pollution = source_pollution(root)
            if pollution:
                result["errors"].append("Unexpected source-root outputs: " + ", ".join(pollution))
            if source_hash != fingerprint(root):
                result["errors"].append("Sources changed during build; run verification again")
            result["ok"] = not result["errors"]
            result["outputs"] = outputs(root)
        except (OSError, RuntimeError) as error:
            result["errors"].append(str(error))
        result["verified_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        temporary = state_path.with_suffix(".tmp")
        temporary.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary.replace(state_path)
        return result


def hook_response(result: dict, event: dict) -> dict:
    if result["ok"]:
        return {} if result.get("cached") else {"systemMessage": "Thesis SSOT, build and citation checks passed."}
    reason = ("Thesis verification failed. Repair only within the user's authorized task scope, "
              "then rerun the build gate; otherwise report the blocker without changing sources. "
              "Do not report the PDF as verified. " + "; ".join(result["errors"][:8])
              + " State: " + str(ROOT / "latex" / "build" / "build_verification.json"))
    if event.get("stop_hook_active"):
        return {"systemMessage": reason + " Automatic continuation is limited to one retry; report unresolved errors."}
    return {"decision": "block", "reason": reason}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hook", action="store_true")
    parser.add_argument("--mode", choices=("preview", "release"), default="preview")
    parser.add_argument("--require-tracked-assets", action="store_true")
    parser.add_argument("--force", action="store_true", help="Force a latexmk rebuild")
    args = parser.parse_args()
    event = json.load(sys.stdin) if args.hook else {}
    if args.hook and event.get("hook_event_name") != "Stop":
        print("{}")
        return 0
    try:
        result = verify(ROOT, args.force, args.mode, args.require_tracked_assets)
    except Exception as error:
        result = {"ok": False, "errors": [str(error)]}
    response = hook_response(result, event) if args.hook else result
    print(json.dumps(response, ensure_ascii=True, indent=2))
    return 0 if args.hook or result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
