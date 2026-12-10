"""Real CLI regression tests; all generated inputs stay in temporary fixtures."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import test_thesis_build_gate as build_tests

PROJECT = Path(__file__).resolve().parents[2]


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.fixture = tempfile.TemporaryDirectory()
        self.addCleanup(self.fixture.cleanup)
        self.root = Path(self.fixture.name)
        self.scripts = self.root / 'scripts'
        self.scripts.mkdir()
        for name in ('ssot_manager.py', 'verify_citations.py'):
            shutil.copyfile(PROJECT / 'scripts' / name, self.scripts / name)
        self.latex = self.root / 'latex'
        (self.latex / 'chapters').mkdir(parents=True)
        (self.latex / 'main.tex').write_text('test main', encoding='utf-8')
        (self.latex / 'references.bib').write_text('@article{known,title={Known}}', encoding='utf-8')
        (self.root / 'data' / 'ssot').mkdir(parents=True)
        (self.root / 'data' / 'ssot.yaml').write_text(
            'tree_root: ssot\nmodules:\n'
            '  - {domain: specs, section: machine, file: machine.yaml, status: active}\n',
            encoding='utf-8')
        self.parameters = self.root / 'data' / 'ssot' / 'machine.yaml'
        self.parameters.write_text(
            'machine:\n  power:\n    value: 2000\n    unit: W\n'
            '    description: Heater power\n    source: Test fixture\n', encoding='utf-8')
        self.macros = self.latex / 'ssot_defs.tex'

    def cli(self, script, *args):
        return subprocess.run([sys.executable, str(self.scripts / script), *map(str, args)],
                              cwd=self.root, capture_output=True, text=True, encoding='utf-8')

    def export(self):
        result = self.cli('ssot_manager.py', 'export-latex')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_directory_scan_finds_missing_citation_in_nested_chapter(self):
        chapter = self.latex / 'chapters' / 'chapter1.tex'
        chapter.write_text(r'\parencite{missing}', encoding='utf-8')
        result = self.cli('verify_citations.py', self.latex)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('chapter1.tex', result.stdout)

    def test_scan_excludes_build_and_allows_unused_bibliography_entries(self):
        (self.latex / 'chapters' / 'chapter1.tex').write_text(r'\cite{known}', encoding='utf-8')
        (self.latex / 'build').mkdir()
        (self.latex / 'build' / 'obsolete.tex').write_text(r'\cite{missing}', encoding='utf-8')
        with (self.latex / 'references.bib').open('a', encoding='utf-8') as stream:
            stream.write('\n@article{unused,title={Candidate}}')
        result = self.cli('verify_citations.py', self.latex)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('chapter1.tex', result.stdout)
        self.assertNotIn('obsolete.tex', result.stdout)

    def test_check_accepts_matching_macros_without_rewriting_timestamp(self):
        self.export()
        original = self.macros.read_text(encoding='utf-8')
        changed = '\n'.join('% 导出时间: 2000-01-01 00:00:00' if line.startswith('% 导出时间:')
                            else line for line in original.split('\n'))
        self.macros.write_text(changed, encoding='utf-8')
        before = self.macros.read_bytes()
        result = self.cli('ssot_manager.py', 'export-latex', '--check')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.macros.read_bytes(), before)

    def test_check_rejects_stale_macros_without_overwriting(self):
        self.export()
        before = self.macros.read_bytes()
        self.parameters.write_text(self.parameters.read_text(encoding='utf-8').replace('2000', '1600'),
                                   encoding='utf-8')
        result = self.cli('ssot_manager.py', 'export-latex', '--check')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(self.macros.read_bytes(), before)

    def test_check_rejects_missing_macros_without_creating_file(self):
        result = self.cli('ssot_manager.py', 'export-latex', '--check')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertFalse(self.macros.exists())

    def test_invalid_ssot_blocks_check(self):
        self.export()
        self.parameters.write_text(self.parameters.read_text(encoding='utf-8').replace('    source: Test fixture\n', ''),
                                   encoding='utf-8')
        result = self.cli('ssot_manager.py', 'export-latex', '--check')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)

    def test_gate_blocks_stale_ssot_before_latexmk(self):
        self.export()
        before = self.macros.read_bytes()
        self.parameters.write_text(self.parameters.read_text(encoding='utf-8').replace('2000', '1600'),
                                   encoding='utf-8')
        real_run = subprocess.run
        latex_calls = []

        def run(command, **kwargs):
            if command[0] != 'latexmk':
                return real_run(command, **kwargs)
            latex_calls.append(command)
            (self.latex / 'build' / 'main.log').write_text('test build', encoding='utf-8')
            (self.latex / 'build' / 'main.pdf').write_bytes(b'test PDF')
            return subprocess.CompletedProcess(command, 0)

        with patch.object(build_tests.gate.subprocess, 'run', side_effect=run):
            result = build_tests.gate.verify(self.root)
        self.assertFalse(result['ok'], result)
        self.assertEqual(latex_calls, [])
        self.assertEqual(self.macros.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
