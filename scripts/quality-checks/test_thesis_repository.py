"""Repository policy tests use isolated Git fixtures; no changes to the real index."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import tempfile
import unittest

from check_repository import inspect

ROOT = Path(__file__).resolve().parents[2]


@unittest.skipUnless(shutil.which("git"), "Git is required")
class RepositoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git("init", "-q")
        self.write(".gitignore", (ROOT / ".gitignore").read_text(encoding="utf-8"))
        self.write("style/fonts/manifest.json", '{"vendored":[]}')
        self.write("latex/main.tex", r"\includegraphics{fig/ch1/test}")
        self.write("latex/fig/ch1/test.pdf", b"%PDF-test")
        self.git("add", ".gitignore", "style/fonts/manifest.json", "latex")

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), *args],
                              check=True, capture_output=True, text=True).stdout

    def write(self, relative, data):
        p = self.root / relative
        p.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(data, bytes):
            p.write_bytes(data)
        else:
            p.write_text(data, encoding="utf-8")
        return p

    def test_formal_pdf_and_raw_data_allowed(self):
        self.write("data/raw.csv", "x,y\n1,2")
        self.write("Figure/generated/original.png", b"image")
        self.git("add", "data/raw.csv", "Figure/generated/original.png")
        self.assertTrue(inspect(self.root, True)["ok"])

    def test_forced_add_of_generated_and_openspec_files_is_rejected(self):
        for path in ("openspec/config.yaml", "Figure/diagram/bak/copy.svg",
                     "Figure/foo.aux", "latex/build/main.pdf", "temp/work.py"):
            self.write(path, "temporary")
            self.git("add", "-f", path)
        result = inspect(self.root, True)
        self.assertFalse(result["ok"])
        self.assertEqual(sum("Tracked ignored file" in e for e in result["errors"]), 5)

    def test_ignored_untracked_outputs_are_harmless(self):
        self.write("latex/build/main.pdf", b"local")
        self.write("Figure/bak/copy.svg", "backup")
        self.assertTrue(inspect(self.root, True)["ok"])

    def test_untracked_figure_warns_locally_and_blocks_strict_mode(self):
        self.write("latex/main.tex", r"\includegraphics{fig/ch1/new.png}")
        self.write("latex/fig/ch1/new.png", b"image")
        local = inspect(self.root)
        self.assertTrue(local["ok"])
        self.assertTrue(any("Untracked figure" in w for w in local["warnings"]))
        self.assertFalse(inspect(self.root, True)["ok"])
        self.git("add", "latex/fig/ch1/new.png")
        self.assertTrue(inspect(self.root, True)["ok"])

    def test_missing_figure_and_absolute_path_fail(self):
        self.write("latex/main.tex", r"\includegraphics{fig/missing.png}" + "\n" +
                   r"\includegraphics{C:/machine/plot.png}")
        result = inspect(self.root, True)
        self.assertFalse(result["ok"])
        self.assertTrue(any("Missing figure" in e for e in result["errors"]))
        self.assertTrue(any("Nonportable graphic path" in e for e in result["errors"]))

    def test_comments_are_not_dependencies(self):
        self.write("latex/main.tex", r"%\includegraphics{not-present.png}" + "\n" +
                   r"\includegraphics{fig/ch1/test}")
        self.assertTrue(inspect(self.root, True)["ok"])

    def test_unregistered_font_fails_and_registered_font_checksum_checked(self):
        path = "style/fonts/open/example.otf"
        license_path = "style/fonts/licenses/example.txt"
        self.write(path, b"dummy font")
        self.write(license_path, "fixture license")
        self.git("add", path, license_path)
        self.assertFalse(inspect(self.root, True)["ok"])
        entry = {"path": path, "license": license_path, "source": "https://example.invalid/font",
                 "sha256": hashlib.sha256(b"dummy font").hexdigest()}
        self.write("style/fonts/manifest.json", json.dumps({"vendored": [entry]}))
        self.assertTrue(inspect(self.root, True)["ok"])
        self.write(path, b"tampered")
        self.assertFalse(inspect(self.root, True)["ok"])

    def test_missing_font_manifest_blocks_strict_mode(self):
        self.git("rm", "-f", "style/fonts/manifest.json")
        self.assertFalse(inspect(self.root, True)["ok"])


if __name__ == "__main__":
    unittest.main()
