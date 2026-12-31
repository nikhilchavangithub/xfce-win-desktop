#!/usr/bin/env bash
set -euo pipefail

BIN_DIR="$HOME/.local/bin"
SHARE_DIR="$HOME/.local/share/xfce-win-desktop"
APPS_DIR="$HOME/.local/share/applications"

RESTORE=0
if [[ "${1:-}" == "--restore" ]]; then
  RESTORE=1
fi

if [[ "$RESTORE" -eq 1 && -x "$BIN_DIR/win-xfce" ]]; then
  "$BIN_DIR/win-xfce" restore || true
fi

rm -f "$BIN_DIR/win-xfce" "$BIN_DIR/win-xfce-settings"
rm -f "$APPS_DIR/win-xfce-settings.desktop" "$APPS_DIR/win-xfce-toggle-mode.desktop"
rm -f "$HOME/.config/autostart/win-xfce-picom.desktop" "$HOME/.config/autostart/win-xfce-xcape.desktop"
rm -rf "$SHARE_DIR" "$HOME/.local/share/icons/xfce-win-desktop" "$HOME/.local/share/backgrounds/xfce-win-desktop"
rm -rf "$HOME/.themes/Win11-Fluent-Light" "$HOME/.themes/Win11-Fluent-Dark" \
       "$HOME/.themes/WinXP-Luna" "$HOME/.themes/WinXP-Royale-Noir" \
       "$HOME/.themes/Win7-Aero" "$HOME/.themes/Win7-Aero-Dark" \
       "$HOME/.themes/WinVista-Aero" "$HOME/.themes/WinVista-Aero-Light"

echo "Uninstalled xfce-win-desktop."
if [[ "$RESTORE" -eq 0 ]]; then
  echo "Your XFCE backup (if created) remains at ~/.config/xfce-win-desktop-backup."
  echo "Run './uninstall.sh --restore' before removing to automatically restore original XFCE settings."
fi
