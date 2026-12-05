#!/usr/bin/env python3
"""Build clean standalone GitHub Release ZIPs for macOS, Windows, and Universal."""

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "releases"
OUT.mkdir(exist_ok=True)


def add_file(zf: zipfile.ZipFile, arcname: str, src: Path, executable: bool = False):
    info = zipfile.ZipInfo(arcname)
    info.compress_type = zipfile.ZIP_DEFLATED
    mode = 0o100755 if executable else 0o100644
    info.external_attr = (mode & 0xFFFF) << 16
    zf.writestr(info, src.read_bytes())


def add_text(zf: zipfile.ZipFile, arcname: str, text: str):
    info = zipfile.ZipInfo(arcname)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = (0o100644 & 0xFFFF) << 16
    zf.writestr(info, text.encode("utf-8"))


MAC_README = """EASY AI SKILL INSTALLER (macOS)
===============================
1. Right-click (Control-click) "AI Skill Installer.app" -> Open -> Open.
   (macOS asks once on first run; normal double-click works after that.)
2. Drag & drop ANY SKILL.md .zip file onto the browser screen and click Install!
"""

WIN_README = """EASY AI SKILL INSTALLER (Windows)
=================================
1. Double-click "AI Skill Installer.vbs" (no black command window!).
2. Drag & drop ANY SKILL.md .zip file onto the browser screen and click Install!
   (If Python isn't installed, a native Windows file-picker installer opens automatically.)
"""

def build():
    server_py = ROOT / "app" / "installer_server.py"
    plist = ROOT / "macos" / "AI Skill Installer.app" / "Contents" / "Info.plist"
    launch = ROOT / "macos" / "AI Skill Installer.app" / "Contents" / "MacOS" / "launch"
    icns = ROOT / "macos" / "AI Skill Installer.app" / "Contents" / "Resources" / "AppIcon.icns"
    vbs = ROOT / "windows" / "AI Skill Installer.vbs"
    ps1 = ROOT / "windows" / "install_fallback.ps1"

    # 1. macOS Release ZIP
    mac_zip = OUT / "Easy-AI-Skill-Installer-Mac.zip"
    with zipfile.ZipFile(mac_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        add_file(zf, "Easy-AI-Skill-Installer-Mac/AI Skill Installer.app/Contents/Info.plist", plist)
        add_file(zf, "Easy-AI-Skill-Installer-Mac/AI Skill Installer.app/Contents/MacOS/launch", launch, executable=True)
        add_file(zf, "Easy-AI-Skill-Installer-Mac/AI Skill Installer.app/Contents/Resources/installer_server.py", server_py, executable=True)
        if icns.exists():
            add_file(zf, "Easy-AI-Skill-Installer-Mac/AI Skill Installer.app/Contents/Resources/AppIcon.icns", icns)
        add_text(zf, "Easy-AI-Skill-Installer-Mac/START-HERE.txt", MAC_README)

    # 2. Windows Release ZIP
    win_zip = OUT / "Easy-AI-Skill-Installer-Windows.zip"
    with zipfile.ZipFile(win_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        add_file(zf, "Easy-AI-Skill-Installer-Windows/AI Skill Installer.vbs", vbs)
        add_file(zf, "Easy-AI-Skill-Installer-Windows/install_fallback.ps1", ps1)
        add_file(zf, "Easy-AI-Skill-Installer-Windows/app/installer_server.py", server_py)
        add_text(zf, "Easy-AI-Skill-Installer-Windows/START-HERE.txt", WIN_README)

    print(f"Built {mac_zip.name} ({mac_zip.stat().st_size:,} bytes)")
    print(f"Built {win_zip.name} ({win_zip.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build()
