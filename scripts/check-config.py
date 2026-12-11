"""Run with: kitty +runpy 'import runpy; runpy.run_path("scripts/check-config.py", run_name="__main__")'"""
import os
import configparser
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from kittens.runner import import_kitten_main_module
from kitty.config import load_config
from kitty.options.types import defaults
from kitty.session import parse_session

SOURCE = Path(__file__).resolve().parents[1]

class ConfigurationTests(unittest.TestCase):
    def test_native_title_and_shared_settings(self):
        errors = []
        opts = load_config(str(SOURCE / "kitty.conf"), accumulate_bad_lines=errors)
        self.assertEqual(errors, [])
        self.assertEqual(opts.shell, "bash")
        self.assertIn("no-title", opts.shell_integration)
        self.assertTrue(opts.dynamic_background_opacity)
        sessions = list(parse_session((SOURCE / "startup.session").read_text(), opts))
        self.assertEqual(sessions[0].os_window_title, "Kitty Terminal")

    def test_kde_titlebar_opacity_matches_terminal(self):
        opts = load_config(str(SOURCE / "themes/midnight-glass.conf"))
        palette = configparser.ConfigParser()
        palette.read(SOURCE / "themes/KittyMidnightGlass.colors")
        for key in ("activeBackground", "inactiveBackground"):
            self.assertAlmostEqual(int(palette["WM"][key].split(",")[-1]) / 255, opts.background_opacity, places=2)

    def test_opacity_and_default_sizing(self):
        for platform, opacity in (("linux", 0.75), ("darwin", 0.75)):
            with patch("sys.platform", platform):
                errors = []
                opts = load_config(str(SOURCE / "themes/midnight-glass.conf"), accumulate_bad_lines=errors)
            self.assertEqual(errors, [])
            self.assertEqual(opts.background_opacity, opacity)
            for key in ("font_family", "font_size", "window_padding_width", "tab_bar_margin_width", "tab_bar_margin_height", "tab_bar_min_tabs"):
                self.assertEqual(getattr(opts, key), getattr(defaults, key), key)

    def test_install_and_switch_with_real_kitty_loader(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "kitty"
            self.install(SOURCE, target)
            self.check_switch(target)

    def test_nested_checkout_is_preserved(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "kitty"
            source = target / "kitty-config-v2"
            shutil.copytree(SOURCE, source, ignore=shutil.ignore_patterns(".git", ".backups", ".aws", ".codex", ".agents", "__pycache__"))
            (source / "checkout-marker").write_text("keep")
            (target / "active-theme.conf").write_text("include themes/midnight-glass.conf\n")
            (target / "unrelated.conf").write_text("keep")
            self.install(source, target)
            self.assertEqual((source / "checkout-marker").read_text(), "keep")
            self.assertEqual((target / "unrelated.conf").read_text(), "keep")
            self.assertIn("midnight-glass", (target / "active-theme.conf").read_text())
            self.assertTrue(list(Path(temporary).glob("kitty.backup-*")))
            self.check_switch(target)

    def install(self, source, target):
        result = subprocess.run(["sh", str(source / "install.sh"), "--target", str(target)], text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def check_switch(self, target):
        handler = import_kitten_main_module(str(target), "toggle_theme.py")["end"]
        self.assertTrue(handler.no_ui)
        handler.impl.__globals__["kitty_config_dir"] = str(target)
        test = self
        class Boss:
            def load_config_file(self, path):
                errors = []
                self.options = load_config(path, accumulate_bad_lines=errors)
                test.assertEqual(errors, [])
            def show_error(self, *args):
                test.fail(str(args))
        boss = Boss()
        (target / "active-theme.conf").write_text("include themes/default.conf\n")
        with patch.dict(os.environ, {"XDG_CURRENT_DESKTOP": ""}):
            handler([], None, 0, boss)
            self.assertIn("midnight-glass", (target / "active-theme.conf").read_text())
            self.assertEqual(boss.options.background_opacity, 0.75)
            handler([], None, 0, boss)
            self.assertIn("themes/default.conf", (target / "active-theme.conf").read_text())
            self.assertEqual(boss.options.background_opacity, 1.0)

if __name__ == "__main__":
    unittest.main(argv=[__file__])
