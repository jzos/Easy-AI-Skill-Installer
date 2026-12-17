# ⚡ Easy AI Skill Installer (macOS & Windows)

![Easy AI Skill Installer Social Preview](./assets/social-preview.png)

[![Open Standard](https://img.shields.io/badge/Standard-Agent%20Skills%20(SKILL.md)-18e0a4?style=flat-square)](https://agentskills.io)
[![Platforms](https://img.shields.io/badge/AI%20Apps-Claude%20%7C%20ChatGPT%20%7C%20Hermes%20AI%20%7C%20Gemini%20%7C%20Grok%20%7C%20Antigravity-0ea5e9?style=flat-square)](#ai-platform-skill-windows-v12)
[![OS](https://img.shields.io/badge/OS-macOS%20%7C%20Windows%20%7C%20Linux-6366f1?style=flat-square)](#supported-operating-systems)
[![Dependencies](https://img.shields.io/badge/Dependencies-Zero%20External%20Packages-10b981?style=flat-square)](#security--privacy)
[![License: MIT](https://img.shields.io/badge/License-MIT-f59e0b?style=flat-square)](./LICENSE)

**Easy AI Skill Installer (v1.2)** is a zero-dependency visual installer and skill manager for **macOS, Windows, and Linux**. Install any open-standard **Agent Skill (`SKILL.md`) `.zip` package** in one click, and **view, enable, or disable skills individually** inside dedicated windows for **Claude**, **ChatGPT**, **Hermes AI**, **Gemini**, **Grok**, and **Google Antigravity IDE**.

---

## AI Platform Skill Windows (v1.2)

Easy AI Skill Installer includes **5 dedicated, isolated platform windows** — each with live search, `All / On / Off` filters, per-skill Enable/Disable switches, **Enable All / Disable All**, and an **⤢ Expand** pop-out window:

| Platform Window | Scanned Directories | Non-Destructive Disable Mechanism |
| :--- | :--- | :--- |
| **Claude** | `~/.claude/skills/` (+ `~/.claude/skills/synced/`) | Pauses symlink/folder in `~/.claude/.disabled-skills/` without touching `~/.agents/skills/` |
| **ChatGPT** | `~/.codex/skills/` + `~/.agents/skills/` | Writes `[[skills.config]]` (`enabled = false`) into `~/.codex/config.toml` + pauses `~/.codex/skills/` entries |
| **Hermes AI** | `~/.hermes/skills/` (including category subfolders) + `external_dirs` | Updates `skills.disabled` in `~/.hermes/config.yaml` (preserving existing keys/comments) + pauses direct entries |
| **Gemini** | `~/.gemini/skills/` + `~/.agents/skills/` | Updates `skills.disabled` in `~/.gemini/settings.json` + pauses direct `~/.gemini/skills/` entries |
| **Grok** | `~/.grok/skills/` | Pauses symlink/folder in `~/.grok/.disabled-skills/` + updates `~/.grok/skills-disabled.json` |

Disabling a skill in one platform window **never deletes your master copy in `~/.agents/skills/`** and **never disables it in the other platforms**.

---

## Google Antigravity IDE Controls

- **Ignore on Install (Step 2 Checkbox):** Check **"Ignore this skill in Google Antigravity IDE"** before clicking Install to add the skill to `~/.gemini/config/skills.json` (`exclude`) and skip Antigravity/Gemini direct paths while installing normally everywhere else.
- **Google Antigravity IDE Manager:** Scans `~/.gemini/config/skills`, `~/.gemini/antigravity/skills`, `~/.gemini/antigravity-cli/skills`, `~/.gemini/skills`, `~/.agents/skills`, and optional project folders — showing estimated token usage with 1-click Disable/Enable and bulk **Disable Shown**.

---

## Quick Start — Zero macOS Developer Warning

### macOS (Zero Developer Warning)

Apple's macOS Gatekeeper automatically tags any unsigned `.zip` downloaded through a web browser with `com.apple.quarantine`. Run the included one-line setup script once to install and locally sign the app into `/Applications`:

```bash
bash ./scripts/install_mac_app.sh
```

What this does automatically:
1. Copies `AI Skill Installer.app` (with `installer_server.py` bundled inside) to `/Applications/AI Skill Installer.app`.
2. Clears the browser quarantine attribute (`xattr -cr`).
3. Applies a local ad-hoc Apple code signature (`codesign --force --deep --sign -`).
4. Launches **AI Skill Installer.app** immediately — double-clicking it in `/Applications` opens **with zero macOS developer warning** from then on.

*(Running `python3 app/installer_server.py` directly or cloning via `git clone` also never sets `com.apple.quarantine` and never triggers Gatekeeper.)*

### Windows

1. Download **`Easy-AI-Skill-Installer-Windows.zip`** from [Releases](../../releases) (or open `windows/`).
2. Right-click → **Extract All...**
3. Double-click **`AI Skill Installer.vbs`** (no black command window; includes a zero-Python PowerShell fallback).

### Linux / WSL2

```bash
git clone https://github.com/<YOUR-GITHUB-USERNAME>/Easy-AI-Skill-Installer.git
cd Easy-AI-Skill-Installer
python3 app/installer_server.py
```

---

## Supported Operating Systems

| OS | Launcher Included | Terminal Window? | Python Required? |
| :--- | :--- | :--- | :--- |
| **macOS 12+** *(Apple Silicon & Intel)* | Native **`AI Skill Installer.app`** + `install_mac_app.sh` (zero-warning `/Applications` setup) | **None** | Uses macOS/Homebrew Python 3.9+ |
| **Windows 10 & 11** | Silent **`AI Skill Installer.vbs`** + PowerShell fallback | **None** | **Optional** |
| **Linux / WSL2** | `python3 app/installer_server.py` | Launches browser UI | Standard Python 3.9+ |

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
├── LICENSE
├── CONTRIBUTING.md
├── .gitignore
├── assets/
│   └── social-preview.png                   # 1280×640 GitHub Social Card
├── app/
│   └── installer_server.py                  # Core zero-dependency visual installer & 5-platform manager
├── macos/
│   └── AI Skill Installer.app/              # Native macOS app bundle (v1.2.0)
├── windows/
│   ├── AI Skill Installer.vbs               # Silent Windows launcher
│   └── install_fallback.ps1                 # Zero-Python PowerShell fallback
├── scripts/
│   ├── install_mac_app.sh                   # Zero-warning macOS /Applications installer (xattr + local codesign)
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
