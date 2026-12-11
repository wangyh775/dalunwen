"""Regression checks for the public/private CI and a real Chinese diff build."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import yaml

from build_thesis_diff import build_diff

ROOT = Path(__file__).resolve().parents[2]


class WorkflowPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflow = yaml.load(
            (ROOT / ".github/workflows/thesis-ci.yml").read_text(encoding="utf-8"),
            Loader=yaml.BaseLoader,
        )

    def test_event_and_required_check_contract(self):
        w = self.workflow
        self.assertIn("pull_request", w["on"])
        self.assertNotIn("pull_request_target", w["on"])
        self.assertEqual(w["jobs"]["build"]["name"], "Thesis build gate")
        self.assertEqual(w["jobs"]["build"]["permissions"], {"contents": "read"})
        self.assertEqual(w["concurrency"]["cancel-in-progress"], "true")

    def test_privileged_jobs_reject_forks(self):
        for name in ("publish", "notify"):
            job = self.workflow["jobs"][name]
            self.assertIn("github.event.pull_request.head.repo.full_name == github.repository", job["if"])
            self.assertNotIn("repository.private == true", job["if"])
            for step in job["steps"]:
                self.assertNotIn("actions/checkout", step.get("uses", ""))
        self.assertEqual(self.workflow["jobs"]["publish"]["permissions"], {"contents": "write"})
        self.assertEqual(self.workflow["jobs"]["notify"]["permissions"], {"pull-requests": "write"})

    def test_publisher_has_freshness_and_non_force_push(self):
        steps = self.workflow["jobs"]["publish"]["steps"]
        shell = next(s["run"] for s in steps if s.get("id") == "publish")
        self.assertIn('check_current\n            if git push origin HEAD:refs/heads/preview', shell)
        self.assertNotIn("git push --force", shell)
        self.assertIn("source-commit.txt", shell)
        self.assertIn("EXPECTED_PRIVATE", shell)
        self.assertIn("open $HEAD_SHA $BASE_SHA", shell)

    def test_actions_are_pinned_and_artifacts_expire(self):
        for job in self.workflow["jobs"].values():
            for step in job["steps"]:
                if "uses" in step:
                    self.assertRegex(step["uses"], r"@[0-9a-f]{40}$")
                if step.get("id") == "upload":
                    self.assertEqual(step["with"]["retention-days"], "30")

    @unittest.skipUnless(shutil.which("bash"), "bash not installed")
    def test_shell_syntax(self):
        for job in self.workflow["jobs"].values():
            for step in job["steps"]:
                if "run" in step:
                    subprocess.run(["bash", "-n"], input=step["run"], text=True, check=True)


class DiffTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.old = Path(self.tmp.name) / "old"
        self.new = Path(self.tmp.name) / "new"
        for folder, text in ((self.old, "旧模型 old model"), (self.new, "新模型 new model")):
            (folder / "chapters").mkdir(parents=True)
            (folder / "main.tex").write_text(
                "\\documentclass{ctexart}\n\\usepackage{amsmath}\n"
                "\\begin{document}\n\\input{chapters/body}\n\\end{document}\n",
                encoding="utf-8",
            )
            (folder / "chapters/body.tex").write_text(text + "\n", encoding="utf-8")

    def test_failed_diff_does_not_leave_stale_pdf(self):
        out = self.new / "build/diff"
        out.mkdir(parents=True)
        (out / "thesis-diff.pdf").write_bytes(b"%PDF-stale")
        with patch("build_thesis_diff.subprocess.run", side_effect=OSError("missing dependency")):
            result = build_diff(self.old, self.new)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["attempts"]), 2)
        self.assertFalse((out / "thesis-diff.pdf").exists())
        self.assertTrue((out / "diff-status.json").exists())

    def test_fallback_is_reported_not_silently_hidden(self):
        def fake_run(command, **kwargs):
            if command[0] == "latexdiff":
                kwargs["stdout"].write(b"valid generated source")
            elif "underline" in " ".join(command):
                raise subprocess.CalledProcessError(1, command)
            else:
                out = Path(next(x.split("=", 1)[1] for x in command if x.startswith("-outdir=")))
                (out / "thesis-diff.pdf").write_bytes(b"%PDF-1.5\n")
                (out / "thesis-diff.log").write_text("clean", encoding="utf-8")
        with patch("build_thesis_diff.subprocess.run", side_effect=fake_run):
            result = build_diff(self.old, self.new)
        self.assertTrue(result["ok"])
        self.assertEqual(result["style"], "CFONT")
        self.assertFalse(result["attempts"][0]["ok"])

    @unittest.skipUnless(all(shutil.which(x) for x in ("latexmk", "xelatex", "latexdiff")),
                         "TeX toolchain not installed")
    def test_real_chinese_nested_source_diff(self):
        import fitz
        result = build_diff(self.old, self.new)
        self.assertTrue(result["ok"], result)
        with fitz.open(self.new / "build/diff/thesis-diff.pdf") as doc:
            text = "".join(page.get_text() for page in doc)
        self.assertIn("old model", text)
        self.assertIn("new model", text)
        self.assertIn("新", text)
        self.assertIn("旧", text)


if __name__ == "__main__":
    unittest.main()
