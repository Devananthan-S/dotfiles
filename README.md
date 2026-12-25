# dotfiles

Personal Arch Linux + Hyprland dotfiles (managed with a zero-dependency symlink script).

## Structure

- **Shell & Prompt:** `.bashrc`, `.bash_profile`, `.bash_logout`, `.config/fish/`, `.config/starship.toml`
- **Terminal & Multiplexer:** `.config/kitty/`, `.tmux.conf`
- **Editor & Git:** `.config/nvim/`, `.gitconfig`
- **Window Manager & Desktop:** `.config/hypr/` (Lua config), `.config/rust-island/`, `.config/caelestia/`, `.config/fuzzel/`, `.config/wofi/`, `.config/archpaper/`, `.config/waybar/` *(legacy/optional)*
- **Dynamic Theming:** `.config/wallust/` (templates + config), `.gtkrc-2.0`, `.config/gtk-3.0/`, `.config/gtk-4.0/`, `.config/qtengine/`, `.config/zed/themes/`, `.config/spicetify/`
- **System & Media:** `.config/fastfetch/`, `.config/btop/`, `.config/cava/`, `.config/htop/`, `.config/nvtop/`, `.config/mpd/`, `.config/rmpc/`, `.config/music-tui/`, `.config/yt-x/`
- **Utilities & Desktop Integration:** `.local/bin/battery-toggle`, `.taskrc`, `.config/chromium-flags.conf`, `.config/mimeapps.list`, `.config/user-dirs.dirs`

> **Note:** `~/.config/quickshell/hyprquickpaper` is an independent Git repository and is intentionally excluded here.
> Generated Wallust targets (`kitty/colors/colors.conf`, `yt-x/wallust-theme.conf`, `cava/config`, `hypr/Modules/decor.lua`) are tracked with current defaults and updated automatically when changing wallpapers.

## Installation

Preview changes first:

```bash
git clone https://github.com/Devananthan-S/dotfiles.git ~/dotfiles
cd ~/dotfiles
./install.sh --dry-run
```

Apply symlinks (any existing files are backed up to `~/.dotfiles-backup/<timestamp>/`):

```bash
./install.sh
```

## Key Improvements Made

- **Hyprland (`hypr/`):** Fixed `"preffered"` → `"preferred"` typo and `"G3"` → `"eDP-1"` monitor name in `monitors.lua`; removed duplicate brightness binds, unused variables, and extra whitespace in `binds.lua`; deduplicated `QT_QPA_PLATFORM` in `env.lua`; fixed indentation and duplicate `layout` in `decor.lua` (and matching `wallust/templates/decor.lua`); fixed missing leading slash in `.vscode/settings.json`.
- **Shell (`bash` & `fish`):** Removed duplicate `PATH` exports in `.bash_profile`; added idempotent `PATH` helpers, history defaults, and `EDITOR`/`VISUAL` settings; cleaned `fish/config.fish` with `fish_add_path`, `command -q` guards, proper quoting in `d`/`resolve-convert`/`yta`/`ytv`, and portable `$HOME` paths.
- **Kitty:** Replaced the 140 KB default comment dump with a clean config; fixed invisible cursor text (`cursor_text_color #ffffff` → `#000000`); commented out the missing `kittybg.jpg` image path.
- **Fuzzel:** Removed duplicate dead `[colors]` section and changed `terminal` from `foot -e` to `kitty -e`.
- **Neovim:** Added clean core options (leader, relative numbers, clipboard, indentation, search, undofile) and auto-bootstrapping for `lazy.nvim` while preserving `obsidian.nvim`.
- **Tmux:** Added truecolor support, 1-based indexing, `escape-time 10`, `focus-events on`, `history-limit 10000`, current-path splits (`|`/`-`), vi pane navigation, and reload binding (`r`).
- **Git:** Added `pull.ff = only`, `push.autoSetupRemote = true`, `fetch.prune = true`, `diff.colorMoved = default`, `rerere.enabled = true`, and `core.autocrlf = input`.
- **Misc:** Made `fastfetch`, `wallust`, and `yt-x` paths portable (`~`/`$HOME`); hardened `battery-toggle` with `set -euo pipefail` and sysfs checks; improved `waybar/scripts/launch.sh` restart safety.
