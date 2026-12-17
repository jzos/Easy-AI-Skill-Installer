#!/bin/bash
# Easy AI Skill Installer — Zero-Warning macOS Setup
# Copies AI Skill Installer.app into /Applications, removes macOS browser
# quarantine attributes, applies a local ad-hoc signature so macOS never
# shows the "unidentified developer" prompt again, and launches the app.

set -euo pipefail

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

echo "Installing AI Skill Installer.app to $APP_DEST ..."
rm -rf "$APP_DEST"
cp -R "$APP_SRC" "$APP_DEST"

mkdir -p "$APP_DEST/Contents/Resources"
cp "$SERVER_SRC" "$APP_DEST/Contents/Resources/installer_server.py"
chmod +x "$APP_DEST/Contents/MacOS/launch" "$APP_DEST/Contents/Resources/installer_server.py"

echo "Clearing macOS quarantine flag and applying local ad-hoc signature..."
xattr -cr "$APP_DEST" 2>/dev/null || true
if command -v codesign >/dev/null 2>&1; then
  codesign --force --deep --sign - "$APP_DEST" >/dev/null 2>&1 || true
fi

echo "Done! Launching AI Skill Installer (zero developer warning)..."
open "$APP_DEST"
