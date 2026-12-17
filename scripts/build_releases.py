#!/usr/bin/env python3
"""Build clean standalone GitHub Release ZIPs for macOS and Windows."""

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "releases"
OUT.mkdir(exist_ok=True)


def add_file(zf: zipfile.ZipFile, arcname: str, src: Path, executable: bool = False):
    info = zipfile.ZipInfo(arcname)
    info.date_time = (2026, 12, 17, 15, 45, 0)
    info.compress_type = zipfile.ZIP_DEFLATED
    mode = 0o100755 if executable else 0o100644
    info.external_attr = (mode & 0xFFFF) << 16
    zf.writestr(info, src.read_bytes())


def add_text(zf: zipfile.ZipFile, arcname: str, text: str):
    info = zipfile.ZipInfo(arcname)
    info.date_time = (2026, 12, 17, 15, 45, 0)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = (0o100644 & 0xFFFF) << 16
    zf.writestr(info, text.encode("utf-8"))


MAC_README = """EASY AI SKILL INSTALLER v1.3 (macOS — Applications & Dock Ready)
================================================================

RECOMMENDED (Zero Developer Warning + Pins to Dock):
Open Terminal inside this unzipped folder and run:

  bash ./Install-Mac-App-No-Warning.sh --add-to-dock

(Or omit --add-to-dock to install into /Applications and drag to the Dock yourself.)

MANUAL DRAG-AND-DROP:
Drag "AI Skill Installer.app" straight into /Applications, then drag it to your Dock.
If macOS prompts once on first open, go to:
  System Settings -> Privacy & Security -> click "Open Anyway".
"""

WIN_README = """EASY AI SKILL INSTALLER v1.3 (Windows)
======================================
1. Right-click the ZIP -> Extract All...
2. Double-click "AI Skill Installer.vbs" to launch immediately (no CMD window!).
3. Optional: Double-click "Create-Desktop-Shortcut.vbs" to add a Desktop shortcut
   with the Magic Unbox icon (right-click it to Pin to Taskbar or Start).
"""


def build():
    server_py = ROOT / "app" / "installer_server.py"
    plist = ROOT / "macos" / "AI Skill Installer.app" / "Contents" / "Info.plist"
    launch = ROOT / "macos" / "AI Skill Installer.app" / "Contents" / "MacOS" / "launch"
    icns = ROOT / "macos" / "AI Skill Installer.app" / "Contents" / "Resources" / "AppIcon.icns"
    mac_install_sh = ROOT / "scripts" / "install_mac_app.sh"
    vbs = ROOT / "windows" / "AI Skill Installer.vbs"
    shortcut_vbs = ROOT / "windows" / "Create-Desktop-Shortcut.vbs"
    ps1 = ROOT / "windows" / "install_fallback.ps1"
    ico = ROOT / "windows" / "AppIcon.ico"

    mac_zip = OUT / "Easy-AI-Skill-Installer-Mac.zip"
    with zipfile.ZipFile(mac_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        add_file(zf, "Easy-AI-Skill-Installer-Mac/AI Skill Installer.app/Contents/Info.plist", plist)
        add_file(zf, "Easy-AI-Skill-Installer-Mac/AI Skill Installer.app/Contents/MacOS/launch", launch, executable=True)
        add_file(zf, "Easy-AI-Skill-Installer-Mac/AI Skill Installer.app/Contents/Resources/installer_server.py", server_py, executable=True)
        if icns.exists():
            add_file(zf, "Easy-AI-Skill-Installer-Mac/AI Skill Installer.app/Contents/Resources/AppIcon.icns", icns)
        if mac_install_sh.exists():
            add_file(zf, "Easy-AI-Skill-Installer-Mac/Install-Mac-App-No-Warning.sh", mac_install_sh, executable=True)
        add_text(zf, "Easy-AI-Skill-Installer-Mac/START-HERE.txt", MAC_README)

    win_zip = OUT / "Easy-AI-Skill-Installer-Windows.zip"
    with zipfile.ZipFile(win_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        add_file(zf, "Easy-AI-Skill-Installer-Windows/AI Skill Installer.vbs", vbs)
        if shortcut_vbs.exists():
            add_file(zf, "Easy-AI-Skill-Installer-Windows/Create-Desktop-Shortcut.vbs", shortcut_vbs)
        add_file(zf, "Easy-AI-Skill-Installer-Windows/install_fallback.ps1", ps1)
        if ico.exists():
            add_file(zf, "Easy-AI-Skill-Installer-Windows/AppIcon.ico", ico)
        add_file(zf, "Easy-AI-Skill-Installer-Windows/app/installer_server.py", server_py)
        add_text(zf, "Easy-AI-Skill-Installer-Windows/START-HERE.txt", WIN_README)

    print(f"Built {mac_zip.name} ({mac_zip.stat().st_size:,} bytes)")
    print(f"Built {win_zip.name} ({win_zip.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build()
