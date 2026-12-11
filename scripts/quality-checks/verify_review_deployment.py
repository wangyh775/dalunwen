"""Validate the public deployed Pages site, not only the uploaded artifact."""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import sys
import time
from urllib.parse import urljoin, urlencode, urlsplit
from urllib.request import Request, urlopen

from playwright.sync_api import sync_playwright

ORIGIN = "https://wangyh775.github.io/dalunwen/"


def get(path: str, nonce: str) -> bytes:
    url = urljoin(ORIGIN, path) + "?" + urlencode({"verify": nonce})
    with urlopen(Request(url, headers={"Cache-Control": "no-cache", "User-Agent": "Thesis-Pages-verify/1"}), timeout=20) as response:
        if not response.geturl().startswith(ORIGIN):
            raise ValueError("Unexpected Pages redirect")
        return response.read()


def inspect(expected: str) -> dict:
    nonce = str(time.time_ns())
    raw = get("manifest.json", nonce)
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Public manifest has not reached expected deployment")
    data = json.loads(raw)
    release = data["release"]
    if not re.fullmatch(r"[0-9a-f]{16}", release):
        raise ValueError("Unexpected release ID")
    html = get("index.html", nonce).decode("utf-8")
    if 'data-release="' + release + '"' not in html:
        raise ValueError("Public HTML and manifest release mismatch")
    for name in ("style.css", "app.js"):
        path = data["assets"][name]
        if not re.fullmatch(r"assets/(?:style|app)\.[0-9a-f]{16}\.(?:css|js)", path):
            raise ValueError("Unexpected asset path")
        digest = hashlib.sha256(get(path, nonce)).hexdigest()[:16]
        if digest not in path or '"' + path + '"' not in html:
            raise ValueError("Public asset content mismatch: " + name)
    return data


def browser_check(data: dict) -> None:
    browser_path = shutil.which("google-chrome") or shutil.which("chromium")
    if not browser_path:
        raise RuntimeError("Chrome missing")
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=browser_path, args=["--no-sandbox"])
        try:
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(ORIGIN + "?" + urlencode({"v": "main", "mode": "auto", "verify": time.time_ns()}), timeout=45000)
            page.wait_for_function("document.documentElement.dataset.boot==='ready'", timeout=45000)
            page.wait_for_function("document.querySelector('iframe')?.contentWindow.PDFViewerApplication?.pdfDocument?.numPages>0", timeout=90000)
            if page.locator("html").get_attribute("data-release") != data["release"]:
                raise RuntimeError("Browser loaded a different release")
            if not page.locator("[data-version=main]").count():
                raise RuntimeError("main version missing")
            history = next((e for e in data["entries"] if e["kind"] == "merged_pr" and e.get("full", {}).get("files", {}).get("diff")), None)
            if history:
                page.locator("[data-version=" + history["id"] + "]").click()
                page.locator("[data-mode=diff]").click()
                page.wait_for_function("document.querySelector('iframe')?.contentWindow.PDFViewerApplication?.pdfDocument?.numPages>0", timeout=90000)
            if errors:
                raise RuntimeError("Browser JavaScript errors: " + "; ".join(errors[:3]))
            print("Public Pages browser verified:", data["release"], "main PDF", "historical Diff" if history else "(no historical Diff available)")
        finally:
            browser.close()


def main() -> None:
    expected = os.environ["EXPECTED_MANIFEST_SHA"]
    if not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise ValueError("Invalid expected manifest digest")
    for attempt in range(6):
        try:
            data = inspect(expected)
            break
        except (OSError, ValueError, KeyError) as exc:
            print(f"Public deployment attempt {attempt+1}: {exc}", flush=True)
            if attempt == 5:
                raise
            time.sleep(15)
    browser_check(data)


if __name__ == "__main__":
    main()
