# Midnight Glass for Kitty

Two switchable appearances: **Kitty defaults** and **Midnight Glass**, with soft
colors, navy glass, and magenta tab labels. Works on **macOS and Linux**.

Press **Ctrl+Shift+F8** to switch instantly and save your choice for future
sessions. Fresh installs start with Kitty defaults. Both appearances use the
default font, 11-point size, padding, and tab margins; the tab bar appears with
two or more tabs. Midnight Glass uses **0.75 opacity on macOS** and **0.25 on
Linux**, with blur at 30 where supported. The default theme stays opaque.

## Install

You need **Git** installed. On macOS, you also need [Homebrew](https://brew.sh).
Copy this entire block into your terminal—you can run it from any folder:

```sh
(
  set -eu
  kitty_setup_dir="$(mktemp -d)"
  trap 'rm -rf "$kitty_setup_dir"' EXIT
  git clone --depth 1 https://github.com/vinceruizz/kitty-config-v2.git "$kitty_setup_dir/config"
  sh "$kitty_setup_dir/config/install.sh" --install-deps --font
)
```

This installs Kitty, an optional Nerd Font, and the config. The default font remains in use. **Your existing Kitty config is
backed up automatically.** The installer prints the backup's location. It uses
your Linux package manager or Homebrew and asks for administrator access only
when needed. **Do not put sudo in front of the whole block.**

Already have Kitty and the font? This block installs only the config:

```sh
(
  set -eu
  kitty_setup_dir="$(mktemp -d)"
  trap 'rm -rf "$kitty_setup_dir"' EXIT
  git clone --depth 1 https://github.com/vinceruizz/kitty-config-v2.git "$kitty_setup_dir/config"
  sh "$kitty_setup_dir/config/install.sh"
)
```

Config files go to `~/.config/kitty`, or your XDG config location. Restart Kitty once to enable live opacity changes. You can also press **Ctrl+Shift+F5** to reload colors
and settings in an existing window.

## Optional: matching zsh prompt

If you use zsh, paste this after installing to add the matching prompt colors:

```sh
sh "${XDG_CONFIG_HOME:-$HOME/.config}/kitty/install.sh" --shell-integration
```

It backs up your `.zshrc`, adds the prompt setup once, and leaves your login shell
unchanged. Open a new terminal to see it. Bash and fish users can skip this step.

## Shortcuts

| Shortcut | Action |
| --- | --- |
| Ctrl+Shift+F8 | Toggle default / Midnight Glass and save the choice |
| Ctrl+Shift+F5 | Reload settings |

Other shortcuts follow Kitty's defaults. The legacy fixed-title startup files
remain in the repository for reference but are not loaded or installed.

## Install from a checkout inside the Kitty folder

```sh
sh ~/.config/kitty/kitty-config-v2/install.sh --config-only
```

The installer copies the configuration into the parent Kitty folder without
moving the checkout. Existing deployed files are backed up, and the saved theme
selection is preserved. The installed config is self-contained: it does not
include files from the checkout. To update it after editing the repository,
rerun the installer and press Ctrl+Shift+F5.

## Matching KDE title bars (optional)

On KDE Plasma 6, install the Kitty-only window rule and palettes:

```sh
sh ~/.config/kitty/scripts/setup-kde-titlebars.sh
```

Alternatively add `--kde-titlebars` to the installer. This requires
`kwriteconfig6`, `kreadconfig6`, and `qdbus6`. Existing rules and palettes are
backed up before setup. The shortcut then switches title bars between opaque
black and navy at approximately 25% opacity. Darkly supports the palette's alpha;
other decorations may render it differently. Title bar changes affect all Kitty
windows; terminal appearance reloads in the invoking Kitty instance.

The setup reuses the `KittyBlackTitlebar` rule. Other applications retain their
existing settings. On other desktops, Kitty uses a background-matching title
bar where the desktop supports client-side title bar colors. On macOS, the
native title bar uses the terminal background color; its transparency is
controlled by macOS.

## Make it yours

| File | What to change |
| --- | --- |
| `current-theme.conf` | Midnight Glass palette |
| `themes/midnight-glass.conf` | Glass appearance and tab styling |
| `themes/midnight-opacity.py` | Platform-specific opacity |
| `themes/*.colors` | KDE title bar palettes; rerun KDE setup after editing |
| `kitty.conf` | Shared settings and shortcuts |
| `active-theme.conf` | Saved selection, maintained by the shortcut |
| `midnight-glass.zsh` | Optional zsh prompt colors |

Transparency and blur on Linux depend on your compositor. Neovim has its own
theme, so Kitty color changes do not replace Neovim's colors.

## Preview or restore

To check configuration parsing, both switch directions, platform opacity, and
fresh/nested installation without changing your live settings, run from the
repository directory:

```sh
kitty +runpy 'import runpy; runpy.run_path("scripts/check-config.py", run_name="__main__")'
```

To preview the installer's actions without changing anything:

```sh
sh "${XDG_CONFIG_HOME:-$HOME/.config}/kitty/install.sh" --dry-run
```

For all options, replace `--dry-run` with `--help`.

To restore a backup, close Kitty, move the new config aside, and put the reported
backup back at its original location. Unpack `.tar.gz` backups into a separate
folder before restoring. Shell prompt backups are saved beside your `.zshrc`.

<details>
<summary>Linux compatibility and advanced options</summary>

- Config deployment works across Linux distributions without root or a package
  manager. Use the config-only block if Kitty is already installed another way.
- Optional dependency installation supports apt, dnf, yum, pacman, zypper, apk,
  xbps, emerge, eopkg and Nix profiles. Repositories must provide Kitty. Nix needs
  flakes/nix-command enabled.
- On immutable systems, install Kitty through the host's supported method, then
  use the config-only block. For other installation methods, see
  [Kitty's installation guide](https://sw.kovidgoyal.net/kitty/binary/).
- `--target` chooses another config directory. Use `kitty --config` to launch
  with a config outside Kitty's usual location.
- macOS-only Kitty options are ignored on Linux. Blur support varies; see
  [Kitty's blur settings](https://sw.kovidgoyal.net/kitty/conf/#opt-kitty.background_blur).
- A symlinked `.zshrc` needs manual prompt setup. The installer respects ZDOTDIR
  and preserves an existing Midnight Glass prompt setup.
- Rerunning in place creates a `.tar.gz` backup without replacing the config
  directory. Backups are never automatically deleted.

</details>
