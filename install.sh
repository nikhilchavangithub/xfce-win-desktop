#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="$HOME/.local/bin"
SHARE_DIR="$HOME/.local/share/xfce-win-desktop"
APPS_DIR="$HOME/.local/share/applications"

ERA="win11"
MODE="light"
ALIGN="left"
SKIP_UPSTREAM=0

usage() {
  cat <<EOF
Usage: ./install.sh [OPTIONS]

Options:
  --era <win11|win7|vista|xp>   Initial Windows era preset (default: win11)
  --mode <light|dark>           Color mode (default: light)
  --align <left|center>         Taskbar alignment (default: left)
  --skip-themes                 Skip downloading upstream Fluent GTK, Win11 icons & cursors
  -h, --help                    Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --era) ERA="$2"; shift 2 ;;
    --mode) MODE="$2"; shift 2 ;;
    --align) ALIGN="$2"; shift 2 ;;
    --skip-themes) SKIP_UPSTREAM=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
done

echo "==> Installing xfce-win-desktop (era=$ERA, mode=$MODE, align=$ALIGN)"

# 1. Install CLI, Settings GUI, UI, scripts, and assets into user home (no sudo required)
mkdir -p "$BIN_DIR" "$SHARE_DIR" "$APPS_DIR"
install -m 755 "$REPO_DIR/bin/win-xfce" "$BIN_DIR/win-xfce"
install -m 755 "$REPO_DIR/bin/win-xfce-settings" "$BIN_DIR/win-xfce-settings"
rm -rf "$SHARE_DIR/assets" "$SHARE_DIR/ui" "$SHARE_DIR/scripts"
cp -r "$REPO_DIR/assets" "$SHARE_DIR/assets"
cp -r "$REPO_DIR/ui" "$SHARE_DIR/ui"
cp -r "$REPO_DIR/scripts" "$SHARE_DIR/scripts"

# 2. Generate all 8 custom Light & Dark Windows XFWM4 window border themes
if [[ -f "$REPO_DIR/scripts/generate_xfwm4_themes.py" ]]; then
  echo "==> Generating Windows 11 / 7 / Vista / XP (Light & Dark) XFWM4 themes..."
  python3 "$REPO_DIR/scripts/generate_xfwm4_themes.py" "$HOME/.themes"
fi

# 3. Install Start Menu desktop entries (avoid duplicate toggle entry if vtf-theme-toggle exists)
cat > "$APPS_DIR/win-xfce-settings.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Windows Personalization
Comment=Customize Windows taskbar, Start menu, era preset, accent color, and wallpaper
Exec=$BIN_DIR/win-xfce-settings
Icon=$HOME/.local/share/icons/xfce-win-desktop/start-win11.svg
Terminal=false
Categories=Settings;DesktopSettings;
EOF

if [[ ! -f "$APPS_DIR/vtf-theme-toggle.desktop" ]]; then
  cat > "$APPS_DIR/win-xfce-toggle-mode.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Switch Dark / Light Mode
Comment=Toggle Windows Light and Dark desktop themes
Exec=$BIN_DIR/win-xfce toggle-mode
Icon=preferences-desktop-theme
Terminal=false
Categories=Settings;DesktopSettings;
EOF
fi

# 4. Install upstream Fluent GTK/XFWM4 theme, Win11 icons & white Windows 11 cursors
if [[ "$SKIP_UPSTREAM" -eq 0 ]]; then
  if [[ ! -d "$HOME/.themes/Fluent-Light" || ! -d "$HOME/.themes/Fluent-Dark" ]]; then
    if command -v git >/dev/null 2>&1; then
      echo "==> Installing Fluent GTK theme (vinceliuice/Fluent-gtk-theme)..."
      mkdir -p "$HOME/.themes"
      TMP_FLUENT="$(mktemp -d)"
      git clone --depth 1 https://github.com/vinceliuice/Fluent-gtk-theme.git "$TMP_FLUENT"
      "$TMP_FLUENT/install.sh" -d "$HOME/.themes" -t default -s standard --tweaks noborder
      rm -rf "$TMP_FLUENT"
    fi
  fi

  if [[ ! -d "$HOME/.local/share/icons/Win11" ]]; then
    if command -v git >/dev/null 2>&1; then
      echo "==> Installing Win11 icon theme (yeyushengfan258/Win11-icon-theme)..."
      mkdir -p "$HOME/.local/share/icons"
      TMP_ICONS="$(mktemp -d)"
      git clone --depth 1 https://github.com/yeyushengfan258/Win11-icon-theme.git "$TMP_ICONS"
      "$TMP_ICONS/install.sh" -d "$HOME/.local/share/icons" -t default
      rm -rf "$TMP_ICONS"
    fi
  fi

  if [[ ! -d "$HOME/.local/share/icons/Fluent-cursors" ]]; then
    if command -v git >/dev/null 2>&1; then
      echo "==> Installing white Windows 11 cursors (Fluent-cursors)..."
      mkdir -p "$HOME/.local/share/icons"
      TMP_CUR="$(mktemp -d)"
      git clone --depth 1 --filter=blob:none --sparse https://github.com/vinceliuice/Fluent-icon-theme.git "$TMP_CUR"
      (cd "$TMP_CUR" && git sparse-checkout set cursors/dist cursors/dist-dark)
      cp -r "$TMP_CUR/cursors/dist" "$HOME/.local/share/icons/Fluent-cursors"
      cp -r "$TMP_CUR/cursors/dist-dark" "$HOME/.local/share/icons/Fluent-dark-cursors"
      rm -rf "$TMP_CUR"
    fi
  fi
fi

# 5. Ensure ~/.local/bin is on PATH for future shells
for rcfile in "$HOME/.bashrc" "$HOME/.profile"; do
  if [[ -f "$rcfile" ]] && ! grep -q '\.local/bin' "$rcfile"; then
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$rcfile"
  fi
done

# 6. Back up existing XFCE settings once, then apply preset
"$BIN_DIR/win-xfce" backup
"$BIN_DIR/win-xfce" preset "$ERA" --mode "$MODE"
if [[ "$ALIGN" == "center" ]]; then
  "$BIN_DIR/win-xfce" set taskbar_align=center
fi

echo ""
echo "Done! Installed xfce-win-desktop."
echo "  • Open GUI Settings:  win-xfce-settings  (or press Win+I / 'Windows Personalization' in Start)"
echo "  • Switch Era:         win-xfce preset <win11|win7|vista|xp> --mode <light|dark>"
echo "  • Center Taskbar:     win-xfce set taskbar_align=center"
echo "  • Toggle Light/Dark:  win-xfce toggle-mode"
if [[ ! -f /usr/share/xfce4/panel/plugins/docklike.desktop ]] || ! command -v xcape >/dev/null 2>&1; then
  echo ""
  echo "Optional enhanced Windows taskbar & Win-tap packages (Debian/Ubuntu):"
  echo "  sudo apt install -y xfce4-docklike-plugin xcape picom"
fi
