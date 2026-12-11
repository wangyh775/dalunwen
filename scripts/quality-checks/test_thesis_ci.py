"""Regression checks for the public/private CI and a real Chinese diff build."""
from pathlib import Path
import os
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
        self.assertRegex(shell, r"check_current\n\s+if git push origin HEAD:refs/heads/preview")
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
        # Shared words may occur only once in a genuine diff.
        self.assertIn("old", text)
        self.assertIn("new", text)
        self.assertIn("model", text)
        status_dir = self.new / "build/diff" / result["style"].lower()
        body = (status_dir / "thesis-diff.tex").read_text(encoding="utf-8").split(r"\begin{document}", 1)[-1]
        self.assertIn(r"\DIFdel", body)
        self.assertIn(r"\DIFadd", body)
        self.assertIn("新", text)
        self.assertIn("旧", text)


@unittest.skipUnless(os.name != "nt" and shutil.which("git") and shutil.which("bash"),
                     "requires POSIX git and bash")
class PublisherIntegrationTests(unittest.TestCase):
    """Run the actual publisher against a temporary bare remote, never GitHub."""
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.remote = self.root / "remote.git"
        self.source = self.root / "source"
        self.source.mkdir()
        self.git("init", "--bare", str(self.remote))
        self.git("init", "-b", "main", cwd=self.source)
        self.git("config", "user.name", "test", cwd=self.source)
        self.git("config", "user.email", "test@example.invalid", cwd=self.source)
        self.git("commit", "--allow-empty", "-m", "first", cwd=self.source)
        self.sha = self.git("rev-parse", "HEAD", cwd=self.source).strip()
        self.git("push", str(self.remote), "main", cwd=self.source)
        self.git("tag", "-a", "v1.0.0", "-m", "milestone", cwd=self.source)
        self.git("push", str(self.remote), "refs/tags/v1.0.0", cwd=self.source)
        stub = self.root / "bin"
        stub.mkdir()
        gh = stub / "gh"
        gh.write_text(
            "#!/bin/bash\n"
            "set -eu\n"
            "if [ \"$1\" = auth ]; then exit 0; fi\n"
            "if [ \"$1\" = api ]; then\n"
            "  case \"$2\" in\n"
            "    repos/test/repo) printf '%s\\n' \"$TEST_PRIVATE\" ;;\n"
            "    repos/test/repo/pulls/7) printf '%s\\n' \"$TEST_PR\" ;;\n"
            "    *) exit 2 ;;\n"
            "  esac\n"
            "else exit 2; fi\n",
            encoding="utf-8",
        )
        gh.chmod(0o755)
        self.env = {
            **os.environ,
            "PATH": str(stub) + os.pathsep + os.environ["PATH"],
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "url." + self.remote.as_uri() + ".insteadOf",
            "GIT_CONFIG_VALUE_0": "https://github.com/test/repo.git",
            "GIT_ALLOW_PROTOCOL": "file",
            "GH_TOKEN": "test-only",
            "REPO": "test/repo",
            "PR_NUMBER": "7",
            "HEAD_SHA": self.sha,
            "BASE_SHA": self.sha,
            "SOURCE_SHA": self.sha,
            "GITHUB_SHA": self.sha,
            "GITHUB_REF_TYPE": "branch",
            "GITHUB_REF_NAME": "7/merge",
            "GITHUB_REF": "refs/pull/7/merge",
            "EXPECTED_PRIVATE": "false",
            "TEST_PRIVATE": "false",
            "TEST_PR": "open " + self.sha + " " + self.sha,
        }
        workflow = yaml.load((ROOT / ".github/workflows/thesis-ci.yml").read_text(encoding="utf-8"),
                             Loader=yaml.BaseLoader)
        self.shell = next(s["run"] for s in workflow["jobs"]["publish"]["steps"] if s.get("id") == "publish")
        self.count = 0

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd, text=True, capture_output=True,
                              check=True).stdout

    def publish(self, pdf=b"%PDF-1.5\noriginal", with_diff=True, with_previous=False, **overrides):
        self.count += 1
        work = self.root / ("run-" + str(self.count))
        work.mkdir()
        art = work / "artifacts"
        art.mkdir()
        (art / "thesis.pdf").write_bytes(pdf)
        (art / "build-report.md").write_text("test report", encoding="utf-8")
        if with_diff:
            (art / "thesis-diff.pdf").write_bytes(b"%PDF-1.5\ndiff")
        if with_previous:
            (art / "previous.pdf").write_bytes(b"%PDF-1.5\nprevious")
            (art / "previous-source.txt").write_text("c"*40, encoding="utf-8")
            (art / "incremental.pdf").write_bytes(b"%PDF-1.5\nincremental")
        out = work / "output"
        out.touch()
        env = {**self.env, **overrides, "GITHUB_OUTPUT": str(out),
               "GITHUB_STEP_SUMMARY": str(work / "summary")}
        result = subprocess.run(["bash", "-c", self.shell], cwd=work, env=env,
                                text=True, capture_output=True, timeout=30)
        return result, out.read_text(encoding="utf-8")

    def preview_head(self):
        return self.git("--git-dir", str(self.remote), "rev-parse", "refs/heads/preview").strip()

    def file(self, path):
        return self.git("--git-dir", str(self.remote), "show", "preview:" + path)

    def test_public_and_private_pr_stale_and_diff_cleanup(self):
        result, links = self.publish()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("/pr/7/thesis.pdf", links)
        self.assertIn("/pr/7/thesis-diff.pdf", links)
        self.assertEqual(self.file("pr/7/source-commit.txt").strip(), self.sha)
        before = self.preview_head()
        result, links = self.publish(TEST_PR="open " + "a"*40 + " " + self.sha)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(links, "")
        self.assertEqual(self.preview_head(), before)
        result, links = self.publish(EXPECTED_PRIVATE="true", TEST_PRIVATE="true", with_diff=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("diff_url=", links)
        tree = self.git("--git-dir", str(self.remote), "ls-tree", "-r", "--name-only", "preview")
        self.assertNotIn("pr/7/thesis-diff.pdf", tree)

    def test_same_source_rerun_keeps_distinct_previous_comparison(self):
        result, _ = self.publish(with_previous=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.file("pr/7/previous-source.txt").strip(), "c"*40)
        result, _ = self.publish()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("previous", self.file("pr/7/previous.pdf"))
        self.assertIn("incremental", self.file("pr/7/incremental.pdf"))

    def test_main_and_annotated_tag_archive_are_independent(self):
        result, links = self.publish(PR_NUMBER="", GITHUB_REF_TYPE="branch",
                                     GITHUB_REF_NAME="main", GITHUB_REF="refs/heads/main",
                                     with_diff=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("/main/thesis.pdf", links)
        tags = dict(PR_NUMBER="", GITHUB_REF_TYPE="tag", GITHUB_REF_NAME="v1.0.0",
                    GITHUB_REF="refs/tags/v1.0.0")
        result, links = self.publish(with_diff=False, **tags)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("/tags/v1.0.0/thesis.pdf", links)
        before = self.preview_head()
        result, links = self.publish(pdf=b"%PDF-1.5\nrecompiled", with_diff=False, **tags)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.preview_head(), before)
        self.assertIn("original", self.file("tags/v1.0.0/thesis.pdf"))
        self.git("commit", "--allow-empty", "-m", "second", cwd=self.source)
        new = self.git("rev-parse", "HEAD", cwd=self.source).strip()
        self.git("tag", "-f", "v1.0.0", cwd=self.source)
        self.git("push", "--force", str(self.remote), "refs/tags/v1.0.0", cwd=self.source)
        result, _ = self.publish(with_diff=False, SOURCE_SHA=new, GITHUB_SHA=new, **tags)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.preview_head(), before)


if __name__ == "__main__":
    unittest.main()
