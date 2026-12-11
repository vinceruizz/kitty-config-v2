# Kitty configuration

This folder is both the live Kitty configuration and the Git repository.
Edit files here; there is no separate `kitty-config-v2` copy to synchronize.

## Everyday settings

- **Ctrl+Shift+F8** switches between Kitty defaults and Midnight Glass, saving
  the choice in `active-theme.conf` for future sessions.
- **Ctrl+Shift+F5** reloads settings.
- Bash opens in new tabs and windows. Both themes use Kitty's default font,
  font size, padding, and tab margins.
- Midnight Glass uses **75% opacity** and blur at 30. The default theme is
  opaque. The tab bar appears when there are at least two tabs.
- New windows start at **1600 × 900** pixels.
- The native title bar stays at **Kitty Terminal**, using Kitty's startup
  session setting. Restart Kitty after editing the title.

| File | Purpose |
| --- | --- |
| `kitty.conf` | Shared settings, Bash, window size, and shortcuts |
| `startup.session` | Fixed title; edit `os_window_title` |
| `current-theme.conf` | Midnight Glass colors |
| `themes/midnight-glass.conf` | Opacity, blur, and tab styling |
| `themes/default.conf` | Empty theme that restores Kitty defaults |
| `active-theme.conf` | Saved selection, maintained by the shortcut |
| `themes/*.colors` | KDE title bar palettes |

`shell_integration no-title` disables Kitty's shell-driven title updates.
`os_window_title` in `startup.session` also prevents programs from replacing
the native title. Launches with an explicit command bypass the startup session;
use `kitty --title "Kitty Terminal" your-command` for those launches.

## Why the remaining scripts exist

Ordinary appearance settings use native Kitty configuration. The old title
watcher and opacity generator have been removed.

| Script | Reason it remains |
| --- | --- |
| `toggle_theme.py` | Saves the one-key theme selection, reloads the full appearance, and switches KDE's separate title bar palette. Native color-theme selection does not provide this combined behavior. |
| `install.sh`, `scripts/install-common.sh` | Optional installation, backups, and dependency/font setup; never run by Kitty at startup. |
| `scripts/setup-kde-titlebars.sh` | Optional installation of KDE-specific palettes and the Kitty-only window rule. |
| `scripts/check-config.py` | Checks configuration and installation without changing your live settings. |
| `midnight-glass.zsh` | Optional legacy zsh prompt styling; not used by Bash or loaded by Kitty. |

## Installation

Already using this directory as `~/.config/kitty`? No install step is needed.
Edits take effect when Kitty reloads or restarts.

To install a checkout elsewhere into the normal Kitty configuration directory:

```sh
sh install.sh --config-only
```

Existing configuration is backed up, and an existing saved theme selection is
preserved. The installer also supports a checkout nested inside its destination
without moving the checkout. Use `--target /absolute/path` for another location.

Optional installer flags:

- `--install-deps`: install Kitty using Homebrew or a supported Linux package manager.
- `--font`: install JetBrainsMono Nerd Font; the configured font remains unchanged.
- `--kde-titlebars`: install the matching KDE title bar palettes and rule.
- `--shell-integration`: add the optional zsh prompt to `.zshrc`, with a backup.
- `--dry-run`: display the plan without changes.

## KDE title bars

The existing `KittyBlackTitlebar` rule affects Kitty windows only. The theme
shortcut selects opaque black or navy at approximately 75% opacity. Title bar
changes affect all Kitty windows; the terminal appearance reloads in the
invoking Kitty instance.

After editing either KDE palette, install it with:

```sh
sh scripts/setup-kde-titlebars.sh
```

This uses `kwriteconfig6`, `kreadconfig6`, and `qdbus6`, and backs up the previous
rules and palettes. Darkly supports the palette alpha; transparency and blur
depend on the desktop decoration and compositor. macOS uses its native title
bar behavior.

## Checks and backup

Run from this directory:

```sh
kitty +runpy 'import runpy; runpy.run_path("scripts/check-config.py", run_name="__main__")'
```

The pre-consolidation configuration, nested repository (including Git history),
and legacy files are preserved in `.backups/before-consolidation-*.tar.gz`.
The archive is ignored by Git. Extract it into a separate directory if needed.
