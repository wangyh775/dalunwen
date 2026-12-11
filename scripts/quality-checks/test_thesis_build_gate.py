"""Focused regression checks for cached and failing thesis delivery checks."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("gate", Path(__file__).with_name("thesis_build_gate.py"))
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class BuildGateTests(unittest.TestCase):
    def setUp(self):
        self.fixture = tempfile.TemporaryDirectory()
        self.addCleanup(self.fixture.cleanup)
        self.root = Path(self.fixture.name)
        (self.root / "latex").mkdir()
        (self.root / "latex" / "main.tex").write_text("test source", encoding="utf-8")

    def successful_command(self, *args, **kwargs):
        build = self.root / "latex" / "build"
        (build / "main.log").write_text("Output written on build/main.xdv", encoding="utf-8")
        (build / "main.pdf").write_bytes(b"test PDF fixture")
        return type("Result", (), {"returncode": 0})()

    def test_cache_matches_sources_and_generated_outputs(self):
        with patch.object(gate.subprocess, "run", side_effect=self.successful_command) as run:
            self.assertTrue(gate.verify(self.root)["ok"])
            self.assertTrue(gate.verify(self.root)["cached"])
            self.assertEqual(run.call_count, 3)
            (self.root / "latex" / "main.tex").write_text("changed source", encoding="utf-8")
            self.assertFalse(gate.verify(self.root)["cached"])
            (self.root / "latex" / "build" / "main.pdf").write_bytes(b"changed output")
            self.assertFalse(gate.verify(self.root)["cached"])
            self.assertEqual(run.call_count, 9)

    def test_nonzero_command_cannot_be_cached_as_success(self):
        with patch.object(gate.subprocess, "run", return_value=type("Result", (), {"returncode": 1})()):
            result = gate.verify(self.root)
            self.assertFalse(result["ok"])
            self.assertIn("Command failed", result["errors"][0])
        self.assertEqual(gate.hook_response(result, {})["decision"], "block")
        self.assertNotIn("decision", gate.hook_response(result, {"stop_hook_active": True}))

    def test_zero_exit_with_unresolved_citation_still_fails(self):
        def command_with_warning(*args, **kwargs):
            result = self.successful_command()
            (self.root / "latex" / "build" / "main.log").write_text(
                "LaTeX Warning: Citation 'missing' on page 1 undefined", encoding="utf-8")
            return result
        with patch.object(gate.subprocess, "run", side_effect=command_with_warning):
            self.assertFalse(gate.verify(self.root)["ok"])

    def test_sources_changing_during_build_fail_freshness_check(self):
        def command_with_change(*args, **kwargs):
            result = self.successful_command()
            (self.root / "latex" / "main.tex").write_text("edited during build", encoding="utf-8")
            return result
        with patch.object(gate.subprocess, "run", side_effect=command_with_change):
            result = gate.verify(self.root)
            self.assertFalse(result["ok"])
            self.assertTrue(any("Sources changed" in error for error in result["errors"]))

    def test_ssot_generator_changes_invalidate_fingerprint(self):
        scripts = self.root / "scripts"
        scripts.mkdir()
        generator = scripts / "ssot_manager.py"
        generator.write_text("original", encoding="utf-8")
        before = gate.fingerprint(self.root)
        generator.write_text("changed", encoding="utf-8")
        self.assertNotEqual(before, gate.fingerprint(self.root))

    def test_pollution_cannot_bypass_checks_via_cache(self):
        with patch.object(gate.subprocess, "run", side_effect=self.successful_command):
            self.assertTrue(gate.verify(self.root)["ok"])
            (self.root / "latex" / "main.aux").write_text("stray output", encoding="utf-8")
            result = gate.verify(self.root)
            self.assertFalse(result["ok"])
            self.assertTrue(any("Unexpected source-root outputs" in error for error in result["errors"]))

    def test_style_changes_invalidate_fingerprint(self):
        path = self.root / "style/latex/thesis-layout.tex"
        path.parent.mkdir(parents=True)
        path.write_text("original", encoding="utf-8")
        before = gate.fingerprint(self.root)
        path.write_text("changed", encoding="utf-8")
        self.assertNotEqual(before, gate.fingerprint(self.root))

    def test_font_mode_changes_force_rebuild_and_never_reuse_other_mode(self):
        with patch.object(gate.subprocess, "run", side_effect=self.successful_command) as run:
            self.assertTrue(gate.verify(self.root, mode="preview")["ok"])
            self.assertTrue(gate.verify(self.root, mode="preview")["cached"])
            result = gate.verify(self.root, mode="release")
            self.assertFalse(result["cached"])
            self.assertEqual(result["font_mode"], "release")
            self.assertEqual(run.call_count, 6)
            self.assertIn("-g", result["commands"][-1])
            self.assertIn(r"\def\ThesisFontMode{release}",
                          (self.root / "latex/build/font-mode.tex").read_text())
            self.assertTrue(gate.verify(self.root, mode="release")["cached"])

    def test_font_mode_must_be_confirmed_in_log(self):
        path = self.root / "style/latex/thesis-fonts.tex"
        path.parent.mkdir(parents=True)
        path.write_text("font declaration", encoding="utf-8")
        with patch.object(gate.subprocess, "run", side_effect=self.successful_command):
            result = gate.verify(self.root)
        self.assertFalse(result["ok"])
        self.assertIn("Requested font mode not confirmed by LaTeX log", result["errors"])


if __name__ == "__main__":
    unittest.main()
