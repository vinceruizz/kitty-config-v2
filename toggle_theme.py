"""Persist the other appearance and reload it in the invoking Kitty instance."""

import os
import configparser
import shutil
import subprocess
import tempfile
from pathlib import Path

from kittens.tui.handler import result_handler
from kitty.constants import config_dir as kitty_config_dir


def main(args):
    pass


@result_handler(no_ui=True)
def handle_result(args, answer, target_window_id, boss):
    # Kitty's custom-kitten loader does not define __file__.
    config_dir = Path(kitty_config_dir)
    selection = config_dir / "active-theme.conf"
    current = selection.read_text() if selection.exists() else ""
    theme = "default" if "include themes/midnight-glass.conf" in current else "midnight-glass"
    # Atomic replacement prevents another Kitty launch reading a partial file.
    fd, temporary = tempfile.mkstemp(prefix=".active-theme-", dir=config_dir)
    try:
        with os.fdopen(fd, "w") as stream:
            stream.write(f"# Saved theme: {theme}\ninclude themes/{theme}.conf\n")
        os.replace(temporary, selection)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    boss.load_config_file(str(config_dir / "kitty.conf"))
    try:
        sync_titlebar(theme)
    except (OSError, subprocess.SubprocessError) as error:
        boss.show_error("Title bar update failed", f"The terminal theme was saved, but KDE could not update its title bar:\n{error}")


def sync_titlebar(theme):
    """Update the existing Kitty-only KDE decoration rule."""
    if "KDE" not in os.environ.get("XDG_CURRENT_DESKTOP", ""):
        return
    if not all(shutil.which(command) for command in ("kwriteconfig6", "qdbus6")):
        return
    # KDE integration is optional and installed explicitly by the setup script.
    config_home = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config")))
    data_home = Path(os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local/share")))
    rules = configparser.ConfigParser(interpolation=None, strict=False)
    rules.read(config_home / "kwinrulesrc")
    if rules.get("KittyBlackTitlebar", "wmclass", fallback="") != "kitty":
        return
    scheme = "KittyMidnightGlass" if theme == "midnight-glass" else "KittyBlackTitlebar"
    if not (data_home / "color-schemes" / f"{scheme}.colors").is_file():
        return
    subprocess.run([
        "kwriteconfig6", "--file", "kwinrulesrc", "--group", "KittyBlackTitlebar",
        "--key", "decocolor", scheme,
    ], check=True, timeout=5)
    subprocess.run([
        "qdbus6", "org.kde.KWin", "/KWin", "org.kde.KWin.reconfigure",
    ], check=True, timeout=5)
