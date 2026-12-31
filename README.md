# xfce-win-desktop

A lightweight, **zero-sudo, Windows-customizable desktop kit for XFCE** (Ubuntu, Xubuntu, Linux Mint, Debian, Fedora, Arch).

Transform a stock or macOS-styled XFCE desktop into a clean, native **Windows 11, Windows 7, Windows Vista, or Windows XP** desktop — complete with a **Windows Personalization Settings GUI**, live accent color picker, left or centered taskbar, dynamic GTK3 CSS generator, custom Start menu layouts, and bundled wallpapers.

---

## Features

- **4 Classic & Modern Windows Eras** (paired **Light** & **Dark** modes):
  - **Windows 11 Fluent** — Frosted Mica taskbar, icon-only window buttons with Fluent blue active underlines, pinned icon-grid Start menu with top search bar, and Bloom wallpapers.
  - **Windows 7 Aero** — Translucent sky-blue Aero glass taskbar, glowing Aero Start orb, and Aero Harmony wallpapers.
  - **Windows Vista Aero** — Deep smoked obsidian-teal glass taskbar, emerald-aqua aurora accents, and Aurora wallpapers.
  - **Windows XP Luna** — Royal blue Luna gradient taskbar, glossy green italic *Start* pill button, labeled window buttons, and Bliss hills wallpapers (plus Royale Noir dark mode).
- **Full Windows Look & Overall Feel** (not just the taskbar!):
  - **All 8 Custom Era XFWM4 Window Borders** — Automatically generated for both Light & Dark modes (`Win11-Fluent-Light/Dark` with crisp titles & app icons, `Win7-Aero` Light/Dark, `WinVista-Aero` Light/Dark, `WinXP-Luna`, and `WinXP-Royale-Noir`).
  - **Unified Windows Taskbar (`xfce4-docklike-plugin` auto-integration)** — When `xfce4-docklike-plugin` is installed, merges pinned apps and open windows into one bar with Fluent accent underlines and live hover window previews (falls back cleanly to icon-only `tasklist` otherwise).
  - **Full Toolkit Sync (GTK4, GTK3, GTK2, Chrome/Electron, Terminal, Rofi)** — Syncs `~/.config/gtk-4.0`, `~/.config/gtk-3.0/settings.ini`, `~/.gtkrc-2.0`, `gsettings color-scheme`, Microsoft Windows Terminal palette (`xfce4-terminal`), and Fluent Search (`rofi`).
  - **White Windows 11 Cursors (`Fluent-cursors`) & System Tray Applets** — Installs crisp white Windows 11 cursors plus configurable Clipboard History (`Win+V`), Power/Battery, Keyboard layout (`ENG`), and Weather tray applets.
  - **Compositor (`picom`) & Conflict-Free `Win` Tap (`xcape`)** — Auto-configures `picom` (GLX dual-kawase blur on GPUs, safe XRender fades/shadows on RDP/VNC) and `xcape` so tapping `Win` opens Start without clashing with `Win+E`, `Win+D`, `Win+I`, `Win+R`, `Win+V`, `Win+Shift+S`, or `Win+Arrow` Aero Snap.
  - **Desktop & File Explorer Ergonomics** — Configurable Desktop icons (Home, Recycle Bin, This PC, Removable Drives) with high-contrast labels, breadcrumb pathbar + double-click + folders-first + right-click VS Code/Copy Path actions in Thunar, and **bottom-right** Windows toast notifications.
