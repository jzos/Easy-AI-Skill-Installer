# ⚡ Easy AI Skill Installer (macOS & Windows)

![Easy AI Skill Installer Social Preview](./assets/social-preview.png)

[![Open Standard](https://img.shields.io/badge/Standard-Agent%20Skills%20(SKILL.md)-18e0a4?style=flat-square)](https://agentskills.io)
[![Platforms](https://img.shields.io/badge/AI%20Apps-Hermes%20%7C%20Claude%20%7C%20ChatGPT%20%7C%20Gemini%20%7C%20Grok%20%7C%20Codex-0ea5e9?style=flat-square)](#supported-ai-platforms)
[![OS](https://img.shields.io/badge/OS-macOS%20%7C%20Windows%20%7C%20Linux-6366f1?style=flat-square)](#supported-operating-systems)
[![Dependencies](https://img.shields.io/badge/Dependencies-Zero%20External%20Packages-10b981?style=flat-square)](#security--privacy)
[![License: MIT](https://img.shields.io/badge/License-MIT-f59e0b?style=flat-square)](./LICENSE)

**Easy AI Skill Installer** is a zero-terminal, zero-dependency visual installer for **macOS, Windows, and Linux** that lets anyone — including non-developers — install any open-standard **Agent Skill (`SKILL.md`) `.zip` package** into **Hermes Agent, Claude Code, OpenAI Codex, Gemini CLI, Grok Build, Cursor, Windsurf, and Goose** in one click, while providing guided 1-click upload helpers for **Claude.ai, Gemini Web, ChatGPT Web, and Grok.com**.

No digging through hidden `.claude/` or `.agents/` folders. No terminal commands. No third-party dependencies.

---

## Table of Contents

- [Why This Exists](#why-this-exists)
- [Supported AI Platforms](#supported-ai-platforms)
- [Supported Operating Systems](#supported-operating-systems)
- [Quick Start (Zero Terminal)](#quick-start-zero-terminal)
  - [macOS](#macos)
  - [Windows](#windows)
  - [Linux / WSL2](#linux--wsl2)
- [How It Works Under the Hood](#how-it-works-under-the-hood)
- [For Skill Creators: Pre-Load Your Own Skill](#for-skill-creators-pre-load-your-own-skill)
- [Security & Privacy](#security--privacy)
- [Repository Structure](#repository-structure)
- [Troubleshooting](#troubleshooting)
- [License](#license)

---

## Why This Exists

The open **Agent Skills (`SKILL.md`)** format works across dozens of AI platforms, yet installing a single `.zip` skill manually still means finding hidden folders (`~/.hermes/skills/`, `~/.claude/skills/`, `~/.agents/skills/`, `~/.gemini/skills/`, `~/.grok/skills/`), stripping macOS `__MACOSX` junk files, remembering platform-specific trigger prefixes (`/`, `@`, `$`), and navigating cloud upload settings.

**Easy AI Skill Installer** turns that entire process into a 3-step drag-and-drop screen:

1. **Drop any `SKILL.md` `.zip`** — Validates frontmatter, cleans hidden OS junk, and lists every file inside before touching your disk.
2. **One-click local install** — Saves a single master copy to `~/.agents/skills/<skill-name>/` and symlinks every checked local AI app so future updates stay automatically in sync.
3. **Cloud web app assistant** — Highlights a cleaned, standardized `.zip` in Finder/Explorer, copies `SKILL.md` instructions to your clipboard, and walks through an interactive checklist (including the 4-step **Claude Web** checklist so you never hit *"unrecognized command"* errors).

---

## Supported AI Platforms

### Automatic 1-Click Local Install (Step 2)

| AI Platform | Target Directory | Trigger Command | Smart Handling |
| :--- | :--- | :--- | :--- |
| **Universal Shared Hub** *(Codex CLI, Gemini CLI, Cursor, VS Code / Copilot, Antigravity)* | `~/.agents/skills/<skill>/` | `$<skill>` (Codex) / `/<skill>` | Master single source of truth |
| **Hermes Agent** *(Nous Research)* | `~/.hermes/skills/<skill>/` | `/<skill>` | Auto-detects `external_dirs: [~/.agents/skills]` in `~/.hermes/config.yaml` to prevent duplicate shadow warnings |
| **Claude Code** *(CLI & VS Code)* | `~/.claude/skills/<skill>/` | `/<skill>` | Symlinked to master folder; shows `/reload-skills` tip |
| **Gemini CLI** | `~/.gemini/skills/<skill>/` | `/<skill>` | Symlinked to master folder; shows `/skills reload` tip |
| **Grok Build** *(xAI Local CLI)* | `~/.grok/skills/<skill>/` | `/<skill>` | Symlinked to master folder |
| **Cursor IDE** | `~/.cursor/skills/<skill>/` | `/<skill>` | Symlinked to master folder |
| **Windsurf** | `~/.codeium/windsurf/skills/<skill>/` | Auto-triggers | Optional checkbox |
| **Goose Agent** | `~/.config/goose/skills/<skill>/` | Auto-triggers | Optional checkbox |

### Guided Cloud Web App Assistant (Step 3)

Cloud web apps store skills on each provider's servers behind your account login, so no local app can upload silently without your session. Step 3 gives you **Show Ready-to-Upload ZIP**, **Show Unzipped Folder**, **Copy SKILL.md**, and direct links for:

| Cloud Web App | Command | Upload Path |
| :--- | :--- | :--- |
| **Claude (Web & Desktop Chat)** | `/<skill>` | Turn ON **Settings → Capabilities → Code execution and file creation**, then upload at `claude.ai/customize/skills` and open a **new chat** |
| **Gemini (Web & Mac App)** | `/<skill>` | **Settings → Skills → Upload** → open a **new chat** |
| **ChatGPT (Web & Desktop)** | `@<skill>` *(Skills)*<br>`/<skill>` *(Project)* | **Plugins → Skills → Upload** *(Business/Enterprise/Edu/Healthcare)*, or paste copied `SKILL.md` into a **Project** *(Plus/Pro/Free)* |
| **Grok.com (Web App)** | `/<skill>` *(Workspace)* | Paste copied `SKILL.md` into a **Grok Workspace** (or attach unzipped folder) |

---

## Supported Operating Systems

| OS | Launcher Included | Terminal Window? | Python Required? |
| :--- | :--- | :--- | :--- |
| **macOS 12+** *(Apple Silicon & Intel)* | Native **`AI Skill Installer.app`** with custom icon | **None** | Uses built-in/Homebrew Python 3 (prompts cleanly if missing) |
| **Windows 10 & 11** | Silent **`AI Skill Installer.vbs`** + PowerShell fallback | **None** | **Optional** — opens full browser UI if Python 3 is installed, or native Windows file-picker GUI via PowerShell if not |
| **Linux / WSL2** | `python3 app/installer_server.py` | Launches browser UI | Standard Python 3 (zero `pip install` needed) |

---

## Quick Start (Zero Terminal)

### macOS

1. Download **`Easy-AI-Skill-Installer-Mac.zip`** from the [Releases](../../releases) page (or clone this repo and open the `macos/` folder).
2. Double-click the `.zip` to extract it.
3. **Right-click (Control-click)** **`AI Skill Installer.app`** → click **Open** → click **Open** again *(first-time macOS Gatekeeper check for unsigned open-source apps; normal double-clicking works afterward)*.
4. Drag & drop any `SKILL.md` `.zip` onto the browser screen and click **Install Everywhere**.

### Windows

1. Download **`Easy-AI-Skill-Installer-Windows.zip`** from the [Releases](../../releases) page (or clone this repo and open the `windows/` folder).
2. Right-click the `.zip` → **Extract All...**
3. Double-click **`AI Skill Installer.vbs`** *(or drag a skill `.zip` directly onto `AI Skill Installer.vbs`)*.
4. Drag & drop any `SKILL.md` `.zip` onto the browser screen and click **Install Everywhere**.

### Linux / WSL2

```bash
git clone https://github.com/<YOUR-GITHUB-USERNAME>/Easy-AI-Skill-Installer.git
cd Easy-AI-Skill-Installer
python3 app/installer_server.py
```

*(You can also pass a specific ZIP file directly: `python3 app/installer_server.py path/to/my-skill.zip`.)*

---

## How It Works Under the Hood

- **Master + Symlink Sync:** Unpacks each skill once to `~/.agents/skills/<skill-name>/`, preserves executable permissions on `scripts/*.py` and `*.sh`, and creates lightweight symlinks in selected agent directories (automatically falling back to a clean copy on Windows machines without symlink privileges).
- **Automatic ZIP Hygiene:** Strips hidden `__MACOSX/`, `._*`, and `.DS_Store` files and exports a clean, standardized copy to `~/.agents/skills/.cloud-zips/<skill-name>.zip` for effortless cloud uploads.
- **1-Click Uninstall:** Every installed skill appears in the **Manage Skills** panel at the bottom with **Show ZIP**, **Copy Instructions**, and **Remove** (which cleanly removes the skill from all linked local agents at once).

---

## For Skill Creators: Pre-Load Your Own Skill

Want to ship **Easy AI Skill Installer** alongside your own skill so non-technical users can install it effortlessly?

- Pass your `.zip` path to `app/installer_server.py my-skill.zip`, **or**
- Use `scripts/build_releases.py` to generate fresh standalone Mac and Windows release archives after customizing:

```bash
python3 scripts/build_releases.py
```

---

## Security & Privacy

- **100% Localhost Only:** Binds strictly to `127.0.0.1` on an ephemeral local port, makes zero outbound network calls, collects zero telemetry, and exits cleanly when you click **Close Installer**.
- **Zero External Dependencies:** Written purely in Python 3's standard library + vanilla HTML/CSS/JS — easy to audit in minutes.
- **ZIP Slip Protection:** Rejects absolute paths and `..` directory traversal entries inside uploaded `.zip` archives before writing any bytes to disk.

---

## Repository Structure

```text
Easy-AI-Skill-Installer/
├── README.md
├── LICENSE                                  # MIT License
├── CONTRIBUTING.md
├── .gitignore
├── assets/
│   └── social-preview.png                   # 1280×640 GitHub Social Card
├── app/
│   └── installer_server.py                  # Core zero-dependency visual installer server
├── macos/
│   └── AI Skill Installer.app/              # Native macOS app bundle (Info.plist, launch, AppIcon.icns)
├── windows/
│   ├── AI Skill Installer.vbs               # Silent Windows double-click launcher
│   └── install_fallback.ps1                 # Zero-Python Windows PowerShell fallback GUI
├── scripts/
│   └── build_releases.py                    # Rebuilds Mac & Windows standalone release ZIPs
├── examples/
│   └── hello-skill.zip                      # Tiny sample SKILL.md ZIP for 10-second testing
└── releases/
    ├── Easy-AI-Skill-Installer-Mac.zip      # Ready-to-upload macOS release asset
    └── Easy-AI-Skill-Installer-Windows.zip  # Ready-to-upload Windows release asset
```

---

## Troubleshooting

- **macOS says `"AI Skill Installer.app" cannot be opened because the developer cannot be verified`:**
  Right-click (or Control-click) `AI Skill Installer.app` → **Open** → **Open**. If macOS Sequoia blocks it, go to **System Settings → Privacy & Security**, scroll down, and click **Open Anyway**.
- **Windows SmartScreen pops up on first launch:**
  Click **More info → Run anyway** (standard warning for unsigned open-source scripts).
- **Claude Web says `"/<skill> isn't installed in this session"`:**
  1. Confirm **Settings → Capabilities → Code execution and file creation** is **ON**.
  2. Upload `<skill>.zip` via **Step 3** at [claude.ai/customize/skills](https://claude.ai/customize/skills) (local `~/.claude/skills/` does not sync up to Claude Web/Desktop Chat).
  3. Open a **brand-new chat**.

---

## License

MIT License — free to use, modify, bundle, and distribute in personal and commercial projects. See [LICENSE](./LICENSE).
