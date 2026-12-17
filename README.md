# Easy AI Skill Installer (v1.3 — macOS, Windows & Linux)

![Easy AI Skill Installer Social Preview](./assets/social-preview.png)

[![Open Standard](https://img.shields.io/badge/Standard-Agent%20Skills%20(SKILL.md)-18e0a4?style=flat-square)](https://agentskills.io)
[![Platforms](https://img.shields.io/badge/AI%20Apps-Claude%20%7C%20ChatGPT%20%7C%20Hermes%20AI%20%7C%20Gemini%20%7C%20Grok%20%7C%20Antigravity-0ea5e9?style=flat-square)](#ai-platform-skill-windows)
[![OS](https://img.shields.io/badge/OS-macOS%20%7C%20Windows%20%7C%20Linux-6366f1?style=flat-square)](#supported-operating-systems)
[![Dependencies](https://img.shields.io/badge/Dependencies-Zero%20External%20Packages-10b981?style=flat-square)](#security--privacy)
[![License: MIT](https://img.shields.io/badge/License-MIT-f59e0b?style=flat-square)](./LICENSE)

**Easy AI Skill Installer (v1.3)** is a zero-dependency visual installer and skill manager for **macOS, Windows, and Linux**, featuring the custom **Magic Unbox** icon across macOS (`/Applications` & Dock), Windows (`.ico` shortcut), Linux (`.png`/`.desktop`), and the browser GUI/favicon.

Install any open-standard **Agent Skill (`SKILL.md`) `.zip` package** in one click, and **view, enable, or disable skills individually** inside dedicated windows for **Claude**, **ChatGPT**, **Hermes AI**, **Gemini**, **Grok**, and **Google Antigravity IDE**.

---

## Install into macOS `/Applications` & Launch From Your Dock

See also: [MACOS-APPLICATIONS-INSTALL.txt](./MACOS-APPLICATIONS-INSTALL.txt)

### Option A — One-Command Install + Auto-Pin to Dock (Zero Developer Warning)

Unzip the project, open Terminal inside the `Easy-AI-Skill-Installer` folder, and run:

```bash
bash ./scripts/install_mac_app.sh --add-to-dock
```

What this does automatically:
1. Copies the self-contained **`AI Skill Installer.app`** (with multi-res Retina Magic Unbox `AppIcon.icns`) into `/Applications/AI Skill Installer.app`.
2. Clears macOS's browser quarantine flag (`xattr -cr`) and applies a local ad-hoc signature (`codesign --force --deep --sign -`) so macOS never shows the "unidentified developer" prompt again.
3. Pins **AI Skill Installer** directly to your **macOS Dock** and launches it immediately. *(Omit `--add-to-dock` if you prefer to drag it to the Dock manually.)*

### Option B — Manual Drag & Drop to `/Applications` and Dock

1. Open `macos/` and drag **`AI Skill Installer.app`** straight into **`/Applications`** (the `.app` is 100% self-contained).
2. Drag **`AI Skill Installer.app`** from `/Applications` onto your **Dock**.
3. Clicking the Magic Unbox Dock icon launches the GUI—and if the local server is already running, clicking the Dock icon re-opens the browser tab cleanly without starting duplicate servers.

---

## Windows & Linux Quick Start

### Windows
1. Extract **`releases/Easy-AI-Skill-Installer-Windows.zip`** (or open `windows/`).
2. Double-click **`AI Skill Installer.vbs`** (zero command window; includes a zero-Python PowerShell fallback).
3. *(Optional)* Double-click **`Create-Desktop-Shortcut.vbs`** to create a Desktop shortcut with the Magic Unbox `.ico` icon (right-click to **Pin to Taskbar** or **Start**).

### Linux / WSL2
```bash
python3 app/installer_server.py
```
Icon assets for Linux launchers are included in `assets/icons/magic-unbox-icon.svg`, `assets/icons/magic-unbox-icon-512.png`, and `linux/easy-ai-skill-installer.desktop`.

---

## AI Platform Skill Windows

Each of the 5 major AI platforms has its own isolated management window (with search, `All / On / Off` filters, per-skill Enable/Disable switches, **Enable All / Disable All**, and **⤢ Expand**):

| Platform Window | Scanned Directories | Non-Destructive Disable Mechanism |
| :--- | :--- | :--- |
| **Claude** | `~/.claude/skills/` (+ `~/.claude/skills/synced/`) | Pauses symlink/folder in `~/.claude/.disabled-skills/` without touching `~/.agents/skills/` |
| **ChatGPT** | `~/.codex/skills/` + `~/.agents/skills/` | Writes `[[skills.config]]` (`enabled = false`) into `~/.codex/config.toml` + pauses `~/.codex/skills/` entries |
| **Hermes AI** | `~/.hermes/skills/` (including category subfolders) + `external_dirs` | Updates `skills.disabled` in `~/.hermes/config.yaml` (preserving existing keys/comments) + pauses direct entries |
| **Gemini** | `~/.gemini/skills/` + `~/.agents/skills/` | Updates `skills.disabled` in `~/.gemini/settings.json` + pauses direct `~/.gemini/skills/` entries |
| **Grok** | `~/.grok/skills/` | Pauses symlink/folder in `~/.grok/.disabled-skills/` + updates `~/.grok/skills-disabled.json` |

---

## Google Antigravity IDE Controls

- **Ignore on Install (Step 2 Checkbox):** Check **"Ignore this skill in Google Antigravity IDE"** before clicking Install to add the skill to `~/.gemini/config/skills.json` (`exclude`) and skip Antigravity/Gemini direct paths while installing normally everywhere else.
- **Google Antigravity IDE Manager:** Scans global and optional workspace skill folders, shows estimated context token usage, and lets you disable/re-enable skills non-destructively.

---

## Supported Operating Systems

| OS | App / Icon Format | Launcher | Python Required? |
| :--- | :--- | :--- | :--- |
| **macOS 12+** *(Apple Silicon & Intel)* | Multi-res Retina `.icns` (`128–1024px`) | Native **`AI Skill Installer.app`** (`/Applications` & Dock) | Uses macOS/Homebrew Python 3.9+ |
| **Windows 10 & 11** | Multi-res `.ico` (`16–256px`) | Silent **`AI Skill Installer.vbs`** + PowerShell fallback | **Optional** |
| **Linux / WSL2** | `.svg` + `512×512` `.png` + `.desktop` | `python3 app/installer_server.py` | Standard Python 3.9+ |

---

## Security & Privacy

- **100% Localhost Only:** Binds strictly to `127.0.0.1`, makes zero outbound network calls, and shuts down cleanly on **Close Installer**.
- **Zero External Dependencies:** Pure Python 3 standard library + vanilla HTML/CSS/JS.
- **ZIP Slip Protection & Symlink Safety:** Rejects unsafe paths (`..` / absolute paths) and never moves shared `~/.agents/skills/` master folders.

---

## Repository Structure

```text
Easy-AI-Skill-Installer/
├── README.md
├── MACOS-APPLICATIONS-INSTALL.txt           # Step-by-step /Applications & Dock guide
├── LICENSE
├── CONTRIBUTING.md
├── .gitignore
├── assets/
│   ├── social-preview.png                   # Updated 1280×640 GitHub Social Card
│   └── icons/
│       ├── magic-unbox-icon.svg             # Master scalable vector SVG
│       ├── magic-unbox-icon-512.png         # 512×512 PNG for Linux & docs
│       ├── AppIcon.icns                     # Multi-res macOS Retina Dock icon
│       └── AppIcon.ico                      # Multi-res Windows icon
├── app/
│   └── installer_server.py                  # Core zero-dependency GUI (Magic Unbox header + favicon)
├── macos/
│   └── AI Skill Installer.app/              # Self-contained macOS app bundle ready for /Applications & Dock
├── windows/
│   ├── AI Skill Installer.vbs               # Silent Windows launcher
│   ├── Create-Desktop-Shortcut.vbs          # Creates Desktop shortcut with Magic Unbox .ico
│   ├── AppIcon.ico                          # Windows multi-res icon
│   └── install_fallback.ps1                 # Zero-Python PowerShell fallback
├── linux/
│   └── easy-ai-skill-installer.desktop      # Linux desktop launcher entry
├── scripts/
│   ├── install_mac_app.sh                   # Zero-warning /Applications + optional --add-to-dock installer
│   └── build_releases.py                    # Rebuilds Mac & Windows standalone release ZIPs
├── examples/
│   └── hello-skill.zip                      # Sample SKILL.md ZIP for quick testing
└── releases/
    ├── Easy-AI-Skill-Installer-Mac.zip      # Standalone macOS release asset
    └── Easy-AI-Skill-Installer-Windows.zip  # Standalone Windows release asset
```

---

## License

MIT License — free to use, modify, and distribute. See [LICENSE](./LICENSE).