- **Windows Personalization Settings App (`win-xfce-settings`)** — Opens in an isolated native app window (`Python 3` stdlib only — zero extra dependencies!) with live controls for:
  - **Era Presets & Light/Dark Mode**
  - **Accent Color Swatches + Custom Color Picker** (updates taskbar pills, Start search focus bar, and active category rails live)
  - **Taskbar:** Left or Centered alignment, Bottom or Top edge, Compact / Standard / Large height, Opacity slider (`75%–100%`), Icon-only vs Labeled window buttons, thin bottom-right Show Desktop corner sliver, 12h/24h & 2-line Windows clock
  - **Start Menu:** Pinned Icon Grid / List / Tree layout, Start button label toggle, User avatar footer toggle, custom popup width & height
  - **Wallpaper Gallery:** 8 bundled high-resolution Light/Dark wallpapers across XP, Vista, 7, and 11
  - **Safe Backup & Restore:** One-click backup and rollback of your original XFCE settings
- **Full CLI (`win-xfce`)** — Scriptable single-command customization for dotfiles and remote desktops.
- **No `sudo` Required** — Installs cleanly into `~/.local/bin`, `~/.local/share`, `~/.themes`, and `~/.config`.

---

## Quick Install

```bash
git clone https://github.com/nikhilchavangithub/xfce-win-desktop.git
cd xfce-win-desktop
chmod +x install.sh uninstall.sh bin/win-xfce bin/win-xfce-settings
./install.sh
```

### Installer Options

```bash
./install.sh --era win11 --mode light --align center   # Centered Windows 11 Light
./install.sh --era win11 --mode dark  --align center   # Centered Windows 11 Dark
./install.sh --era win7  --mode light --align left     # Classic Windows 7 Aero
./install.sh --era vista --mode dark  --align left     # Classic Windows Vista Aurora
./install.sh --era xp    --mode light --align left     # Classic Windows XP Luna
./install.sh --skip-themes                             # Skip downloading Fluent/Win11 upstream themes
```

### Requirements

- **XFCE 4.16+** with `xfce4-panel`, `xfce4-whiskermenu-plugin`, and `xfconf-query`
- **Python 3.10+** (standard library only)
- `git` and `sassc` (only if installing the optional upstream Fluent GTK theme)

---

## Customizing Like Windows

### 1. GUI Settings App
Launch **Windows Personalization** from the Start menu or run:

```bash
win-xfce-settings
```

Every toggle, slider, swatch, and preset applies immediately to your live XFCE desktop and persists in `~/.config/xfce-win-desktop/config.json`.

### 2. CLI Commands (`win-xfce`)

```bash
# Switch entire Windows era
win-xfce preset win11 --mode dark
win-xfce preset win7  --mode light
win-xfce preset vista --mode dark
win-xfce preset xp    --mode light

# Toggle Light / Dark mode instantly
win-xfce toggle-mode

# Fine-tune individual Windows settings
win-xfce set taskbar_align=center
win-xfce set accent="#744DA9"
win-xfce set taskbar_size=46 taskbar_opacity=92
win-xfce set taskbar_labels=false show_desktop_btn=true
win-xfce set clock_24h=true clock_two_line=true
win-xfce set start_layout=grid start_width=640 start_height=520
win-xfce set wallpaper=win7-dark

# Inspect current config or restore backup
win-xfce status
win-xfce backup
win-xfce restore
```

---

## Uninstall & Restore

```bash
./uninstall.sh --restore
```

This removes `xfce-win-desktop` binaries/assets and restores your original XFCE settings from `~/.config/xfce-win-desktop-backup`.

---

## Upstream Credits & License

- **This repository** (scripts, dynamic GTK3 CSS generator, Personalization Settings app, custom SVG icons, and generated wallpapers) is licensed under the **MIT License** — see [LICENSE](LICENSE).
- Upstream GTK/XFWM4 and icon themes fetched by `install.sh`:
  - [vinceliuice/Fluent-gtk-theme](https://github.com/vinceliuice/Fluent-gtk-theme) (GPL-3.0)
  - [yeyushengfan258/Win11-icon-theme](https://github.com/yeyushengfan258/Win11-icon-theme) (GPL-3.0)

*Disclaimer: This is an unofficial open-source community theme and customization kit for XFCE and is not affiliated with or endorsed by Microsoft.*
