"""Real headless browser smoke test with the pinned PDF.js release."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import shutil
import tempfile
import threading

import fitz
from playwright.sync_api import sync_playwright
from build_review_site import build_site, install_pdfjs, ROOT

A, B = "a"*40, "b"*40


def pdf(path: Path, label: str):
    with fitz.open() as doc:
        for i in range(2):
            page = doc.new_page()
            page.insert_text((72, 72), f"{label} page {i+1}")
        doc.set_toc([[1, "Chapter 1", 1], [1, "Chapter 2", 2]])
        doc.save(path)


def main():
    browser_path = shutil.which("google-chrome") or shutil.which("chromium")
    if not browser_path:
        raise RuntimeError("Google Chrome or Chromium must be installed on the runner")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        preview = root / "preview"
        target = preview / "pr/3"
        target.mkdir(parents=True)
        pdf(target / "thesis.pdf", "After")
        pdf(target / "base.pdf", "Before")
        pdf(target / "thesis-diff.pdf", "Diff")
        (target / "source-commit.txt").write_text(B)
        (target / "build-meta.json").write_text(json.dumps({
            "schema": 1, "mode": "full", "source": B, "head": B, "base": A,
            "run": "123", "built_at": "2026-12-11T12:00:00+00:00"}))
        prs = [{"number": 3, "title": "Browser smoke", "head": B, "base": A, "draft": True}]
        out = root / "site"
        build_site(preview, out, ROOT / "site", prs, A)
        install_pdfjs(ROOT / "site", out)
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(out)))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=browser_path, args=["--no-sandbox"])
                page = browser.new_page(viewport={"width": 1440, "height": 900})
                page.route("https://api.github.com/**", lambda route: route.fulfill(status=403, body="{}"))
                page.goto(f"http://127.0.0.1:{server.server_port}/?v=pr-3&mode=compare")
                page.wait_for_function("document.querySelectorAll('iframe').length===2")
                # Poll from the same-origin outer page. Do not evaluate strings inside
                # PDF.js's strict-CSP viewer or weaken its Content Security Policy.
                for i in range(2):
                    page.wait_for_function(
                        "(i) => document.querySelectorAll('iframe')[i]?.contentWindow.PDFViewerApplication?.pdfDocument?.numPages === 2",
                        arg=i, timeout=60000)
                page.wait_for_function("document.querySelector('#chapter').options.length >= 3", timeout=30000)
                page.select_option("#chapter", "2")
                page.wait_for_function("() => document.querySelectorAll('iframe')[1]?.contentWindow.PDFViewerApplication?.pdfViewer?.currentPageNumber === 2")
                page.select_option("#mode", "diff")
                page.wait_for_function("document.querySelectorAll('iframe').length===1")
                page.wait_for_function("() => document.querySelector('iframe')?.contentWindow.PDFViewerApplication?.pdfDocument?.numPages === 2", timeout=60000)
                page.select_option("#mode", "compare")
                page.wait_for_function("document.querySelectorAll('iframe').length===2")
                page.wait_for_function("() => document.querySelectorAll('iframe')[1]?.contentWindow.PDFViewerApplication?.pdfViewer?.currentPageNumber === 2", timeout=30000)
                page.set_viewport_size({"width": 390, "height": 844})
                assert page.locator("#panes").evaluate("(e)=>getComputedStyle(e).gridTemplateColumns.split(' ').length") == 1
                browser.close()
            print("Browser smoke passed: real PDF.js rendering, compare, bookmarks, diff, page restore, mobile stack.")
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    main()
