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
        history = preview / "pr/2"
        shutil.copytree(target, history)
        prs = [{"number": 3, "title": "Browser smoke", "head": B, "base": A, "draft": True},
               {"number": 2, "title": "Merged review", "head": B, "base": A,
                "merged_at": "2026-12-10T00:00:00Z"}]
        out = root / "site"
        manifest = build_site(preview, out, ROOT / "site", prs, A)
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
                page.locator("[data-mode=diff]").click()
                page.wait_for_function("document.querySelectorAll('iframe').length===1")
                page.wait_for_function("() => document.querySelector('iframe')?.contentWindow.PDFViewerApplication?.pdfDocument?.numPages === 2", timeout=60000)
                page.locator("[data-mode=compare]").click()
                page.wait_for_function("document.querySelectorAll('iframe').length===2")
                page.wait_for_function("() => document.querySelectorAll('iframe')[1]?.contentWindow.PDFViewerApplication?.pdfViewer?.currentPageNumber === 2", timeout=30000)
                # Full-height layout, resizable split and optional synchronization.
                # Measure the real layout, including the warning bar and PDF title.
                metrics = page.evaluate("""() => {
                    const rect = s => document.querySelector(s).getBoundingClientRect();
                    return {viewport: innerHeight, iframe: rect('iframe').height,
                            bottom: rect('iframe').bottom, panes: rect('#panes').height,
                            title: rect('.pane-title').height, header: rect('.masthead').height,
                            metadata: rect('.workspace-bar').height, toolbar: rect('.toolbar').height,
                            notice: rect('#notice').height};
                }""")
                print("Desktop layout:", metrics)
                assert metrics["iframe"] >= 740, metrics
                assert abs(metrics["bottom"] - metrics["viewport"]) <= 2, metrics
                assert abs(metrics["iframe"] + metrics["title"] - metrics["panes"]) <= 2, metrics
                handle = page.get_by_role("separator")
                handle.focus()
                handle.press("ArrowRight")
                assert handle.get_attribute("aria-valuenow") == "55"
                page.locator("#reset-split").click()
                assert handle.get_attribute("aria-valuenow") == "50"
                page.wait_for_function("Array.from(document.querySelectorAll('iframe')).every(f=>f.contentWindow.PDFViewerApplication?.pdfDocument?.numPages===2)")
                page.evaluate("document.querySelectorAll('iframe')[0].contentWindow.PDFViewerApplication.pdfViewer.currentPageNumber=1")
                page.evaluate("document.querySelectorAll('iframe')[1].contentWindow.PDFViewerApplication.pdfViewer.currentPageNumber=1")
                page.locator("#sync").check()
                page.evaluate("document.querySelectorAll('iframe')[1].contentWindow.PDFViewerApplication.pdfViewer.currentPageNumber=2")
                page.wait_for_function("document.querySelectorAll('iframe')[0].contentWindow.PDFViewerApplication.pdfViewer.currentPageNumber===2")
                page.locator("#sync").uncheck()
                page.locator("#sidebar-toggle").click()
                assert not page.locator("#sidebar").is_visible()
                page.locator("#zen").click()
                assert not page.locator(".masthead").is_visible()
                assert page.locator("iframe").first.bounding_box()["height"] >= 890
                page.locator("#exit-zen").click()
                page.locator("#sidebar-toggle").click()
                page.locator("#version-search").fill("Merged")
                page.locator("[data-version=pr-2]").click()
                page.locator("[data-mode=diff]").click()
                page.wait_for_function("document.querySelectorAll('iframe').length===1")
                assert "pr-2" in page.url
                page.wait_for_function("document.querySelector('iframe')?.contentWindow.PDFViewerApplication?.pdfDocument?.numPages===2")
                page.locator("[data-mode=compare]").click()
                page.wait_for_function("document.querySelectorAll('iframe').length===2")
                page.set_viewport_size({"width": 390, "height": 844})
                assert page.locator("#panes").evaluate("(e)=>getComputedStyle(e).gridTemplateColumns.split(' ').length") == 1
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                # Fault injection: the exact versioned JS is missing (CDN skew).
                page.set_viewport_size({"width": 1440, "height": 900})
                base_url = f"http://127.0.0.1:{server.server_port}/?v=pr-3&mode=auto"
                js_route = "**/" + manifest["assets"]["app.js"]
                page.route(js_route, lambda route: route.abort())
                page.goto(base_url)
                page.wait_for_function("document.documentElement.dataset.boot === 'failed'", timeout=35000)
                assert page.locator("#startup-fallback").is_visible()
                assert page.locator("#startup-fallback a").first.get_attribute("href").endswith("/preview/main/thesis.pdf")
                page.unroute(js_route)
                # Failure and recovery on a missing index.
                index_route = "**/manifest.json*"
                page.route(index_route, lambda route: route.fulfill(status=503, body="unavailable"))
                page.goto(base_url)
                page.wait_for_function("document.documentElement.dataset.boot === 'failed'")
                assert "HTTP 503" in page.locator("#startup-detail").inner_text()
                page.unroute(index_route)
                page.locator("#refresh").click()
                page.wait_for_function("document.documentElement.dataset.boot === 'ready'")
                assert not page.locator("#startup-fallback").is_visible()
                page.wait_for_function("document.querySelector('iframe')?.contentWindow.PDFViewerApplication?.pdfDocument?.numPages===2")
                # A cached old HTML/manifest must be rejected, not silently mixed.
                stale = dict(manifest, release="0"*16)
                page.route(index_route, lambda route: route.fulfill(status=200, json=stale))
                page.goto(base_url)
                page.wait_for_function("document.documentElement.dataset.boot === 'failed'")
                assert "不一致" in page.locator("#startup-detail").inner_text()
                page.unroute(index_route)
                page.locator("#refresh").click()
                page.wait_for_function("document.documentElement.dataset.boot === 'ready'")
                print("Startup fault tests passed: missing JS, failed manifest, release mismatch, retry recovery.")
                browser.close()
            print("Browser smoke passed: PDF.js, bookmarks, Diff, position restore, full-height layout, split, sync, zen, merged PR history and mobile stack.")
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    main()
