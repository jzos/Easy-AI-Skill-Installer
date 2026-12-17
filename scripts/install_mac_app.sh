#!/bin/bash
# Easy AI Skill Installer v1.3 — macOS /Applications & Dock Installer
# - Installs "AI Skill Installer.app" (with Magic Unbox icon) into /Applications
# - Clears browser quarantine (xattr -cr) & applies local ad-hoc signature so macOS
#   never shows the "unidentified developer" prompt again
# - Pass --add-to-dock to automatically pin the Magic Unbox icon to your macOS Dock!

set -euo pipefail

ADD_TO_DOCK=0
for arg in "$@"; do
  if [ "$arg" = "--add-to-dock" ]; then
    ADD_TO_DOCK=1
  fi
done

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

APP_SRC=""
for cand in \
  "$SCRIPT_DIR/AI Skill Installer.app" \
  "$SCRIPT_DIR/../macos/AI Skill Installer.app" \
  "$SCRIPT_DIR/macos/AI Skill Installer.app"; do
  if [ -d "$cand" ]; then
    APP_SRC="$cand"
    break
  fi
done

SERVER_SRC=""
for cand in \
  "$SCRIPT_DIR/AI Skill Installer.app/Contents/Resources/installer_server.py" \
  "$SCRIPT_DIR/../app/installer_server.py" \
  "$SCRIPT_DIR/app/installer_server.py"; do
  if [ -f "$cand" ]; then
    SERVER_SRC="$cand"
    break
  fi
done

if [ -z "$APP_SRC" ] || [ -z "$SERVER_SRC" ]; then
  echo "Error: Could not find AI Skill Installer.app or installer_server.py."
  echo "Make sure you extracted the full ZIP folder before running this script."
  exit 1
fi

DEST_DIR="/Applications"
if [ ! -w "$DEST_DIR" ]; then
  DEST_DIR="$HOME/Applications"
  mkdir -p "$DEST_DIR"
fi

APP_DEST="$DEST_DIR/AI Skill Installer.app"

echo "1/4 Installing AI Skill Installer.app to $APP_DEST ..."
rm -rf "$APP_DEST"
cp -R "$APP_SRC" "$APP_DEST"

mkdir -p "$APP_DEST/Contents/Resources"
cp "$SERVER_SRC" "$APP_DEST/Contents/Resources/installer_server.py"
chmod +x "$APP_DEST/Contents/MacOS/launch" "$APP_DEST/Contents/Resources/installer_server.py"

echo "2/4 Clearing macOS quarantine flag & applying local ad-hoc signature..."
xattr -cr "$APP_DEST" 2>/dev/null || true
if command -v codesign >/dev/null 2>&1; then
  codesign --force --deep --sign - "$APP_DEST" >/dev/null 2>&1 || true
fi
touch "$APP_DEST"

if [ "$ADD_TO_DOCK" = "1" ]; then
  echo "3/4 Pinning AI Skill Installer to your macOS Dock..."
  if ! defaults read com.apple.dock persistent-apps 2>/dev/null | grep -q "AI Skill Installer.app"; then
    defaults write com.apple.dock persistent-apps -array-add \
      "<dict><key>tile-data</key><dict><key>file-data</key><dict><key>_CFURLString</key><string>file://$APP_DEST/</string><key>_CFURLStringType</key><integer>15</integer></dict></dict></dict>"
    killall Dock 2>/dev/null || true
  fi
else
  echo "3/4 Tip: Drag \"$APP_DEST\" onto your Dock to pin it (or re-run with --add-to-dock)."
fi

echo "4/4 Launching AI Skill Installer..."
open "$APP_DEST"
echo "Done! You can now launch AI Skill Installer anytime from Applications, Spotlight, or your Dock."
