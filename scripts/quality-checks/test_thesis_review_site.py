"""Test review packaging, version provenance, and workflow trust boundaries."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import tempfile
import unittest

import yaml
from build_review_site import build_site, copy_build
from check_preview_pdf import validate

ROOT = Path(__file__).resolve().parents[2]
A, B, C = "a"*40, "b"*40, "c"*40


class SiteTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.preview = self.root / "preview"
        self.preview.mkdir()
        self.out = self.root / "out"
        self.prs = [{"number": 3, "title": "<script>not HTML</script>", "draft": True,
                     "head": B, "base": A}]

    def build(self, prefix, mode="full", source=B, head=B, base=A, files=("thesis.pdf",)):
        target = self.preview / prefix
        target.mkdir(parents=True, exist_ok=True)
        (target / "source-commit.txt").write_text(source)
        (target / "build-meta.json").write_text(json.dumps({
            "schema": 1, "mode": mode, "source": source, "head": head, "base": base,
            "run": "123", "built_at": "2026-12-11T12:00:00+00:00"}))
        for name in files:
            (target / name).write_bytes(b"%PDF-1.5\n" + name.encode())
        return target

    def index(self):
        return build_site(self.preview, self.out, ROOT / "site", self.prs, A)

    def test_active_pr_full_quick_base_and_previous_provenance(self):
        target = self.build("pr/3", files=("thesis.pdf", "thesis-diff.pdf", "base.pdf", "previous.pdf", "incremental.pdf"))
        (target / "previous-source.txt").write_text(C)
        self.build("quick/3", "quick", files=("thesis.pdf", "thesis-diff.pdf"))
        self.build("pr/99")
        data = self.index()
        entry = next(e for e in data["entries"] if e["id"] == "pr-3")
        self.assertEqual(entry["full"]["base"], A)
        self.assertEqual(entry["full"]["previous_source"], C)
        self.assertEqual(set(entry["full"]["files"]), {"full","diff","base","previous","incremental"})
        self.assertEqual(set(entry["quick"]["files"]), {"full"})
        self.assertFalse((self.out / "pdf/pr-99").exists())
        self.assertFalse((self.out / "pdf/pr-3/quick/thesis-diff.pdf").exists())
        file = entry["full"]["files"]["full"]
        self.assertEqual(hashlib.sha256((self.out / file["path"]).read_bytes()).hexdigest(), file["sha"])

    def test_legacy_main_and_tag_are_available(self):
        target = self.build("main", source=A)
        (target / "build-meta.json").unlink()
        self.build("tags/v1.0.0", source=C)
        data = self.index()
        self.assertEqual(data["entries"][0]["full"]["source"], A)
        self.assertIn("tag-v1.0.0", [e["id"] for e in data["entries"]])

    def test_closed_pr_and_arbitrary_html_are_not_copied(self):
        target = self.build("pr/3")
        (target / "evil.html").write_text("<script>alert(1)</script>")
        (target / "build-report.md").write_text("![bad](https://example.invalid)")
        self.build("pr/99")
        self.index()
        self.assertFalse(any(self.out.rglob("evil.html")))
        self.assertFalse(any(self.out.rglob("build-report.md")))
        self.assertFalse((self.out / "pdf/pr-99").exists())

    def test_merged_history_retains_diff_and_exact_baseline(self):
        self.build("pr/3")
        self.build("pr/2", files=("thesis.pdf","thesis-diff.pdf","base.pdf"))
        self.build("quick/2", mode="quick")
        self.build("pr/99")
        self.prs.append({"number": 2, "title": "Merged", "head": B, "base": A,
                         "merged_at": "2026-12-10T00:00:00Z"})
        e = next(x for x in self.index()["entries"] if x["id"] == "pr-2")
        self.assertEqual(e["kind"], "merged_pr")
        self.assertEqual(set(e["full"]["files"]), {"full","diff","base"})
        self.assertNotIn("quick", e)
        self.assertFalse((self.out / "pdf/pr-99").exists())

    def test_merged_limit_and_missing_build(self):
        for n in range(10, 23):
            self.prs.append({"number": n, "title": str(n), "head": B, "base": A,
                             "merged_at": f"2026-12-{n:02d}T00:00:00Z"})
            if n != 22:
                self.build(f"pr/{n}")
        data = self.index()
        ids = [e["number"] for e in data["entries"] if e["kind"] == "merged_pr"]
        self.assertEqual(ids, list(range(21, 11, -1)))

    def test_history_budget_preserves_active_and_tags(self):
        from unittest.mock import patch
        self.build("pr/3")
        self.build("pr/2")
        self.build("tags/v1.0")
        self.prs.append({"number": 2, "title": "Merged", "head": B, "base": A,
                         "merged_at": "2026-12-10T00:00:00Z"})
        with patch("build_review_site.HISTORY_BUDGET", 1):
            ids = [e["id"] for e in self.index()["entries"]]
        self.assertIn("pr-3", ids)
        self.assertIn("tag-v1.0", ids)
        self.assertNotIn("pr-2", ids)

    def test_release_assets_are_content_addressed(self):
        data = self.index()
        html = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertRegex(data["release"], r"^[a-f0-9]{16}$")
        self.assertIn('data-release="' + data["release"] + '"', html)
        for name, relative in data["assets"].items():
            payload = (self.out / relative).read_bytes()
            self.assertEqual(payload, (ROOT / "site" / name).read_bytes())
            self.assertIn(hashlib.sha256(payload).hexdigest()[:16], relative)
            self.assertIn('"' + relative + '"', html)
        self.assertNotIn('src="app.js"', html)
        self.assertNotIn('href="style.css"', html)
        self.assertIn("startup-fallback", html)
        self.assertIn("blob/preview/main/thesis.pdf", html)

    def test_asset_update_changes_release_and_script_path(self):
        data = self.index()
        source = self.root / "modified"
        shutil.copytree(ROOT / "site", source)
        with (source / "app.js").open("a", encoding="utf-8") as stream:
            stream.write("\n// release test\n")
        other = self.root / "new_site"
        changed = build_site(self.preview, other, source, self.prs, A)
        self.assertNotEqual(data["release"], changed["release"])
        self.assertNotEqual(data["assets"]["app.js"], changed["assets"]["app.js"])
        self.assertEqual(data["assets"]["style.css"], changed["assets"]["style.css"])

    def test_bad_pdf_and_inconsistent_metadata_fail(self):
        target = self.build("pr/3")
        (target / "thesis.pdf").write_text("not a pdf")
        with self.assertRaisesRegex(ValueError, "Invalid PDF"):
            self.index()
        shutil.rmtree(self.out)
        (target / "thesis.pdf").write_bytes(b"%PDF-1.5")
        (target / "source-commit.txt").write_text(C)
        with self.assertRaisesRegex(ValueError, "Inconsistent"):
            self.index()

    def test_symlink_is_rejected(self):
        target = self.build("pr/3")
        (target / "thesis.pdf").unlink()
        try:
            (target / "thesis.pdf").symlink_to(ROOT / "README.md")
        except (OSError, NotImplementedError):
            self.skipTest("symlinks not available")
        with self.assertRaisesRegex(ValueError, "Symlink"):
            self.index()

    def test_missing_previous_provenance_never_exposes_incremental(self):
        self.build("pr/3", files=("thesis.pdf","previous.pdf","incremental.pdf"))
        e = self.index()["entries"][1]
        self.assertNotIn("incremental", e["full"]["files"])
        self.assertNotIn("previous", e["full"]["files"])

    def test_quick_validation_rejects_unresolved_log(self):
        target = self.build("pr/3")
        log = target / "main.log"
        log.write_text("LaTeX Warning: Citation 'missing' undefined")
        with self.assertRaisesRegex(ValueError, "Final log"):
            validate(target / "thesis.pdf", log)
        log.write_text("clean log")
        validate(target / "thesis.pdf", log)


class ReviewWorkflowTests(unittest.TestCase):
    def workflow(self, name):
        return yaml.load((ROOT / ".github/workflows" / name).read_text(encoding="utf-8"), Loader=yaml.BaseLoader)

    def test_quick_never_replaces_required_gate(self):
        full = self.workflow("thesis-ci.yml")
        quick = self.workflow("thesis-quick.yml")
        self.assertEqual(full["jobs"]["build"]["name"], "Thesis build gate")
        self.assertNotIn("draft", full["jobs"]["build"].get("if",""))
        self.assertIn("github.event.pull_request.draft", quick["jobs"]["quick"]["if"])
        pub = quick["jobs"]["publish"]
        self.assertIn("head.repo.full_name == github.repository", pub["if"])
        self.assertEqual(pub["permissions"], {"contents": "write"})
        shell = next(s["run"] for s in pub["steps"] if s.get("id") == "publish")
        self.assertIn('target="quick/$PR_NUMBER"', shell)
        self.assertNotIn('target="pr/$PR_NUMBER"', shell)
        self.assertNotIn("git push --force", shell)

    def test_pages_deployment_is_trusted_default_branch_and_read_only_packaging(self):
        w = self.workflow("thesis-pages.yml")
        self.assertNotIn("pull_request_target", w["on"])
        self.assertIn("workflow_run", w["on"])
        package = w["jobs"]["package"]
        self.assertIn("refs/heads/main", package["if"])
        self.assertEqual(package["permissions"]["contents"], "read")
        checkout = [s for s in package["steps"] if "actions/checkout@" in s.get("uses","")]
        self.assertEqual([s["with"]["ref"] for s in checkout], ["main","preview"])
        self.assertEqual(w["jobs"]["deploy"]["permissions"]["contents"],"read")
        self.assertEqual(w["jobs"]["deploy"]["permissions"]["pages"],"write")
        for job in w["jobs"].values():
            for step in job["steps"]:
                self.assertNotIn("download-artifact", step.get("uses",""))

    @unittest.skipUnless(shutil.which("bash"), "Bash not installed")
    def test_added_workflow_shell_syntax_and_pins(self):
        for name in ("thesis-quick.yml","thesis-pages.yml"):
            for job in self.workflow(name)["jobs"].values():
                for step in job["steps"]:
                    if "uses" in step:
                        self.assertRegex(step["uses"], r"@[0-9a-f]{40}$")
                    if "run" in step:
                        subprocess.run(["bash","-n"], input=step["run"], text=True, check=True)


if __name__ == "__main__":
    unittest.main()
