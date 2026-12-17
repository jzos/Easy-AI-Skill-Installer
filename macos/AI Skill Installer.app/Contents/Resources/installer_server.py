#!/usr/bin/env python3
"""Easy AI Skill Installer v1.3 — Zero-Dependency Visual GUI for macOS, Windows & Linux.

Runs 100% locally on 127.0.0.1 with zero external Python packages (Python 3.9+).
- Drag & drop ANY agentskills.io SKILL.md .zip package (or pass a .zip path via CLI).
- Dedicated Skill Manager Windows for 5 AI Platforms:
    Claude, ChatGPT, Hermes AI, Gemini, and Grok
  Each window shows every skill installed for that platform and lets you cleanly
  Enable or Disable skills per platform without affecting any other platform.
- Google Antigravity IDE support: "Ignore on install" checkbox + Active Skills Manager.
- Guided 1-click upload helpers (Show ZIP, Show Folder, Copy SKILL.md) and interactive
  Claude checklist for cloud web apps.
"""

from __future__ import annotations

import base64
import io
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import threading
import urllib.parse
import webbrowser
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
PRELOAD_ZIP = None
STATE_FILE = Path.home() / ".easy-ai-skill-installer.json"

APP_ICON_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">\n  <defs>\n    <!-- App Tile Background -->\n    <linearGradient id="tileBg" x1="12%" y1="6%" x2="88%" y2="96%">\n      <stop offset="0%" stop-color="#21293a"/>\n      <stop offset="48%" stop-color="#131926"/>\n      <stop offset="100%" stop-color="#0a0e17"/>\n    </linearGradient>\n\n    <!-- Subtle Tile Rim Highlight -->\n    <linearGradient id="tileStroke" x1="15%" y1="0%" x2="85%" y2="100%">\n      <stop offset="0%" stop-color="#7489ab" stop-opacity="0.72"/>\n      <stop offset="45%" stop-color="#2a3548" stop-opacity="0.48"/>\n      <stop offset="100%" stop-color="#18e0a4" stop-opacity="0.38"/>\n    </linearGradient>\n\n    <!-- Silky Ambient Glow Behind Box -->\n    <radialGradient id="ambientGlow" cx="50%" cy="46%" r="48%">\n      <stop offset="0%" stop-color="#28f5bc" stop-opacity="0.46"/>\n      <stop offset="28%" stop-color="#15c4b8" stop-opacity="0.24"/>\n      <stop offset="58%" stop-color="#38bdf8" stop-opacity="0.09"/>\n      <stop offset="82%" stop-color="#6366f1" stop-opacity="0.03"/>\n      <stop offset="100%" stop-color="#0a0e17" stop-opacity="0"/>\n    </radialGradient>\n\n    <!-- Rising Magic Light Beam -->\n    <linearGradient id="magicBeam" x1="50%" y1="100%" x2="50%" y2="0%">\n      <stop offset="0%" stop-color="#76ffda" stop-opacity="0.86"/>\n      <stop offset="30%" stop-color="#26e8b4" stop-opacity="0.44"/>\n      <stop offset="65%" stop-color="#38bdf8" stop-opacity="0.14"/>\n      <stop offset="90%" stop-color="#818cf8" stop-opacity="0.03"/>\n      <stop offset="100%" stop-color="#818cf8" stop-opacity="0"/>\n    </linearGradient>\n\n    <!-- Box Interior Glow -->\n    <radialGradient id="boxCoreGlow" cx="50%" cy="56%" r="62%">\n      <stop offset="0%" stop-color="#e4fff7"/>\n      <stop offset="32%" stop-color="#48f7c6"/>\n      <stop offset="72%" stop-color="#0f857b"/>\n      <stop offset="100%" stop-color="#0d2533"/>\n    </radialGradient>\n\n    <!-- Soft Opening Mist -->\n    <radialGradient id="openingMist" cx="50%" cy="50%" r="50%">\n      <stop offset="0%" stop-color="#d4fff2" stop-opacity="0.72"/>\n      <stop offset="45%" stop-color="#42f7c4" stop-opacity="0.32"/>\n      <stop offset="78%" stop-color="#22e0b4" stop-opacity="0.08"/>\n      <stop offset="100%" stop-color="#22e0b4" stop-opacity="0"/>\n    </radialGradient>\n\n    <!-- Box Left Wall -->\n    <linearGradient id="boxLeft" x1="0%" y1="0%" x2="100%" y2="100%">\n      <stop offset="0%" stop-color="#313d56"/>\n      <stop offset="55%" stop-color="#1f283b"/>\n      <stop offset="100%" stop-color="#141b28"/>\n    </linearGradient>\n\n    <!-- Box Right Wall -->\n    <linearGradient id="boxRight" x1="0%" y1="0%" x2="100%" y2="100%">\n      <stop offset="0%" stop-color="#223c49"/>\n      <stop offset="50%" stop-color="#162936"/>\n      <stop offset="100%" stop-color="#0f1b26"/>\n    </linearGradient>\n\n    <!-- Box Flaps -->\n    <linearGradient id="flapBackLeft" x1="0%" y1="0%" x2="100%" y2="100%">\n      <stop offset="0%" stop-color="#525d82"/>\n      <stop offset="100%" stop-color="#252e44"/>\n    </linearGradient>\n    <linearGradient id="flapBackRight" x1="0%" y1="0%" x2="100%" y2="100%">\n      <stop offset="0%" stop-color="#476c80"/>\n      <stop offset="100%" stop-color="#1d3240"/>\n    </linearGradient>\n    <linearGradient id="flapFrontLeft" x1="0%" y1="0%" x2="100%" y2="100%">\n      <stop offset="0%" stop-color="#485778"/>\n      <stop offset="100%" stop-color="#242f46"/>\n    </linearGradient>\n    <linearGradient id="flapFrontRight" x1="0%" y1="0%" x2="100%" y2="100%">\n      <stop offset="0%" stop-color="#346b73"/>\n      <stop offset="100%" stop-color="#193440"/>\n    </linearGradient>\n\n    <!-- Mint Hero Cube Faces -->\n    <linearGradient id="cubeMintTop" x1="0%" y1="0%" x2="100%" y2="100%">\n      <stop offset="0%" stop-color="#d2fff2"/>\n      <stop offset="100%" stop-color="#3cf7c3"/>\n    </linearGradient>\n    <linearGradient id="cubeMintLeft" x1="0%" y1="0%" x2="100%" y2="100%">\n      <stop offset="0%" stop-color="#28dca9"/>\n      <stop offset="100%" stop-color="#0c786c"/>\n    </linearGradient>\n    <linearGradient id="cubeMintRight" x1="0%" y1="0%" x2="100%" y2="100%">\n      <stop offset="0%" stop-color="#1cb2a8"/>\n      <stop offset="100%" stop-color="#0a4e5c"/>\n    </linearGradient>\n\n    <!-- Cyan-Blue Cube Faces -->\n    <linearGradient id="cubeCyanTop" x1="0%" y1="0%" x2="100%" y2="100%">\n      <stop offset="0%" stop-color="#d4f6ff"/>\n      <stop offset="100%" stop-color="#38bdf8"/>\n    </linearGradient>\n    <linearGradient id="cubeCyanLeft" x1="0%" y1="0%" x2="100%" y2="100%">\n      <stop offset="0%" stop-color="#24a1e3"/>\n      <stop offset="100%" stop-color="#154d84"/>\n    </linearGradient>\n    <linearGradient id="cubeCyanRight" x1="0%" y1="0%" x2="100%" y2="100%">\n      <stop offset="0%" stop-color="#1d74b8"/>\n      <stop offset="100%" stop-color="#10325c"/>\n    </linearGradient>\n\n    <!-- Violet-Indigo Cube Faces -->\n    <linearGradient id="cubeVioletTop" x1="0%" y1="0%" x2="100%" y2="100%">\n      <stop offset="0%" stop-color="#e5dbff"/>\n      <stop offset="100%" stop-color="#8b7dff"/>\n    </linearGradient>\n    <linearGradient id="cubeVioletLeft" x1="0%" y1="0%" x2="100%" y2="100%">\n      <stop offset="0%" stop-color="#6e63e8"/>\n      <stop offset="100%" stop-color="#372f91"/>\n    </linearGradient>\n    <linearGradient id="cubeVioletRight" x1="0%" y1="0%" x2="100%" y2="100%">\n      <stop offset="0%" stop-color="#4e46b8"/>\n      <stop offset="100%" stop-color="#231f63"/>\n    </linearGradient>\n\n    <!-- Silky Cube Halos -->\n    <radialGradient id="haloMint" cx="50%" cy="50%" r="50%">\n      <stop offset="0%" stop-color="#4bffcc" stop-opacity="0.48"/>\n      <stop offset="35%" stop-color="#36ebb8" stop-opacity="0.22"/>\n      <stop offset="68%" stop-color="#22d4a8" stop-opacity="0.06"/>\n      <stop offset="100%" stop-color="#22d4a8" stop-opacity="0"/>\n    </radialGradient>\n    <radialGradient id="haloCyan" cx="50%" cy="50%" r="50%">\n      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.42"/>\n      <stop offset="38%" stop-color="#38bdf8" stop-opacity="0.18"/>\n      <stop offset="72%" stop-color="#38bdf8" stop-opacity="0.04"/>\n      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/>\n    </radialGradient>\n    <radialGradient id="haloViolet" cx="50%" cy="50%" r="50%">\n      <stop offset="0%" stop-color="#8b7dff" stop-opacity="0.42"/>\n      <stop offset="38%" stop-color="#8b7dff" stop-opacity="0.18"/>\n      <stop offset="72%" stop-color="#8b7dff" stop-opacity="0.04"/>\n      <stop offset="100%" stop-color="#8b7dff" stop-opacity="0"/>\n    </radialGradient>\n\n    <!-- Ground Shadow -->\n    <radialGradient id="floorShadow" cx="50%" cy="50%" r="50%">\n      <stop offset="0%" stop-color="#02050a" stop-opacity="0.86"/>\n      <stop offset="55%" stop-color="#02050a" stop-opacity="0.38"/>\n      <stop offset="100%" stop-color="#02050a" stop-opacity="0"/>\n    </radialGradient>\n\n    <!-- Download Badge Glow -->\n    <linearGradient id="dlMint" x1="0%" y1="0%" x2="0%" y2="100%">\n      <stop offset="0%" stop-color="#c4ffed"/>\n      <stop offset="100%" stop-color="#1be4ac"/>\n    </linearGradient>\n\n    <clipPath id="tileClip">\n      <rect x="64" y="64" width="896" height="896" rx="206" ry="206"/>\n    </clipPath>\n  </defs>\n\n  <!-- Base Rounded App Tile (macOS / Windows / Linux Safe Proportions) -->\n  <rect x="64" y="64" width="896" height="896" rx="206" ry="206" fill="url(#tileBg)"/>\n\n  <g clip-path="url(#tileClip)">\n    <!-- Ambient Inner Glow -->\n    <circle cx="512" cy="462" r="440" fill="url(#ambientGlow)"/>\n\n    <!-- Floor Shadow under Box -->\n    <ellipse cx="512" cy="846" rx="276" ry="62" fill="url(#floorShadow)"/>\n\n    <!-- Back Open Flaps -->\n    <polygon points="312,500 512,400 426,344 226,444"\n             fill="url(#flapBackLeft)" stroke="#8e9bc4" stroke-width="5" stroke-linejoin="round"/>\n    <polygon points="512,400 712,500 798,444 598,344"\n             fill="url(#flapBackRight)" stroke="#6eddc8" stroke-width="5" stroke-linejoin="round"/>\n\n    <!-- Box Interior Glowing Well -->\n    <polygon points="512,400 712,500 512,600 312,500" fill="url(#boxCoreGlow)"/>\n\n    <!-- Magical Light Beam Rising Out of Box -->\n    <polygon points="312,500 712,500 824,166 200,166" fill="url(#magicBeam)"/>\n    <ellipse cx="512" cy="496" rx="240" ry="96" fill="url(#openingMist)"/>\n\n    <!-- Floating Skill Cubes -->\n    <!-- Cube 1: Left Cyan-Blue -->\n    <circle cx="358" cy="340" r="126" fill="url(#haloCyan)"/>\n    <g transform="translate(358, 340)">\n      <polygon points="0,-54 47,-27 0,0 -47,-27" fill="url(#cubeCyanTop)" stroke="#e0f7ff" stroke-width="3.5" stroke-linejoin="round"/>\n      <polygon points="-47,-27 0,0 0,54 -47,27" fill="url(#cubeCyanLeft)" stroke="#7bd8ff" stroke-width="3" stroke-linejoin="round"/>\n      <polygon points="47,-27 0,0 0,54 47,27" fill="url(#cubeCyanRight)" stroke="#4cb8f0" stroke-width="3" stroke-linejoin="round"/>\n      <circle cx="0" cy="-27" r="7.5" fill="#ffffff" opacity="0.9"/>\n    </g>\n\n    <!-- Cube 2: Right Violet-Indigo -->\n    <circle cx="668" cy="356" r="124" fill="url(#haloViolet)"/>\n    <g transform="translate(668, 356)">\n      <polygon points="0,-52 45,-26 0,0 -45,-26" fill="url(#cubeVioletTop)" stroke="#f0e8ff" stroke-width="3.5" stroke-linejoin="round"/>\n      <polygon points="-45,-26 0,0 0,52 -45,26" fill="url(#cubeVioletLeft)" stroke="#a79cff" stroke-width="3" stroke-linejoin="round"/>\n      <polygon points="45,-26 0,0 0,52 45,26" fill="url(#cubeVioletRight)" stroke="#7c70e8" stroke-width="3" stroke-linejoin="round"/>\n      <polygon points="0,-36 10,-26 0,-16 -10,-26" fill="#ffffff" opacity="0.88"/>\n    </g>\n\n    <!-- Cube 3: Top-Center Hero Mint -->\n    <circle cx="512" cy="242" r="158" fill="url(#haloMint)"/>\n    <g transform="translate(512, 242)">\n      <polygon points="0,-66 58,-33 0,0 -58,-33" fill="url(#cubeMintTop)" stroke="#ecfff9" stroke-width="4" stroke-linejoin="round"/>\n      <polygon points="-58,-33 0,0 0,66 -58,33" fill="url(#cubeMintLeft)" stroke="#7dffd9" stroke-width="3.5" stroke-linejoin="round"/>\n      <polygon points="58,-33 0,0 0,66 58,33" fill="url(#cubeMintRight)" stroke="#43e8bc" stroke-width="3.5" stroke-linejoin="round"/>\n      <polyline points="-38,-4 -20,6 -20,26" fill="none" stroke="#c8fff0" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" opacity="0.88"/>\n      <circle cx="-20" cy="28" r="4.5" fill="#eafffa"/>\n      <polyline points="38,-4 20,6 20,26" fill="none" stroke="#8effdf" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" opacity="0.78"/>\n      <circle cx="20" cy="28" r="4.5" fill="#c8fff0"/>\n    </g>\n\n    <!-- Cube 4: Emerging Center-Lower -->\n    <circle cx="512" cy="442" r="144" fill="url(#haloMint)"/>\n    <g transform="translate(512, 442)">\n      <polygon points="0,-58 51,-29 0,0 -51,-29" fill="url(#cubeMintTop)" stroke="#f2fffb" stroke-width="4" stroke-linejoin="round"/>\n      <polygon points="-51,-29 0,0 0,58 -51,29" fill="url(#cubeMintLeft)" stroke="#8affde" stroke-width="3.5" stroke-linejoin="round"/>\n      <polygon points="51,-29 0,0 0,58 51,29" fill="url(#cubeMintRight)" stroke="#48efc2" stroke-width="3.5" stroke-linejoin="round"/>\n      <polygon points="0,-46 34,-27 0,-12 -34,-27" fill="#ffffff" opacity="0.34"/>\n    </g>\n\n    <!-- Open Box Front Walls -->\n    <polygon points="312,500 512,600 512,848 312,748"\n             fill="url(#boxLeft)" stroke="#5b6d8f" stroke-width="5.5" stroke-linejoin="round"/>\n\n    <polygon points="512,600 712,500 712,748 512,848"\n             fill="url(#boxRight)" stroke="#3be8b8" stroke-width="5.5" stroke-linejoin="round"/>\n\n    <!-- Shipping Label & Barcode Accent on Front-Left Wall -->\n    <g opacity="0.86">\n      <polygon points="344,694 384,714 384,752 344,732" fill="#4c5382" stroke="#8892f5" stroke-width="2.8" stroke-linejoin="round"/>\n      <line x1="400" y1="724" x2="444" y2="746" stroke="#8194bc" stroke-width="6.5" stroke-linecap="round"/>\n      <line x1="400" y1="744" x2="432" y2="760" stroke="#5f7094" stroke-width="5.5" stroke-linecap="round"/>\n      <line x1="400" y1="763" x2="452" y2="789" stroke="#4a597a" stroke-width="5" stroke-linecap="round"/>\n    </g>\n\n    <!-- Glowing Mint Download Tray Badge on Front-Right Wall (clean clearance below flap) -->\n    <g transform="translate(618, 728) skewY(-26.565) scale(0.92)">\n      <rect x="-46" y="-46" width="92" height="92" rx="20" fill="#0c282a" stroke="#3af7c2" stroke-width="5.5"/>\n      <line x1="0" y1="-24" x2="0" y2="10" stroke="url(#dlMint)" stroke-width="10" stroke-linecap="round"/>\n      <polyline points="-16,-4 0,13 16,-4" fill="none" stroke="url(#dlMint)" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>\n      <path d="M -23,15 L -23,24 C -23,28 -20,30 -16,30 L 16,30 C 20,30 23,28 23,24 L 23,15"\n            fill="none" stroke="url(#dlMint)" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>\n    </g>\n\n    <!-- Front Open Flaps -->\n    <polygon points="312,500 512,600 428,652 228,552"\n             fill="url(#flapFrontLeft)" stroke="#92a5d1" stroke-width="5.5" stroke-linejoin="round"/>\n    <polygon points="512,600 712,500 796,552 596,652"\n             fill="url(#flapFrontRight)" stroke="#55f7c8" stroke-width="5.5" stroke-linejoin="round"/>\n\n    <!-- Center Bright Seam Highlight -->\n    <line x1="512" y1="600" x2="512" y2="846" stroke="#7effde" stroke-width="4.5" stroke-linecap="round" opacity="0.78"/>\n\n    <!-- Magic Sparkles & Mini Lightning Bolt -->\n    <polygon points="660,186 618,238 647,238 632,282 680,224 651,224"\n             fill="#7effda" stroke="#eafffa" stroke-width="3" stroke-linejoin="round"/>\n\n    <path d="M 322,206 Q 322,230 298,230 Q 322,230 322,254 Q 322,230 346,230 Q 322,230 322,206 Z" fill="#a2ffe6"/>\n    <path d="M 270,310 Q 270,324 256,324 Q 270,324 270,338 Q 270,324 284,324 Q 270,324 270,310 Z" fill="#7dd3fc"/>\n    <path d="M 424,166 Q 424,178 412,178 Q 424,178 424,190 Q 424,178 436,178 Q 424,178 424,166 Z" fill="#eafffa"/>\n    <path d="M 756,278 Q 756,296 738,296 Q 756,296 756,314 Q 756,296 774,296 Q 756,296 756,278 Z" fill="#a8ffea"/>\n\n    <circle cx="290" cy="394" r="6" fill="#6efad2" opacity="0.9"/>\n    <circle cx="738" cy="406" r="6.5" fill="#9b8cff" opacity="0.9"/>\n    <circle cx="598" cy="168" r="5.5" fill="#7dd3fc" opacity="0.9"/>\n    <circle cx="434" cy="388" r="5" fill="#eafffa" opacity="0.88"/>\n    <circle cx="590" cy="382" r="5" fill="#9effe4" opacity="0.88"/>\n  </g>\n\n  <!-- Crisp Outer Tile Bevel Stroke -->\n  <rect x="64" y="64" width="896" height="896" rx="206" ry="206"\n        fill="none" stroke="url(#tileStroke)" stroke-width="8"/>\n</svg>\n'



def find_sample_zip() -> Path | None:
    candidates = [
        APP_DIR.parent / "examples" / "hello-skill.zip",
        APP_DIR.parent.parent / "examples" / "hello-skill.zip",
        APP_DIR.parent.parent.parent / "examples" / "hello-skill.zip",
    ]
    for c in candidates:
        if c.exists():
            return c
    return None


def get_home() -> Path:
    return Path(os.environ.get("SKILL_INSTALLER_HOME") or Path.home()).expanduser().resolve()


def get_platforms(home: Path):
    ag_detected = (
        (home / ".gemini" / "antigravity").exists()
        or (home / ".gemini" / "config").exists()
        or (home / ".gemini" / "antigravity-cli").exists()
    )
    codex_detected = (home / ".codex").exists() or (home / ".agents").exists()
    return [
        {
            "id": "agents",
            "name": "Universal Shared Hub (ChatGPT/Codex CLI, Gemini CLI, Cursor, Copilot)",
            "short": "Universal Hub (~/.agents)",
            "detect_dir": home / ".agents",
            "detected_override": codex_detected,
            "skills_dir": home / ".agents" / "skills",
            "master": True,
            "default_checked": True,
            "invoke": "$skill-name (Codex) / /skill-name",
            "reload_hint": "Restart CLI or IDE if already open",
        },
        {
            "id": "hermes",
            "name": "Hermes AI (Nous Research)",
            "short": "Hermes AI",
            "detect_dir": home / ".hermes",
            "detected_override": None,
            "skills_dir": home / ".hermes" / "skills",
            "master": False,
            "default_checked": True,
            "invoke": "/skill-name",
            "reload_hint": "Run /reset in an open chat, or start a new session",
        },
        {
            "id": "claude",
            "name": "Claude (Claude Code CLI / VS Code)",
            "short": "Claude",
            "detect_dir": home / ".claude",
            "detected_override": None,
            "skills_dir": home / ".claude" / "skills",
            "master": False,
            "default_checked": True,
            "invoke": "/skill-name",
            "reload_hint": "Run /reload-skills in an open session, or start a new one",
        },
        {
            "id": "antigravity",
            "name": "Google Antigravity IDE (~/.gemini/config/skills)",
            "short": "Google Antigravity IDE",
            "detect_dir": home / ".gemini" / "antigravity",
            "detected_override": ag_detected,
            "skills_dir": home / ".gemini" / "config" / "skills",
            "master": False,
            "default_checked": True,
            "invoke": "/skill-name",
            "reload_hint": "Restart Antigravity IDE or run /skills reload",
        },
        {
            "id": "gemini",
            "name": "Gemini (Gemini CLI — ~/.gemini/skills)",
            "short": "Gemini",
            "detect_dir": home / ".gemini",
            "detected_override": None,
            "skills_dir": home / ".gemini" / "skills",
            "master": False,
            "default_checked": True,
            "invoke": "/skill-name",
            "reload_hint": "Run /skills reload in an open chat",
        },
        {
            "id": "grok",
            "name": "Grok (Grok Build Local CLI)",
            "short": "Grok",
            "detect_dir": home / ".grok",
            "detected_override": None,
            "skills_dir": home / ".grok" / "skills",
            "master": False,
            "default_checked": True,
            "invoke": "/skill-name",
            "reload_hint": "Start a new Grok Build session",
        },
        {
            "id": "cursor",
            "name": "Cursor IDE",
            "short": "Cursor",
            "detect_dir": home / ".cursor",
            "detected_override": None,
            "skills_dir": home / ".cursor" / "skills",
            "master": False,
            "default_checked": True,
            "invoke": "/skill-name",
            "reload_hint": "Works in new or existing agent chats",
        },
        {
            "id": "windsurf",
            "name": "Windsurf",
            "short": "Windsurf",
            "detect_dir": home / ".codeium",
            "detected_override": None,
            "skills_dir": home / ".codeium" / "windsurf" / "skills",
            "master": False,
            "default_checked": False,
            "invoke": "Auto-triggers",
            "reload_hint": "Reload window if already open",
        },
        {
            "id": "goose",
            "name": "Goose Agent",
            "short": "Goose",
            "detect_dir": home / ".config" / "goose",
            "detected_override": None,
            "skills_dir": home / ".config" / "goose" / "skills",
            "master": False,
            "default_checked": False,
            "invoke": "Auto-triggers",
            "reload_hint": "Start a new session",
        },
    ]


CLOUD_APPS = [
    {
        "id": "claude-web",
        "name": "Claude (Web & Desktop Chat)",
        "badge_template": "Command: /{skill}",
        "url": "https://claude.ai/customize/skills",
        "button_label": "Open Claude Skills ↗",
        "reveal": "zip",
        "highlight_box": "Prevents 'unrecognized command' errors: local ~/.claude/skills does NOT sync up to Claude Web/Desktop Chat. Complete these 4 checks once:",
        "steps": [
            "Open Settings -> Capabilities and turn ON 'Code execution and file creation' (also labeled 'Create and edit files').",
            "Click 'Open Claude Skills' below -> '+' -> 'Create skill' -> 'Upload a skill' -> drop the highlighted {skill}.zip.",
            "Confirm the '{skill}' toggle switch is turned ON.",
            "Open a NEW chat (older chats won't see newly uploaded skills), type /{skill}, pick it from the menu, and press Enter.",
        ],
    },
    {
        "id": "gemini-web",
        "name": "Gemini (Web & Mac App)",
        "badge_template": "Command: /{skill}",
        "url": "https://gemini.google.com",
        "button_label": "Open Gemini ↗",
        "reveal": "zip",
        "highlight_box": "",
        "steps": [
            "Open Gemini -> Settings -> Skills -> Upload.",
            "Select the highlighted {skill}.zip (or the unzipped folder).",
            "Open a new chat and type /{skill} (verify it pops up in the menu).",
        ],
    },
    {
        "id": "chatgpt-web",
        "name": "ChatGPT (Web & Desktop)",
        "badge_template": "Command: @{skill}",
        "url": "https://chatgpt.com",
        "button_label": "Open ChatGPT ↗",
        "reveal": "zip",
        "highlight_box": "ChatGPT Web triggers Skills with @{skill} (not /{skill}). Native Skills upload is on Business, Enterprise, Edu & Healthcare plans.",
        "steps": [
            "On eligible plans: Plugins (sidebar) -> Skills -> Create -> Upload from your computer -> pick {skill}.zip, wait for scan, then type @{skill} in a new chat.",
            "On Plus / Pro / Free plans: click 'Copy Instructions' above and paste into a ChatGPT Project's Instructions.",
        ],
    },
    {
        "id": "grok-web",
        "name": "Grok.com (Web App)",
        "badge_template": "Workspace / Chat",
        "url": "https://grok.com",
        "button_label": "Open Grok ↗",
        "reveal": "folder",
        "highlight_box": "Local Grok Build CLI is installed automatically in Step 2. For Grok.com web, attach or paste inside a Workspace:",
        "steps": [
            "Open Grok.com and open or create a Workspace (Project).",
            "Click 'Copy Instructions' above and paste into Workspace Instructions (or click 'Show Folder' to attach SKILL.md + references).",
            "Run /{skill} inside any chat in that Workspace.",
        ],
    },
]


# ---------------------------------------------------------------------------
# Generic Parsing, Stash & Path Safety Helpers
# ---------------------------------------------------------------------------

def parse_frontmatter(md_text: str):
    match = re.match(r"^\s*---\s*\r?\n(.*?)\r?\n---", md_text, re.DOTALL)
    if not match:
        return {}
    block = match.group(1)
    result = {}
    for line in block.splitlines():
        if ":" in line and not line.startswith(" ") and not line.startswith("\t"):
            k, v = line.split(":", 1)
            result[k.strip()] = v.strip().strip('"').strip("'")
    return result


def validate_skill_folder_name(skill_name: str) -> str:
    clean = (skill_name or "").strip()
    if not clean or "/" in clean or "\\" in clean or clean in (".", "..") or ".." in clean:
        raise ValueError(f"Invalid skill name: {skill_name!r}")
    return clean


def is_same_resolved_dir(a: Path, b: Path) -> bool:
    try:
        return a.exists() and b.exists() and a.resolve() == b.resolve()
    except OSError:
        return False


def read_json_file(path: Path, default):
    if not path.exists():
        return default
    raw = path.read_text(encoding="utf-8", errors="replace").strip()
    if not raw:
        return default
    return json.loads(raw)


def write_json_file(path: Path, data) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return path


def read_skill_md_meta(skill_dir: Path) -> tuple[str, str]:
    md = skill_dir / "SKILL.md"
    if not md.exists():
        return skill_dir.name, ""
    text = md.read_text(encoding="utf-8", errors="ignore")
    fm = parse_frontmatter(text)
    return fm.get("name") or skill_dir.name, fm.get("description", "")


def safe_delete_stashed_entry(entry: dict) -> None:
    """Safely delete a stashed directory entry without ever touching empty/relative paths."""
    raw_sp = entry.get("stash_path")
    if entry.get("kind") == "dir" and isinstance(raw_sp, str) and raw_sp.strip():
        sp = Path(raw_sp).resolve()
        if sp.exists() and sp.is_dir():
            shutil.rmtree(sp)


def stash_item_safely(item: Path, stash_root: Path, bucket: str, skill_name: str, source_label: str) -> dict | None:
    """Pause a symlink or directory by moving/recording it into stash_root."""
    if not (item.exists() or item.is_symlink()):
        return None
    if item.is_symlink():
        target = os.readlink(item)
        item.unlink()
        return {
            "kind": "symlink",
            "bucket": bucket,
            "source_label": source_label,
            "original_path": str(item),
            "target": target,
        }
    if item.is_dir():
        stash_dst = (stash_root / bucket / skill_name).resolve()
        stash_dst.parent.mkdir(parents=True, exist_ok=True)
        if stash_dst.exists():
            shutil.rmtree(stash_dst)
        shutil.move(str(item), str(stash_dst))
        return {
            "kind": "dir",
            "bucket": bucket,
            "source_label": source_label,
            "original_path": str(item),
            "stash_path": str(stash_dst),
        }
    return None


def restore_stashed_entries(entries: list[dict]) -> list[str]:
    actions = []
    for entry in entries:
        orig = Path(entry["original_path"])
        orig.parent.mkdir(parents=True, exist_ok=True)
        if orig.exists() or orig.is_symlink():
            continue
        kind = entry.get("kind")
        if kind == "symlink":
            target = entry.get("target", "")
            if target:
                try:
                    os.symlink(target, orig, target_is_directory=True)
                    actions.append(f"Restored symlink in {entry.get('source_label', orig.parent)}")
                except OSError:
                    tp = Path(target)
                    if tp.exists() and tp.is_dir():
                        shutil.copytree(tp, orig)
                        actions.append(f"Restored copy in {entry.get('source_label', orig.parent)}")
        elif kind == "dir":
            raw_sp = entry.get("stash_path")
            if isinstance(raw_sp, str) and raw_sp.strip():
                sp = Path(raw_sp)
                if sp.exists():
                    shutil.move(str(sp), str(orig))
                    actions.append(f"Restored folder in {entry.get('source_label', orig.parent)}")
    return actions


# ---------------------------------------------------------------------------
# Per-Platform Config Parsers/Writers (Zero External Dependencies!)
# ---------------------------------------------------------------------------

# --- 1. Codex / ChatGPT (~/.codex/config.toml) ---
CODEX_BLOCK_BEGIN = "# BEGIN EASY-AI-SKILL-INSTALLER DISABLED SKILLS"
CODEX_BLOCK_END = "# END EASY-AI-SKILL-INSTALLER DISABLED SKILLS"


def read_codex_disabled_skills(home: Path) -> set[str]:
    cfg = home / ".codex" / "config.toml"
    if not cfg.exists():
        return set()
    text = cfg.read_text(encoding="utf-8", errors="ignore")
    disabled = set()
    blocks = re.split(r"(?m)^\s*\[\[skills\.config\]\]\s*$", text)
    for blk in blocks[1:]:
        sub = re.split(r"(?m)^\s*\[", blk, maxsplit=1)[0]
        if re.search(r"(?m)^\s*enabled\s*=\s*false\b", sub):
            m_name = re.search(r'(?m)^\s*name\s*=\s*"([^"]+)"', sub)
            if m_name:
                disabled.add(m_name.group(1).strip())
            else:
                m_path = re.search(r'(?m)^\s*path\s*=\s*"([^"]+)"', sub)
                if m_path:
                    disabled.add(Path(m_path.group(1)).name)
    return disabled


def write_codex_disabled_skills(home: Path, disabled_names: list[str]) -> Path:
    cfg = home / ".codex" / "config.toml"
    cfg.parent.mkdir(parents=True, exist_ok=True)
    existing = cfg.read_text(encoding="utf-8", errors="ignore") if cfg.exists() else ""

    pattern = re.compile(
        re.escape(CODEX_BLOCK_BEGIN) + r".*?" + re.escape(CODEX_BLOCK_END) + r"\r?\n?",
        re.DOTALL,
    )
    cleaned = re.sub(pattern, "", existing).rstrip()

    clean_names = sorted(set(x for x in disabled_names if x))
    if clean_names:
        lines = [CODEX_BLOCK_BEGIN]
        for sname in clean_names:
            lines.append("[[skills.config]]")
            lines.append(f'name = "{sname}"')
            lines.append("enabled = false")
            lines.append("")
        lines.append(CODEX_BLOCK_END)
        managed = "\n".join(lines) + "\n"
        new_text = (cleaned + "\n\n" + managed) if cleaned else managed
    else:
        new_text = (cleaned + "\n") if cleaned else ""

    cfg.write_text(new_text, encoding="utf-8")
    return cfg


# --- 2. Hermes AI (~/.hermes/config.yaml -> skills.disabled) ---
def read_hermes_disabled_skills(home: Path) -> list[str]:
    cfg = home / ".hermes" / "config.yaml"
    if not cfg.exists():
        return []
    lines = cfg.read_text(encoding="utf-8", errors="ignore").splitlines()
    in_skills = False
    in_disabled = False
    disabled_indent = 0
    found = []

    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))

        if indent == 0:
            in_skills = bool(re.match(r"^skills\s*:", stripped))
            in_disabled = False
            continue

        if not in_skills:
            continue

        if in_disabled:
            if indent <= disabled_indent and not stripped.startswith("-"):
                in_disabled = False
            elif stripped.startswith("-"):
                val = stripped[1:].strip().split("#", 1)[0].strip().strip('"').strip("'")
                if val:
                    found.append(val)
                continue

        m_dis = re.match(r"^disabled\s*:\s*(.*)$", stripped)
        if m_dis:
            rest = m_dis.group(1).split("#", 1)[0].strip()
            if rest.startswith("[") and rest.endswith("]"):
                inner = rest[1:-1].strip()
                if inner:
                    for part in inner.split(","):
                        v = part.strip().strip('"').strip("'")
                        if v:
                            found.append(v)
                in_disabled = False
            else:
                in_disabled = True
                disabled_indent = indent

    return sorted(set(found))


def write_hermes_disabled_skills(home: Path, disabled_names: list[str]) -> Path:
    cfg = home / ".hermes" / "config.yaml"
    cfg.parent.mkdir(parents=True, exist_ok=True)
    clean_names = sorted(set(x for x in disabled_names if x))

    if not cfg.exists():
        if not clean_names:
            return cfg
        block = "skills:\n  disabled:\n" + "".join(f"    - {n}\n" for n in clean_names)
        cfg.write_text(block, encoding="utf-8")
        return cfg

    orig_lines = cfg.read_text(encoding="utf-8", errors="ignore").splitlines()

    skills_start = None
    skills_end = len(orig_lines)
    for idx, line in enumerate(orig_lines):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        if indent == 0:
            if skills_start is None and re.match(r"^skills\s*:", stripped):
                skills_start = idx
            elif skills_start is not None:
                skills_end = idx
                break

    def build_disabled_lines(key_indent: int) -> list[str]:
        pad = " " * key_indent
        if not clean_names:
            return [f"{pad}disabled: []"]
        out = [f"{pad}disabled:"]
        for n in clean_names:
            out.append(f"{pad}  - {n}")
        return out

    if skills_start is None:
        if not clean_names:
            return cfg
        new_lines = list(orig_lines)
        if new_lines and new_lines[-1].strip():
            new_lines.append("")
        new_lines.append("skills:")
        new_lines.extend(build_disabled_lines(2))
        cfg.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
        return cfg

    child_indent = 2
    dis_start = None
    dis_end = None
    dis_indent = 2

    for idx in range(skills_start + 1, skills_end):
        line = orig_lines[idx]
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        if child_indent == 2 and indent > 0 and dis_start is None:
            child_indent = indent

        if dis_start is not None:
            if indent <= dis_indent and not stripped.startswith("-"):
                dis_end = idx
                break
            continue

        if re.match(r"^disabled\s*:", stripped):
            dis_start = idx
            dis_indent = indent
            rest = stripped.split(":", 1)[1].split("#", 1)[0].strip()
            if rest.startswith("[") and rest.endswith("]"):
                dis_end = idx + 1
                break

    if dis_start is not None and dis_end is None:
        dis_end = skills_end

    if dis_start is not None:
        replacement = build_disabled_lines(dis_indent)
        new_lines = orig_lines[:dis_start] + replacement + orig_lines[dis_end:]
    else:
        insert_at = skills_end
        while insert_at > skills_start + 1 and not orig_lines[insert_at - 1].strip():
            insert_at -= 1
        replacement = build_disabled_lines(child_indent)
        new_lines = orig_lines[:insert_at] + replacement + orig_lines[insert_at:]

    cfg.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    return cfg


# --- 3. Gemini CLI (~/.gemini/settings.json -> skills.disabled) ---
def read_gemini_settings(home: Path) -> dict:
    p = home / ".gemini" / "settings.json"
    if not p.exists():
        return {}
    data = read_json_file(p, {})
    if not isinstance(data, dict):
        raise ValueError("~/.gemini/settings.json must be a JSON object.")
    return data


def read_gemini_disabled_skills(home: Path) -> list[str]:
    try:
        data = read_gemini_settings(home)
    except Exception:
        return []
    skills_obj = data.get("skills")
    if isinstance(skills_obj, dict) and isinstance(skills_obj.get("disabled"), list):
        return sorted(set(x for x in skills_obj["disabled"] if isinstance(x, str)))
    return []


def write_gemini_disabled_skills(home: Path, disabled_names: list[str]) -> Path:
    p = home / ".gemini" / "settings.json"
    data = read_gemini_settings(home)
    skills_obj = data.get("skills")
    if not isinstance(skills_obj, dict):
        skills_obj = {}
    clean_names = sorted(set(x for x in disabled_names if x))
    if clean_names:
        skills_obj["disabled"] = clean_names
        data["skills"] = skills_obj
    else:
        skills_obj.pop("disabled", None)
        if skills_obj:
            data["skills"] = skills_obj
        else:
            data.pop("skills", None)
    return write_json_file(p, data)


# --- 4. Grok (~/.grok/skills-disabled.json) ---
def read_grok_disabled_skills(home: Path) -> list[str]:
    p = home / ".grok" / "skills-disabled.json"
    try:
        data = read_json_file(p, {})
        if isinstance(data, dict) and isinstance(data.get("disabled"), list):
            return sorted(set(x for x in data["disabled"] if isinstance(x, str)))
    except Exception:
        pass
    return []


def write_grok_disabled_skills(home: Path, disabled_names: list[str]) -> Path:
    p = home / ".grok" / "skills-disabled.json"
    clean_names = sorted(set(x for x in disabled_names if x))
    return write_json_file(p, {"disabled": clean_names})


# ---------------------------------------------------------------------------
# 5 Dedicated AI Platform Windows — Scan & Enable/Disable Engine
# ---------------------------------------------------------------------------

PLATFORM_WINDOWS_META = [
    {
        "id": "claude",
        "name": "Claude",
        "accent": "#f97316",
        "subtitle": "Claude Code (~/.claude/skills)",
        "trigger_prefix": "/",
        "reload_hint": "Run /reload-skills in an open Claude Code session, or start a new one.",
        "cloud_note": "Manages local Claude Code skills. Toggle Claude.ai web skills at claude.ai/customize/skills.",
    },
    {
        "id": "chatgpt",
        "name": "ChatGPT",
        "accent": "#10b981",
        "subtitle": "Codex & Local Hub (~/.codex + ~/.agents/skills)",
        "trigger_prefix": "$",
        "reload_hint": "Restart Codex CLI / IDE extension so ~/.codex/config.toml reloads.",
        "cloud_note": "Manages local ChatGPT/Codex skills via ~/.codex/config.toml. Manage ChatGPT Web skills in Plugins -> Skills.",
    },
    {
        "id": "hermes",
        "name": "Hermes AI",
        "accent": "#a855f7",
        "subtitle": "Hermes Agent (~/.hermes/skills & config.yaml)",
        "trigger_prefix": "/",
        "reload_hint": "Run /reset in an open Hermes chat (or restart Hermes Desktop).",
        "cloud_note": "Writes skills.disabled in ~/.hermes/config.yaml and pauses direct ~/.hermes/skills entries.",
    },
    {
        "id": "gemini",
        "name": "Gemini",
        "accent": "#38bdf8",
        "subtitle": "Gemini CLI (~/.gemini/skills & settings.json)",
        "trigger_prefix": "/",
        "reload_hint": "Run /skills reload (or restart Gemini CLI) to apply ~/.gemini/settings.json.",
        "cloud_note": "Updates skills.disabled in ~/.gemini/settings.json. Use Antigravity Manager below for Antigravity IDE.",
    },
    {
        "id": "grok",
        "name": "Grok",
        "accent": "#e2e8f0",
        "subtitle": "Grok Build (~/.grok/skills)",
        "trigger_prefix": "/",
        "reload_hint": "Start a new Grok Build session to apply changes.",
        "cloud_note": "Manages local Grok Build CLI skills. For Grok.com web, manage skills inside your Grok Workspace.",
    },
]


def get_platform_stash_paths(home: Path, plat_id: str) -> tuple[Path, Path]:
    base_map = {
        "claude": home / ".claude" / ".disabled-skills",
        "chatgpt": home / ".codex" / ".disabled-skills",
        "hermes": home / ".hermes" / ".disabled-skills",
        "gemini": home / ".gemini" / ".disabled-skills",
        "grok": home / ".grok" / ".disabled-skills",
    }
    root = base_map[plat_id]
    return root, root / "manifest.json"


def _iter_hermes_direct_skills(hermes_skills_dir: Path):
    if not hermes_skills_dir.exists() or not hermes_skills_dir.is_dir():
        return
    for child in sorted(hermes_skills_dir.iterdir()):
        if child.name.startswith(".") or not child.is_dir():
            continue
        if (child / "SKILL.md").exists():
            yield child.name, child, "~/.hermes/skills"
        else:
            for sub in sorted(child.iterdir()):
                if sub.name.startswith(".") or not sub.is_dir():
                    continue
                if (sub / "SKILL.md").exists():
                    yield sub.name, sub, f"~/.hermes/skills/{child.name}"


def scan_single_platform_window(home: Path, plat_id: str) -> dict:
    meta = [m for m in PLATFORM_WINDOWS_META if m["id"] == plat_id][0]
    agents_skills = home / ".agents" / "skills"
    stash_root, stash_manifest_path = get_platform_stash_paths(home, plat_id)
    stash = read_json_file(stash_manifest_path, {}) if stash_manifest_path.exists() else {}
    if not isinstance(stash, dict):
        stash = {}

    skills_map: dict[str, dict] = {}

    def ensure_rec(name: str):
        if name not in skills_map:
            skills_map[name] = {
                "name": name,
                "display_name": name,
                "description": "",
                "sources": [],
                "stashed_sources": [],
                "config_disabled": False,
                "direct_active": False,
                "shared_active": False,
                "cloud_synced": False,
                "trigger": f"{meta['trigger_prefix']}{name}",
            }
        return skills_map[name]

    def ingest_dir(directory: Path, label: str, is_shared: bool = False, cloud_synced: bool = False):
        if not directory.exists() or not directory.is_dir():
            return
        for child in sorted(directory.iterdir()):
            if child.name.startswith(".") or not child.is_dir():
                continue
            if not (child / "SKILL.md").exists():
                continue
            rec = ensure_rec(child.name)
            if label not in rec["sources"]:
                rec["sources"].append(label)
            if is_shared:
                rec["shared_active"] = True
            else:
                rec["direct_active"] = True
            if cloud_synced:
                rec["cloud_synced"] = True
            if not rec["description"]:
                dname, desc = read_skill_md_meta(child)
                rec["display_name"] = dname
                rec["description"] = desc

    detected = False
    config_path = ""
    primary_dir = ""

    if plat_id == "claude":
        c_dir = home / ".claude" / "skills"
        detected = (home / ".claude").exists()
        primary_dir = str(c_dir)
        config_path = str(c_dir)
        ingest_dir(c_dir, "~/.claude/skills", is_shared=False)
        ingest_dir(c_dir / "synced", "~/.claude/skills/synced (Claude.ai)", is_shared=False, cloud_synced=True)

    elif plat_id == "chatgpt":
        codex_dir = home / ".codex" / "skills"
        detected = (home / ".codex").exists() or agents_skills.exists()
        primary_dir = str(agents_skills)
        config_path = str(home / ".codex" / "config.toml")
        ingest_dir(codex_dir, "~/.codex/skills", is_shared=False)
        ingest_dir(agents_skills, "~/.agents/skills", is_shared=True)
        for dname in read_codex_disabled_skills(home):
            rec = ensure_rec(dname)
            rec["config_disabled"] = True

    elif plat_id == "hermes":
        h_dir = home / ".hermes" / "skills"
        detected = (home / ".hermes").exists()
        primary_dir = str(h_dir)
        config_path = str(home / ".hermes" / "config.yaml")
        for sname, spath, lbl in _iter_hermes_direct_skills(h_dir):
            rec = ensure_rec(sname)
            if lbl not in rec["sources"]:
                rec["sources"].append(lbl)
            rec["direct_active"] = True
            if not rec["description"]:
                dname, desc = read_skill_md_meta(spath)
                rec["display_name"] = dname
                rec["description"] = desc
        if hermes_uses_agents_external_dir(home, agents_skills):
            ingest_dir(agents_skills, "~/.agents/skills (external_dirs)", is_shared=True)
        for dname in read_hermes_disabled_skills(home):
            rec = ensure_rec(dname)
            rec["config_disabled"] = True

    elif plat_id == "gemini":
        g_dir = home / ".gemini" / "skills"
        detected = (home / ".gemini").exists() or agents_skills.exists()
        primary_dir = str(g_dir)
        config_path = str(home / ".gemini" / "settings.json")
        is_sym = is_same_resolved_dir(g_dir, agents_skills)
        ingest_dir(g_dir, "~/.gemini/skills" + (" (→ ~/.agents/skills)" if is_sym else ""), is_shared=is_sym)
        ingest_dir(agents_skills, "~/.agents/skills", is_shared=True)
        for dname in read_gemini_disabled_skills(home):
            rec = ensure_rec(dname)
            rec["config_disabled"] = True

    elif plat_id == "grok":
        gk_dir = home / ".grok" / "skills"
        detected = (home / ".grok").exists()
        primary_dir = str(gk_dir)
        config_path = str(gk_dir)
        ingest_dir(gk_dir, "~/.grok/skills", is_shared=False)
        for dname in read_grok_disabled_skills(home):
            rec = ensure_rec(dname)
            rec["config_disabled"] = True

    for sname, entries in stash.items():
        if not isinstance(entries, list) or not entries:
            continue
        rec = ensure_rec(sname)
        for entry in entries:
            lbl = entry.get("source_label") or primary_dir
            if lbl not in rec["stashed_sources"]:
                rec["stashed_sources"].append(lbl)
            if not rec["description"]:
                raw_sp = entry.get("stash_path")
                if entry.get("kind") == "dir" and isinstance(raw_sp, str) and raw_sp.strip():
                    sp = Path(raw_sp)
                    if sp.exists():
                        dname, desc = read_skill_md_meta(sp)
                        rec["display_name"] = dname
                        rec["description"] = desc
                elif entry.get("kind") == "symlink" and entry.get("target"):
                    tp = Path(entry["target"])
                    if tp.exists():
                        dname, desc = read_skill_md_meta(tp)
                        rec["display_name"] = dname
                        rec["description"] = desc

    items = []
    active_count = 0
    disabled_count = 0
    for sname, rec in skills_map.items():
        has_any_active = rec["direct_active"] or rec["shared_active"]
        if rec["config_disabled"]:
            status = "disabled"
        elif has_any_active:
            status = "active"
        else:
            status = "disabled"

        rec["status"] = status
        if status == "active":
            active_count += 1
        else:
            disabled_count += 1
        items.append(rec)

    items.sort(key=lambda x: (0 if x["status"] == "active" else 1, x["name"].lower()))

    return {
        "id": plat_id,
        "name": meta["name"],
        "accent": meta["accent"],
        "subtitle": meta["subtitle"],
        "reload_hint": meta["reload_hint"],
        "cloud_note": meta["cloud_note"],
        "detected": detected,
        "primary_dir": primary_dir,
        "config_path": config_path,
        "summary": {
            "total": len(items),
            "active": active_count,
            "disabled": disabled_count,
        },
        "skills": items,
    }


def scan_all_platform_windows(home: Path) -> dict:
    windows = [scan_single_platform_window(home, m["id"]) for m in PLATFORM_WINDOWS_META]
    return {"ok": True, "windows": windows}


def set_platform_skill_state(home: Path, plat_id: str, skill_name: str, enabled: bool) -> dict:
    valid_ids = {m["id"] for m in PLATFORM_WINDOWS_META}
    if plat_id not in valid_ids:
        raise ValueError(f"Unsupported platform: {plat_id}")
    skill_name = validate_skill_folder_name(skill_name)
    agents_skills = home / ".agents" / "skills"
    stash_root, stash_manifest_path = get_platform_stash_paths(home, plat_id)
    stash = read_json_file(stash_manifest_path, {}) if stash_manifest_path.exists() else {}
    if not isinstance(stash, dict):
        stash = {}

    actions = []

    if not enabled:
        entries = list(stash.get(skill_name, []))

        if plat_id == "claude":
            c_dir = home / ".claude" / "skills"
            if not is_same_resolved_dir(c_dir, agents_skills):
                st = stash_item_safely(c_dir / skill_name, stash_root, "claude", skill_name, "~/.claude/skills")
                if st:
                    entries = [e for e in entries if e.get("original_path") != st["original_path"]]
                    entries.append(st)
                    actions.append("Paused in ~/.claude/skills")

        elif plat_id == "chatgpt":
            codex_dir = home / ".codex" / "skills"
            if not is_same_resolved_dir(codex_dir, agents_skills):
                st = stash_item_safely(codex_dir / skill_name, stash_root, "codex", skill_name, "~/.codex/skills")
                if st:
                    entries = [e for e in entries if e.get("original_path") != st["original_path"]]
                    entries.append(st)
                    actions.append("Paused in ~/.codex/skills")
            cur = read_codex_disabled_skills(home)
            cur.add(skill_name)
            write_codex_disabled_skills(home, sorted(cur))
            actions.append("Set enabled = false in ~/.codex/config.toml")

        elif plat_id == "hermes":
            h_dir = home / ".hermes" / "skills"
            if not is_same_resolved_dir(h_dir, agents_skills):
                for sname, spath, lbl in list(_iter_hermes_direct_skills(h_dir)):
                    if sname == skill_name:
                        bucket = lbl.replace("~/.hermes/", "").replace("/", "_")
                        st = stash_item_safely(spath, stash_root, bucket, skill_name, lbl)
                        if st:
                            entries = [e for e in entries if e.get("original_path") != st["original_path"]]
                            entries.append(st)
                            actions.append(f"Paused in {lbl}")
            cur = set(read_hermes_disabled_skills(home))
            cur.add(skill_name)
            write_hermes_disabled_skills(home, sorted(cur))
            actions.append("Added to skills.disabled in ~/.hermes/config.yaml")

        elif plat_id == "gemini":
            g_dir = home / ".gemini" / "skills"
            if not is_same_resolved_dir(g_dir, agents_skills):
                st = stash_item_safely(g_dir / skill_name, stash_root, "gemini", skill_name, "~/.gemini/skills")
                if st:
                    entries = [e for e in entries if e.get("original_path") != st["original_path"]]
                    entries.append(st)
                    actions.append("Paused in ~/.gemini/skills")
            cur = set(read_gemini_disabled_skills(home))
            cur.add(skill_name)
            write_gemini_disabled_skills(home, sorted(cur))
            actions.append("Added to skills.disabled in ~/.gemini/settings.json")

        elif plat_id == "grok":
            gk_dir = home / ".grok" / "skills"
            if not is_same_resolved_dir(gk_dir, agents_skills):
                st = stash_item_safely(gk_dir / skill_name, stash_root, "grok", skill_name, "~/.grok/skills")
                if st:
                    entries = [e for e in entries if e.get("original_path") != st["original_path"]]
                    entries.append(st)
                    actions.append("Paused in ~/.grok/skills")
            cur = set(read_grok_disabled_skills(home))
            cur.add(skill_name)
            write_grok_disabled_skills(home, sorted(cur))
            actions.append("Marked disabled in ~/.grok/skills-disabled.json")

        if entries:
            stash[skill_name] = entries
            write_json_file(stash_manifest_path, stash)

        return {"ok": True, "platform": plat_id, "skill": skill_name, "enabled": False, "actions": actions}

    # --- Re-enabling ---
    entries = stash.pop(skill_name, [])
    if entries:
        actions.extend(restore_stashed_entries(entries))
        write_json_file(stash_manifest_path, stash)

    if plat_id == "chatgpt":
        cur = read_codex_disabled_skills(home)
        if skill_name in cur:
            cur.discard(skill_name)
            write_codex_disabled_skills(home, sorted(cur))
            actions.append("Removed enabled = false from ~/.codex/config.toml")

    elif plat_id == "hermes":
        cur = set(read_hermes_disabled_skills(home))
        if skill_name in cur:
            cur.discard(skill_name)
            write_hermes_disabled_skills(home, sorted(cur))
            actions.append("Removed from skills.disabled in ~/.hermes/config.yaml")

    elif plat_id == "gemini":
        cur = set(read_gemini_disabled_skills(home))
        if skill_name in cur:
            cur.discard(skill_name)
            write_gemini_disabled_skills(home, sorted(cur))
            actions.append("Removed from skills.disabled in ~/.gemini/settings.json")

    elif plat_id == "grok":
        cur = set(read_grok_disabled_skills(home))
        if skill_name in cur:
            cur.discard(skill_name)
            write_grok_disabled_skills(home, sorted(cur))
            actions.append("Removed from ~/.grok/skills-disabled.json")

    master = agents_skills / skill_name
    if plat_id in ("claude", "grok") and master.exists():
        dst = home / f".{plat_id}" / "skills" / skill_name
        if not (dst.exists() or dst.is_symlink()):
            link_or_copy(master, dst)
            actions.append(f"Linked from ~/.agents/skills/{skill_name}")

    return {"ok": True, "platform": plat_id, "skill": skill_name, "enabled": True, "actions": actions}


# ---------------------------------------------------------------------------
# Google Antigravity IDE Management Helpers
# ---------------------------------------------------------------------------

def get_antigravity_manifest_path(home: Path) -> Path:
    return home / ".gemini" / "config" / "skills.json"


def get_antigravity_stash_dir(home: Path) -> Path:
    return home / ".gemini" / ".antigravity-disabled"


def get_antigravity_stash_manifest_path(home: Path) -> Path:
    return get_antigravity_stash_dir(home) / "manifest.json"


def get_antigravity_sources(home: Path, workspace_dir: Path | None = None):
    sources = [
        {"id": "ag_config", "label": "~/.gemini/config/skills", "path": home / ".gemini" / "config" / "skills", "direct_ag": True, "shared_hub": False},
        {"id": "ag_ide", "label": "~/.gemini/antigravity/skills", "path": home / ".gemini" / "antigravity" / "skills", "direct_ag": True, "shared_hub": False},
        {"id": "ag_cli", "label": "~/.gemini/antigravity-cli/skills", "path": home / ".gemini" / "antigravity-cli" / "skills", "direct_ag": True, "shared_hub": False},
        {"id": "gemini_shared", "label": "~/.gemini/skills", "path": home / ".gemini" / "skills", "direct_ag": True, "shared_hub": False},
        {"id": "agents_hub", "label": "~/.agents/skills", "path": home / ".agents" / "skills", "direct_ag": False, "shared_hub": True},
    ]
    if workspace_dir:
        ws = workspace_dir.expanduser().resolve()
        if ws.exists() and ws.is_dir():
            sources.append({"id": "ws_agents", "label": f"{ws.name}/.agents/skills", "path": ws / ".agents" / "skills", "direct_ag": False, "shared_hub": False, "workspace": True})
            sources.append({"id": "ws_agent_legacy", "label": f"{ws.name}/.agent/skills", "path": ws / ".agent" / "skills", "direct_ag": False, "shared_hub": False, "workspace": True})
    return sources


def read_antigravity_manifest(home: Path) -> dict:
    p = get_antigravity_manifest_path(home)
    if not p.exists():
        return {}
    raw = p.read_text(encoding="utf-8", errors="replace").strip()
    if not raw:
        return {}
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"~/.gemini/config/skills.json contains invalid JSON: {exc}")
    if not isinstance(data, dict):
        raise ValueError("~/.gemini/config/skills.json must be a JSON object.")
    return data


def write_antigravity_manifest(home: Path, data: dict) -> Path:
    return write_json_file(get_antigravity_manifest_path(home), data)


def read_stash_manifest(home: Path) -> dict:
    p = get_antigravity_stash_manifest_path(home)
    try:
        data = read_json_file(p, {})
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def write_stash_manifest(home: Path, data: dict) -> None:
    write_json_file(get_antigravity_stash_manifest_path(home), data)


def estimate_skill_tokens(skill_dir: Path, name: str, description: str) -> int:
    base_chars = len(name) + len(description)
    md = skill_dir / "SKILL.md"
    if base_chars == 0 and md.exists():
        try:
            base_chars = len(md.read_text(encoding="utf-8", errors="ignore")[:800])
        except OSError:
            pass
    return max(20, int(round(base_chars / 3.6)) + 16)


def set_antigravity_skill_state(home: Path, skill_name: str, enabled: bool) -> dict:
    skill_name = validate_skill_folder_name(skill_name)
    manifest = read_antigravity_manifest(home)
    excludes = [x for x in manifest.get("exclude", []) if isinstance(x, str)]
    stash = read_stash_manifest(home)
    agents_skills_dir = home / ".agents" / "skills"
    actions = []

    if not enabled:
        if skill_name not in excludes:
            excludes = sorted(set(excludes + [skill_name]))
            manifest["exclude"] = excludes
            write_antigravity_manifest(home, manifest)
            actions.append("Added to ~/.gemini/config/skills.json exclude list")

        skill_stash_entries = list(stash.get(skill_name, []))
        for src in get_antigravity_sources(home):
            if not src.get("direct_ag"):
                continue
            parent = src["path"]
            if is_same_resolved_dir(parent, agents_skills_dir):
                continue
            st = stash_item_safely(parent / skill_name, get_antigravity_stash_dir(home), src["id"], skill_name, src["label"])
            if st:
                skill_stash_entries = [e for e in skill_stash_entries if e.get("original_path") != st["original_path"]]
                skill_stash_entries.append(st)
                actions.append(f"Paused in {src['label']}")

        if skill_stash_entries:
            stash[skill_name] = skill_stash_entries
            write_stash_manifest(home, stash)

        return {"ok": True, "skill": skill_name, "enabled": False, "actions": actions}

    if skill_name in excludes:
        excludes = [x for x in excludes if x != skill_name]
        if excludes:
            manifest["exclude"] = excludes
        else:
            manifest.pop("exclude", None)
        write_antigravity_manifest(home, manifest)
        actions.append("Removed from ~/.gemini/config/skills.json exclude list")

    entries = stash.pop(skill_name, [])
    if entries:
        actions.extend(restore_stashed_entries(entries))
        write_stash_manifest(home, stash)

    return {"ok": True, "skill": skill_name, "enabled": True, "actions": actions}


def scan_antigravity_skills(home: Path, workspace_dir: Path | None = None) -> dict:
    manifest_error = None
    try:
        manifest = read_antigravity_manifest(home)
    except ValueError as exc:
        manifest = {}
        manifest_error = str(exc)

    excludes = set(x for x in manifest.get("exclude", []) if isinstance(x, str))
    stash = read_stash_manifest(home)
    agents_skills_dir = home / ".agents" / "skills"

    skills_map: dict[str, dict] = {}
    scanned_paths = []

    def ensure_record(folder_name: str):
        if folder_name not in skills_map:
            skills_map[folder_name] = {
                "name": folder_name,
                "display_name": folder_name,
                "description": "",
                "active_sources": [],
                "stashed_sources": [],
                "in_exclude_manifest": folder_name in excludes,
                "has_direct_bypass_copy": False,
                "approx_tokens": 0,
            }
        return skills_map[folder_name]

    for src in get_antigravity_sources(home, workspace_dir=workspace_dir):
        p = src["path"]
        exists = p.exists() and p.is_dir()
        scanned_paths.append({"id": src["id"], "label": src["label"], "path": str(p), "exists": exists, "workspace": bool(src.get("workspace"))})
        if not exists:
            continue
        is_symlink_to_agents = src.get("direct_ag") and is_same_resolved_dir(p, agents_skills_dir)

        for child in sorted(p.iterdir()):
            if child.name.startswith(".") or not child.is_dir() or not (child / "SKILL.md").exists():
                continue
            rec = ensure_record(child.name)
            label = src["label"] + (" (→ ~/.agents/skills)" if is_symlink_to_agents else "")
            if label not in rec["active_sources"]:
                rec["active_sources"].append(label)
            if src.get("direct_ag") and not is_symlink_to_agents:
                rec["has_direct_bypass_copy"] = True
            if not rec["description"]:
                dname, desc = read_skill_md_meta(child)
                rec["display_name"] = dname
                rec["description"] = desc
                rec["approx_tokens"] = estimate_skill_tokens(child, dname, desc)

    for skill_name, entries in stash.items():
        rec = ensure_record(skill_name)
        for entry in entries:
            lbl = entry.get("source_label") or str(Path(entry.get("original_path", "")).parent)
            if lbl not in rec["stashed_sources"]:
                rec["stashed_sources"].append(lbl)
            raw_sp = entry.get("stash_path")
            if not rec["description"] and entry.get("kind") == "dir" and isinstance(raw_sp, str) and raw_sp.strip():
                sp = Path(raw_sp)
                if (sp / "SKILL.md").exists():
                    dname, desc = read_skill_md_meta(sp)
                    rec["display_name"] = dname
                    rec["description"] = desc
                    rec["approx_tokens"] = estimate_skill_tokens(sp, dname, desc)

    for ex_name in sorted(excludes):
        ensure_record(ex_name)

    items = []
    active_count = 0
    disabled_count = 0
    active_tokens = 0
    for name, rec in skills_map.items():
        if rec["has_direct_bypass_copy"]:
            status = "active"
            note = "Loaded directly from a ~/.gemini folder (click Disable to pause & exclude cleanly)." if rec["in_exclude_manifest"] else ""
        elif rec["in_exclude_manifest"] or (not rec["active_sources"] and rec["stashed_sources"]):
            status = "disabled"
            note = ""
        elif rec["active_sources"]:
            status = "active"
            note = ""
        else:
            status = "disabled"
            note = ""
        rec["status"] = status
        rec["note"] = note
        if status == "active":
            active_count += 1
            active_tokens += rec["approx_tokens"]
        else:
            disabled_count += 1
        items.append(rec)

    items.sort(key=lambda x: (0 if x["status"] == "active" else 1, x["name"].lower()))
    manifest_path = get_antigravity_manifest_path(home)
    return {
        "ok": True,
        "manifest_path": str(manifest_path),
        "manifest_exists": manifest_path.exists(),
        "manifest_error": manifest_error,
        "exclude_list": sorted(excludes),
        "scanned_paths": scanned_paths,
        "summary": {
            "total": len(items),
            "active": active_count,
            "disabled": disabled_count,
            "approx_active_tokens": active_tokens,
        },
        "skills": items,
    }


# ---------------------------------------------------------------------------
# Skill ZIP Parsing, Install & Uninstall
# ---------------------------------------------------------------------------

def is_junk_member(name: str) -> bool:
    parts = Path(name).parts
    if not parts:
        return True
    return any(p == "__MACOSX" or p.startswith("._") or p == ".DS_Store" for p in parts)


def validate_and_inspect_zip(zip_bytes: bytes):
    try:
        zf = zipfile.ZipFile(io.BytesIO(zip_bytes), "r")
    except zipfile.BadZipFile:
        raise ValueError("That file is not a valid .zip archive.")

    with zf:
        valid_members = []
        for info in zf.infolist():
            if info.is_dir() or is_junk_member(info.filename):
                continue
            p = Path(info.filename)
            if p.is_absolute() or ".." in p.parts:
                raise ValueError(f"Blocked unsafe file path inside ZIP: {info.filename}")
            valid_members.append(info)

        if not valid_members:
            raise ValueError("This ZIP file is empty.")

        skill_md_candidates = [info for info in valid_members if Path(info.filename).name.lower() == "skill.md"]
        if not skill_md_candidates:
            raise ValueError("No SKILL.md file found inside this ZIP package.")

        skill_md_candidates.sort(key=lambda i: len(Path(i.filename).parts))
        skill_md_info = skill_md_candidates[0]
        skill_root = Path(skill_md_info.filename).parent

        md_text = zf.read(skill_md_info).decode("utf-8", errors="replace")
        fm = parse_frontmatter(md_text)
        raw_name = fm.get("name") or (skill_root.name if str(skill_root) != "." else "custom-skill")
        skill_name = re.sub(r"[^a-z0-9-]+", "-", raw_name.lower()).strip("-")
        if not skill_name:
            raise ValueError("Could not read a valid skill name from SKILL.md.")

        extracted_files = {}
        for info in valid_members:
            p = Path(info.filename)
            if str(skill_root) != ".":
                try:
                    rel = p.relative_to(skill_root)
                except ValueError:
                    continue
            else:
                rel = p
            rel_posix = rel.as_posix()
            is_exec = bool((info.external_attr >> 16) & 0o111) or rel_posix.endswith((".py", ".sh", ".command"))
            extracted_files[rel_posix] = {"data": zf.read(info), "executable": is_exec}

        return {
            "name": skill_name,
            "description": fm.get("description", "Portable AI agent skill package"),
            "file_count": len(extracted_files),
            "files": sorted(extracted_files.keys()),
            "skill_md": md_text,
            "payload": extracted_files,
        }


def hermes_uses_agents_external_dir(home: Path, agents_skills_dir: Path) -> bool:
    cfg = home / ".hermes" / "config.yaml"
    if not cfg.exists():
        return False
    try:
        text = cfg.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return False
    return "external_dirs" in text and (
        "~/.agents/skills" in text or str(agents_skills_dir) in text or ".agents/skills" in text
    )


def link_or_copy(src: Path, dst: Path) -> str:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.is_symlink() or dst.is_file():
        dst.unlink()
    elif dst.is_dir():
        shutil.rmtree(dst)
    try:
        os.symlink(src, dst, target_is_directory=True)
        return "linked"
    except OSError:
        shutil.copytree(src, dst)
        return "copied"


def clear_platform_stash_for_skill(home: Path, plat_id: str, skill_name: str) -> None:
    _, sm_path = get_platform_stash_paths(home, plat_id)
    if not sm_path.exists():
        return
    st_data = read_json_file(sm_path, {})
    if isinstance(st_data, dict) and skill_name in st_data:
        for entry in st_data.pop(skill_name, []):
            safe_delete_stashed_entry(entry)
        write_json_file(sm_path, st_data)


def install_skill(zip_bytes: bytes, selected_ids: list, ignore_antigravity: bool = False):
    home = get_home()
    parsed = validate_and_inspect_zip(zip_bytes)
    skill_name = parsed["name"]

    agents_skills_dir = home / ".agents" / "skills"
    master_dir = agents_skills_dir / skill_name
    zips_dir = agents_skills_dir / ".cloud-zips"
    clean_zip_path = zips_dir / f"{skill_name}.zip"

    if master_dir.is_symlink() or master_dir.is_file():
        master_dir.unlink()
    elif master_dir.is_dir():
        shutil.rmtree(master_dir)
    master_dir.mkdir(parents=True, exist_ok=True)

    for rel_posix, entry in parsed["payload"].items():
        target = (master_dir / rel_posix).resolve()
        if not str(target).startswith(str(master_dir.resolve())):
            raise ValueError(f"Blocked unsafe target path: {rel_posix}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(entry["data"])
        if entry["executable"] and platform.system() != "Windows":
            os.chmod(target, 0o755)

    zips_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(clean_zip_path, "w", zipfile.ZIP_DEFLATED) as out_zf:
        for rel_posix, entry in sorted(parsed["payload"].items()):
            info = zipfile.ZipInfo(f"{skill_name}/{rel_posix}")
            info.compress_type = zipfile.ZIP_DEFLATED
            mode = 0o100755 if entry["executable"] else 0o100644
            info.external_attr = (mode & 0xFFFF) << 16
            out_zf.writestr(info, entry["data"])

    selected_set = set(selected_ids)
    if ignore_antigravity:
        selected_set.discard("antigravity")
        selected_set.discard("gemini")

    results = []
    for plat in get_platforms(home):
        pid = plat["id"]
        if pid == "agents":
            clear_platform_stash_for_skill(home, "chatgpt", skill_name)
            cur_codex = read_codex_disabled_skills(home)
            if skill_name in cur_codex:
                cur_codex.discard(skill_name)
                write_codex_disabled_skills(home, sorted(cur_codex))
            results.append({
                "id": pid,
                "name": plat["short"],
                "full_name": plat["name"],
                "status": "installed",
                "detail": f"Master folder saved to {master_dir} ({plat['reload_hint']})",
                "invoke": plat["invoke"].replace("skill-name", skill_name),
            })
            continue

        if pid == "antigravity" and ignore_antigravity:
            set_antigravity_skill_state(home, skill_name, enabled=False)
            results.append({
                "id": pid,
                "name": plat["short"],
                "full_name": plat["name"],
                "status": "ignored",
                "detail": "Ignored in Google Antigravity IDE (added to ~/.gemini/config/skills.json exclude list; skipped ~/.gemini paths).",
                "invoke": "Excluded",
            })
            continue

        if pid not in selected_set:
            continue

        if pid in ("claude", "hermes", "gemini", "grok"):
            clear_platform_stash_for_skill(home, pid, skill_name)

        if pid == "hermes":
            cur_h = set(read_hermes_disabled_skills(home))
            if skill_name in cur_h:
                cur_h.discard(skill_name)
                write_hermes_disabled_skills(home, sorted(cur_h))
            if hermes_uses_agents_external_dir(home, agents_skills_dir):
                results.append({
                    "id": pid,
                    "name": plat["short"],
                    "full_name": plat["name"],
                    "status": "linked",
                    "detail": f"Auto-synced via external_dirs in ~/.hermes/config.yaml ({plat['reload_hint']})",
                    "invoke": f"/{skill_name}",
                })
                continue

        if pid == "gemini":
            cur_g = set(read_gemini_disabled_skills(home))
            if skill_name in cur_g:
                cur_g.discard(skill_name)
                write_gemini_disabled_skills(home, sorted(cur_g))

        if pid == "grok":
            cur_gk = set(read_grok_disabled_skills(home))
            if skill_name in cur_gk:
                cur_gk.discard(skill_name)
                write_grok_disabled_skills(home, sorted(cur_gk))

        if pid == "antigravity":
            set_antigravity_skill_state(home, skill_name, enabled=True)
            if is_same_resolved_dir(plat["skills_dir"], agents_skills_dir):
                results.append({
                    "id": pid,
                    "name": plat["short"],
                    "full_name": plat["name"],
                    "status": "linked",
                    "detail": f"Auto-synced via ~/.gemini/config/skills -> ~/.agents/skills ({plat['reload_hint']})",
                    "invoke": f"/{skill_name}",
                })
                continue

        target_dir = plat["skills_dir"] / skill_name
        mode_used = link_or_copy(master_dir, target_dir)
        results.append({
            "id": pid,
            "name": plat["short"],
            "full_name": plat["name"],
            "status": mode_used,
            "detail": f"Ready in {target_dir} ({plat['reload_hint']})",
            "invoke": plat["invoke"].replace("skill-name", skill_name),
        })

    return {
        "ok": True,
        "ignored_in_antigravity": bool(ignore_antigravity),
        "skill": {
            "name": skill_name,
            "description": parsed["description"],
            "file_count": parsed["file_count"],
            "files": parsed["files"],
            "skill_md": parsed["skill_md"],
        },
        "master_dir": str(master_dir),
        "clean_zip": str(clean_zip_path),
        "results": results,
    }


def uninstall_skill(skill_name: str):
    if not re.match(r"^[a-z0-9-]+$", skill_name or ""):
        raise ValueError("Invalid skill name.")
    home = get_home()
    removed = []
    agents_skills_dir = home / ".agents" / "skills"
    for plat in get_platforms(home):
        if plat["id"] != "agents" and is_same_resolved_dir(plat["skills_dir"], agents_skills_dir):
            continue
        target = plat["skills_dir"] / skill_name
        if target.is_symlink() or target.is_file():
            target.unlink()
            removed.append(plat["short"])
        elif target.is_dir():
            shutil.rmtree(target)
            removed.append(plat["short"])

    for extra in [
        home / ".codex" / "skills" / skill_name,
        home / ".gemini" / "antigravity" / "skills" / skill_name,
        home / ".gemini" / "antigravity-cli" / "skills" / skill_name,
    ]:
        if extra.is_symlink() or extra.is_file():
            extra.unlink()
        elif extra.is_dir():
            shutil.rmtree(extra)

    for m in PLATFORM_WINDOWS_META:
        clear_platform_stash_for_skill(home, m["id"], skill_name)

    for reader, writer in [
        (read_codex_disabled_skills, write_codex_disabled_skills),
        (read_hermes_disabled_skills, write_hermes_disabled_skills),
        (read_gemini_disabled_skills, write_gemini_disabled_skills),
        (read_grok_disabled_skills, write_grok_disabled_skills),
    ]:
        try:
            cur = set(reader(home))
            if skill_name in cur:
                cur.discard(skill_name)
                writer(home, sorted(cur))
        except Exception:
            pass

    ag_stash = read_stash_manifest(home)
    if skill_name in ag_stash:
        for entry in ag_stash.pop(skill_name, []):
            safe_delete_stashed_entry(entry)
        write_stash_manifest(home, ag_stash)

    try:
        manifest = read_antigravity_manifest(home)
        if skill_name in manifest.get("exclude", []):
            manifest["exclude"] = [x for x in manifest["exclude"] if x != skill_name]
            if not manifest["exclude"]:
                manifest.pop("exclude", None)
            write_antigravity_manifest(home, manifest)
    except ValueError:
        pass

    clean_zip = home / ".agents" / "skills" / ".cloud-zips" / f"{skill_name}.zip"
    if clean_zip.exists():
        clean_zip.unlink()
    return {"ok": True, "removed_from": removed}


def list_installed_skills():
    home = get_home()
    skills_dir = home / ".agents" / "skills"
    items = []
    if skills_dir.exists():
        for child in sorted(skills_dir.iterdir()):
            if child.name.startswith(".") or not child.is_dir():
                continue
            md = child / "SKILL.md"
            if md.exists():
                text = md.read_text(encoding="utf-8", errors="ignore")
                fm = parse_frontmatter(text)
                items.append({
                    "name": fm.get("name", child.name),
                    "description": fm.get("description", ""),
                    "path": str(child),
                    "zip": str(skills_dir / ".cloud-zips" / f"{child.name}.zip"),
                    "skill_md": text,
                })
    return items


def reveal_in_file_manager(path_str: str):
    p = Path(path_str).expanduser().resolve()
    home = get_home()
    if not p.exists():
        if p == get_antigravity_manifest_path(home):
            write_antigravity_manifest(home, {"exclude": []})
        elif p.parent.exists():
            p = p.parent
        else:
            return False, "File or folder not found yet."
    sys_name = platform.system()
    try:
        if sys_name == "Darwin":
            subprocess.Popen(["open", "-R", str(p)] if p.is_file() else ["open", str(p)])
        elif sys_name == "Windows":
            subprocess.Popen(["explorer", f"/select,{p}"] if p.is_file() else ["explorer", str(p)])
        else:
            subprocess.Popen(["xdg-open", str(p.parent if p.is_file() else p)])
        return True, f"Opened {p.name}"
    except Exception as exc:
        return False, str(exc)


# ---------------------------------------------------------------------------
# Visual Browser GUI (Zero External JS/CSS Libraries)
# ---------------------------------------------------------------------------

INDEX_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Easy AI Skill Installer</title>
<link rel="icon" type="image/svg+xml" href="/favicon.svg" />
<style>
  :root {
    --bg: #0a0d14;
    --surface: #121722;
    --surface-2: #192131;
    --surface-3: #101624;
    --border: rgba(255,255,255,0.09);
    --text: #f5f8fd;
    --muted: #9aa7bd;
    --mint: #18e0a4;
    --blue: #38bdf8;
    --amber: #f59e0b;
    --danger: #f87171;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background:
      radial-gradient(circle at 12% 0%, rgba(24,224,164,0.14), transparent 38%),
      radial-gradient(circle at 88% 0%, rgba(56,189,248,0.12), transparent 38%),
      var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, sans-serif;
    line-height: 1.5;
    padding: 26px 18px 72px;
    min-height: 100vh;
  }
  .wrap { max-width: 1080px; margin: 0 auto; }
  header {
    display: flex; justify-content: space-between; align-items: center;
    gap: 14px; margin-bottom: 22px; flex-wrap: wrap;
  }
  .brand { display: flex; align-items: center; gap: 12px; }
  .icon {
    width: 56px; height: 56px; border-radius: 14px;
    display: grid; place-items: center; flex-shrink: 0;
    filter: drop-shadow(0 6px 14px rgba(24, 224, 164, 0.25));
  }
  .icon img { width: 56px; height: 56px; display: block; }
  h1 { font-size: 23px; letter-spacing: -0.02em; }
  .sub { font-size: 13.5px; color: var(--muted); }
  .btn-close {
    background: transparent; border: 1px solid var(--border); color: var(--muted);
    padding: 8px 14px; border-radius: 10px; font-size: 12.5px; cursor: pointer;
  }
  .btn-close:hover { color: var(--text); border-color: rgba(255,255,255,0.28); }

  .card {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 18px; padding: 22px 24px; margin-bottom: 18px;
  }
  .card.ag-card { border-color: rgba(56,189,248,0.28); }
  .card.windows-card { border-color: rgba(24,224,164,0.24); }
  .step {
    display: inline-flex; align-items: center; gap: 6px;
    font-size: 11px; font-weight: 800; letter-spacing: 0.06em;
    text-transform: uppercase; color: var(--mint); margin-bottom: 6px;
  }
  .step.blue { color: var(--blue); }
  h2 { font-size: 17.5px; margin-bottom: 10px; }
  .hint { font-size: 13px; color: var(--muted); margin-bottom: 14px; }

  .dropzone {
    border: 2px dashed rgba(24,224,164,0.40);
    background: rgba(24,224,164,0.04);
    border-radius: 14px; padding: 24px 20px; text-align: center;
    cursor: pointer; transition: all 0.18s ease;
  }
  .dropzone.dragover { border-color: var(--mint); background: rgba(24,224,164,0.12); transform: scale(1.01); }
  .dropzone strong { display: block; font-size: 15.5px; margin-bottom: 4px; }
  .dropzone span { font-size: 12.5px; color: var(--muted); }
  input[type="file"] { display: none; }

  .sample-row { margin-top: 10px; display: flex; justify-content: flex-end; }
  .link-btn {
    background: none; border: none; color: var(--blue); font-size: 12.5px;
    cursor: pointer; text-decoration: underline; padding: 2px 4px;
  }
  .link-btn:hover { color: var(--mint); }

  .ready-box {
    display: none; margin-top: 14px; background: var(--surface-2);
    border: 1px solid rgba(24,224,164,0.32); border-radius: 12px; padding: 14px 16px;
  }
  .ready-box.show { display: block; }
  .ready-top { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }
  .skill-name { font-size: 16px; font-weight: 800; color: var(--mint); }
  .pill {
    font-size: 11px; padding: 2px 8px; border-radius: 999px;
    background: rgba(255,255,255,0.08); color: var(--muted);
    white-space: nowrap;
  }
  .pill.green { background: rgba(24,224,164,0.16); color: var(--mint); font-weight: 700; }
  .pill.amber { background: rgba(245,158,11,0.16); color: #fcd34d; font-weight: 700; }
  .pill.blue { background: rgba(56,189,248,0.16); color: #7dd3fc; font-weight: 700; }

  .plat-grid {
    display: grid; grid-template-columns: repeat(auto-fill, minmax(235px, 1fr));
    gap: 10px;
  }
  .plat {
    display: flex; align-items: flex-start; gap: 10px;
    background: var(--surface-2); border: 1px solid var(--border);
    border-radius: 12px; padding: 11px 13px; cursor: pointer;
    transition: opacity 0.15s ease, border-color 0.15s ease;
  }
  .plat:hover { border-color: rgba(255,255,255,0.22); }
  .plat.muted-locked { opacity: 0.48; cursor: not-allowed; }
  .plat input { margin-top: 3px; accent-color: var(--mint); width: 17px; height: 17px; cursor: pointer; }
  .plat-title { font-size: 13.5px; font-weight: 700; }
  .plat-sub { font-size: 11.5px; color: var(--muted); margin-top: 2px; }

  .ag-ignore-box {
    display: flex; align-items: flex-start; gap: 12px;
    margin-top: 14px; padding: 13px 15px; border-radius: 12px;
    background: rgba(245,158,11,0.08);
    border: 1px solid rgba(245,158,11,0.34);
    cursor: pointer; transition: background 0.15s ease, border-color 0.15s ease;
  }
  .ag-ignore-box:hover { background: rgba(245,158,11,0.13); border-color: rgba(245,158,11,0.52); }
  .ag-ignore-box input { margin-top: 3px; accent-color: var(--amber); width: 18px; height: 18px; flex-shrink: 0; cursor: pointer; }
  .ag-ignore-title { font-size: 13.5px; font-weight: 800; color: #fde68a; }

  .btn-big {
    width: 100%; margin-top: 16px; padding: 15px 18px;
    border: none; border-radius: 13px;
    background: linear-gradient(135deg, var(--mint), #10b981);
    color: #03150f; font-size: 16px; font-weight: 800; cursor: pointer;
    transition: transform 0.15s ease, filter 0.15s ease;
  }
  .btn-big:hover { filter: brightness(1.06); transform: translateY(-1px); }
  .btn-big:disabled { opacity: 0.45; cursor: not-allowed; transform: none; }

  .banner { display: none; margin-top: 16px; padding: 15px 16px; border-radius: 13px; }
  .banner.ok { display: block; background: rgba(24,224,164,0.10); border: 1px solid rgba(24,224,164,0.38); }
  .banner.err { display: block; background: rgba(248,113,113,0.12); border: 1px solid rgba(248,113,113,0.4); color: #fecaca; }
  .res-list { list-style: none; margin-top: 10px; display: flex; flex-direction: column; gap: 6px; }
  .res-list li {
    background: rgba(0,0,0,0.25); padding: 9px 11px; border-radius: 9px;
    font-size: 12.5px; display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap;
  }
  .code-cmd {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    background: rgba(24,224,164,0.14); color: var(--mint);
    padding: 3px 8px; border-radius: 6px; font-size: 12px;
  }
  .code-cmd.ignored { background: rgba(245,158,11,0.16); color: #fcd34d; }

  .toolbar { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 12px; align-items: center; }
  .btn-act {
    background: rgba(255,255,255,0.07); border: 1px solid var(--border);
    color: var(--text); padding: 7px 11px; border-radius: 9px;
    font-size: 12px; font-weight: 700; cursor: pointer; text-decoration: none;
    display: inline-flex; align-items: center; gap: 5px;
  }
  .btn-act:hover { background: rgba(255,255,255,0.14); }
  .btn-act.primary { border-color: rgba(24,224,164,0.5); color: var(--mint); background: rgba(24,224,164,0.08); }
  .btn-act.warn { border-color: rgba(245,158,11,0.45); color: #fcd34d; background: rgba(245,158,11,0.08); }
  .btn-act.active-tab { border-color: var(--blue); color: #7dd3fc; background: rgba(56,189,248,0.14); }
  .btn-act:disabled { opacity: 0.4; cursor: not-allowed; }
  .btn-act.danger { color: #fca5a5; border-color: rgba(248,113,113,0.35); }

  /* 5 Dedicated AI Platform Windows Grid */
  .pw-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(460px, 1fr));
    gap: 14px;
  }
  @media (max-width: 560px) {
    .pw-grid { grid-template-columns: 1fr; }
  }
  .pw-win {
    background: var(--surface-3);
    border: 1px solid rgba(255,255,255,0.11);
    border-radius: 15px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    box-shadow: 0 10px 26px rgba(0,0,0,0.28);
  }
  .pw-titlebar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    padding: 11px 14px;
    background: rgba(255,255,255,0.035);
    border-bottom: 1px solid var(--border);
    flex-wrap: wrap;
  }
  .pw-left { display: flex; align-items: center; gap: 10px; }
  .traffic-dots { display: flex; gap: 5px; }
  .traffic-dots span { width: 9px; height: 9px; border-radius: 50%; display: block; opacity: 0.8; }
  .dot-r { background: #ef4444; }
  .dot-y { background: #f59e0b; }
  .dot-g { background: #10b981; }
  .pw-dot-accent { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
  .pw-title { font-size: 14.5px; font-weight: 800; }
  .pw-sub { font-size: 11px; color: var(--muted); }
  .pw-body { padding: 13px 14px; display: flex; flex-direction: column; gap: 10px; flex: 1; }
  .pw-controls { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; }
  .pw-search {
    flex: 1 1 130px; min-width: 110px;
    background: var(--surface-2); border: 1px solid var(--border);
    color: var(--text); padding: 6px 10px; border-radius: 8px; font-size: 12px;
  }
  .pw-search:focus { outline: none; border-color: var(--mint); }
  .pw-list {
    display: flex; flex-direction: column; gap: 7px;
    max-height: 270px; overflow-y: auto; padding-right: 2px;
  }
  .pw-skill-row {
    display: flex; justify-content: space-between; align-items: center; gap: 10px;
    background: var(--surface-2); border: 1px solid var(--border);
    padding: 9px 11px; border-radius: 10px;
  }
  .pw-skill-row.is-disabled { opacity: 0.72; border-style: dashed; }
  .pw-skill-info { min-width: 0; flex: 1; }
  .pw-skill-head { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .pw-skill-name { font-size: 13px; font-weight: 800; color: var(--text); }
  .pw-skill-desc { font-size: 11.4px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin-top: 2px; }
  .pw-skill-src { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 5px; }
  .pw-footer {
    padding: 9px 14px;
    background: rgba(0,0,0,0.22);
    border-top: 1px solid var(--border);
    font-size: 11.2px;
    color: var(--muted);
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }

  /* Toggle Switch */
  .switch-wrap { display: inline-flex; align-items: center; gap: 7px; flex-shrink: 0; cursor: pointer; }
  .switch-lbl { font-size: 11px; font-weight: 700; min-width: 50px; text-align: right; }
  .switch-lbl.on { color: var(--mint); }
  .switch-lbl.off { color: #fcd34d; }
  .switch {
    position: relative; display: inline-block; width: 40px; height: 22px; flex-shrink: 0;
  }
  .switch input { opacity: 0; width: 0; height: 0; }
  .slider {
    position: absolute; cursor: pointer; inset: 0;
    background: rgba(255,255,255,0.16); border-radius: 999px;
    transition: background 0.18s ease;
  }
  .slider:before {
    content: ""; position: absolute; height: 16px; width: 16px; left: 3px; bottom: 3px;
    background: #ffffff; border-radius: 50%; transition: transform 0.18s ease;
  }
  .switch input:checked + .slider { background: var(--mint); }
  .switch input:checked + .slider:before { transform: translateX(18px); background: #03150f; }
  .switch input:disabled + .slider { opacity: 0.45; cursor: wait; }

  /* Expanded Pop-Out Modal Window */
  .modal-backdrop {
    position: fixed; inset: 0; background: rgba(4, 7, 12, 0.78);
    backdrop-filter: blur(5px); display: none; align-items: center; justify-content: center;
    padding: 20px; z-index: 90;
  }
  .modal-backdrop.open { display: flex; }
  .modal-win {
    width: min(760px, 100%); max-height: 86vh; display: flex; flex-direction: column;
    background: var(--surface); border: 1px solid rgba(255,255,255,0.18);
    border-radius: 18px; overflow: hidden; box-shadow: 0 24px 60px rgba(0,0,0,0.6);
  }
  .modal-win .pw-list { max-height: 52vh; }

  /* Antigravity Section */
  .ag-head-row {
    display: flex; justify-content: space-between; align-items: flex-start;
    gap: 12px; flex-wrap: wrap; margin-bottom: 10px;
  }
  .ag-stats { display: flex; gap: 7px; flex-wrap: wrap; align-items: center; }
  .ag-search {
    flex: 1 1 210px; min-width: 180px;
    background: var(--surface-2); border: 1px solid var(--border);
    color: var(--text); padding: 8px 12px; border-radius: 10px; font-size: 12.8px;
  }
  .ag-search:focus { outline: none; border-color: var(--blue); }
  .ws-row {
    display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 12px;
    background: rgba(255,255,255,0.025); border: 1px solid var(--border);
    padding: 9px 11px; border-radius: 11px; align-items: center;
  }
  .ws-input {
    flex: 1 1 260px; background: var(--surface-2); border: 1px solid var(--border);
    color: var(--text); padding: 7px 10px; border-radius: 8px; font-size: 12.2px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  }
  .ws-input:focus { outline: none; border-color: var(--blue); }
  .ag-list { display: flex; flex-direction: column; gap: 8px; max-height: 360px; overflow-y: auto; padding-right: 2px; }
  .ag-row {
    display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap;
    background: var(--surface-2); border: 1px solid var(--border);
    padding: 11px 13px; border-radius: 11px;
  }
  .ag-row.is-disabled { opacity: 0.78; border-style: dashed; }
  .ag-row-main { flex: 1 1 320px; min-width: 0; }
  .ag-row-top { display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }
  .ag-skill-name { font-size: 13.8px; font-weight: 800; color: var(--text); }
  .ag-desc { font-size: 12px; color: var(--muted); margin-top: 3px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 560px; }
  .ag-chips { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 6px; }
  .ag-empty {
    text-align: center; padding: 18px 14px; font-size: 12.5px; color: var(--muted);
    background: rgba(255,255,255,0.02); border-radius: 10px; border: 1px dashed var(--border);
  }
  .ag-footnote { font-size: 11.8px; color: var(--muted); margin-top: 11px; }

  .cloud-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 12px; }
  .cloud-card {
    background: var(--surface-2); border: 1px solid var(--border);
    border-radius: 13px; padding: 15px 16px;
    display: flex; flex-direction: column; justify-content: space-between; gap: 12px;
  }
  .cloud-card.featured { border-color: rgba(245,158,11,0.45); }
  .cloud-head { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 6px; flex-wrap: wrap; }
  .cloud-title { font-size: 14.5px; font-weight: 800; }
  .callout {
    background: rgba(245,158,11,0.11); border: 1px solid rgba(245,158,11,0.32);
    color: #fde68a; border-radius: 9px; padding: 8px 10px; font-size: 11.8px; margin-bottom: 9px;
  }
  .cloud-steps { padding-left: 18px; font-size: 12.2px; color: var(--muted); display: flex; flex-direction: column; gap: 5px; }
  .cloud-check {
    display: flex; align-items: flex-start; gap: 8px; font-size: 12.2px; color: var(--text);
    background: rgba(0,0,0,0.2); padding: 7px 9px; border-radius: 8px; cursor: pointer;
  }
  .cloud-check input { margin-top: 3px; accent-color: var(--mint); width: 15px; height: 15px; flex-shrink: 0; }
  .check-list { display: flex; flex-direction: column; gap: 6px; }

  .installed-list { display: flex; flex-direction: column; gap: 8px; }
  .inst-row {
    display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap;
    background: var(--surface-2); padding: 11px 13px; border-radius: 11px; font-size: 13px;
  }
  .toast {
    position: fixed; bottom: 20px; left: 50%; transform: translateX(-50%);
    background: #18e0a4; color: #03150f; font-weight: 800; font-size: 13px;
    padding: 10px 18px; border-radius: 999px; box-shadow: 0 10px 30px rgba(0,0,0,0.45);
    display: none; z-index: 99;
  }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="brand">
      <div class="icon"><img src="/favicon.svg" alt="Easy AI Skill Installer Magic Unbox Icon" width="56" height="56" /></div>
      <div>
        <h1>Easy AI Skill Installer <span class="pill blue" style="vertical-align:middle;margin-left:6px;">v1.3</span></h1>
        <div class="sub">Install &amp; toggle <code>SKILL.md</code> skills individually across Claude, ChatGPT, Hermes AI, Gemini, Grok &amp; Antigravity IDE.</div>
      </div>
    </div>
    <button class="btn-close" id="btn-quit" type="button">Close Installer</button>
  </header>

  <section class="card">
    <div class="step">Step 1 of 3</div>
    <h2>Drop Any AI Skill .zip File</h2>
    <div class="dropzone" id="dropzone">
      <strong>Drag &amp; drop a skill .zip file here</strong>
      <span>or click anywhere in this box to choose a .zip package containing SKILL.md</span>
      <input type="file" id="file-input" accept=".zip" />
    </div>
    <div class="sample-row" id="sample-row" style="display:none;">
      <button class="link-btn" id="btn-load-sample" type="button">Just testing? Load the included hello-skill.zip example</button>
    </div>
    <div class="ready-box" id="ready-box">
      <div class="ready-top">
        <span class="skill-name" id="skill-name">/your-skill</span>
        <span class="pill green" id="skill-source">Ready to install</span>
      </div>
      <div class="sub" id="skill-desc" style="margin-top:5px;"></div>
      <div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:9px;" id="skill-files"></div>
    </div>
  </section>

  <section class="card">
    <div class="step">Step 2 of 3 — 1-Click Local Install</div>
    <h2>Install Automatically into Hermes &amp; Local AI Apps</h2>
    <p class="hint">Detected AI apps on your computer are marked <strong>Found</strong>. Clicking install saves one master copy to <code>~/.agents/skills/</code> and links every checked app.</p>
    <div class="plat-grid" id="plat-grid"></div>

    <label class="ag-ignore-box" for="chk-ignore-antigravity">
      <input type="checkbox" id="chk-ignore-antigravity" />
      <div>
        <div class="ag-ignore-title">Ignore this skill in Google Antigravity IDE</div>
        <div class="plat-sub">
          Adds this skill to <code>~/.gemini/config/skills.json</code> (<code>exclude</code>) and skips Antigravity &amp; <code>~/.gemini/skills</code> folders so Antigravity IDE won't load it or spend context tokens on it. Other selected apps install normally.
        </div>
      </div>
    </label>

    <button class="btn-big" id="btn-install" type="button" disabled>Drop a Skill .zip Above to Install</button>
    <div class="banner" id="banner"></div>
  </section>

  <section class="card windows-card" id="platform-windows-section">
    <div class="ag-head-row">
      <div>
        <div class="step">AI Platform Skill Windows</div>
        <h2>Manage Installed Skills Per AI Platform (Enable / Disable)</h2>
      </div>
      <button class="btn-act" id="btn-pw-refresh-all" type="button">↻ Refresh All 5 Windows</button>
    </div>
    <p class="hint">
      Each AI platform below has its own isolated window. Flip any switch to <strong>Enable</strong> or <strong>Disable</strong> a skill strictly for that platform without deleting your master copy or affecting the other platforms. Click <strong>⤢ Expand</strong> to open any platform in a larger focused window.
    </p>
    <div class="pw-grid" id="pw-grid"></div>
  </section>

  <section class="card ag-card" id="ag-section">
    <div class="ag-head-row">
      <div>
        <div class="step blue">Google Antigravity IDE Manager</div>
        <h2>Skills Currently Used in Google Antigravity IDE</h2>
      </div>
      <div class="ag-stats" id="ag-stats"></div>
    </div>
    <p class="hint">
      Scans Google Antigravity global skill folders (<code>~/.gemini/config/skills</code>, <code>~/.gemini/antigravity/skills</code>, <code>~/.gemini/antigravity-cli/skills</code>, <code>~/.gemini/skills</code>, and <code>~/.agents/skills</code>) plus <code>~/.gemini/config/skills.json</code>.
    </p>

    <div class="toolbar">
      <input class="ag-search" id="ag-search" type="search" placeholder="Filter Antigravity skills (e.g. remotion, reanimate)..." />
      <button class="btn-act active-tab" type="button" data-ag-filter="all">All</button>
      <button class="btn-act" type="button" data-ag-filter="active">Active</button>
      <button class="btn-act" type="button" data-ag-filter="disabled">Disabled</button>
      <button class="btn-act warn" id="btn-ag-disable-shown" type="button" disabled>Disable Shown</button>
      <button class="btn-act" id="btn-ag-refresh" type="button">↻ Refresh</button>
      <button class="btn-act" id="btn-ag-open-manifest" type="button">Open skills.json</button>
    </div>

    <div class="ws-row">
      <input class="ws-input" id="ag-workspace-input" type="text" placeholder="Optional: paste a project folder path to also inspect workspace .agents/skills" />
      <button class="btn-act" id="btn-ag-scan-ws" type="button">Scan Project</button>
    </div>

    <div class="banner err" id="ag-error"></div>
    <div class="ag-list" id="ag-list"></div>
    <div class="ag-footnote">
      After disabling or re-enabling skills, fully restart <strong>Google Antigravity IDE</strong> (or run <code>/skills reload</code> in Antigravity CLI) and check <strong>Settings → Antigravity Settings</strong>.
    </div>
  </section>

  <section class="card">
    <div class="step">Step 3 of 3 — Cloud Web Apps &amp; Claude Checklist</div>
    <h2>Enable in Claude.ai, Gemini, ChatGPT &amp; Grok Web</h2>
    <p class="hint">Cloud web apps store skills inside your online account (so no local installer can log in for you). Use the 1-click buttons below to reveal your cleaned ZIP or copy instructions.</p>
    <div class="toolbar">
      <button class="btn-act primary" id="btn-show-zip" type="button" disabled>📁 Show Ready-to-Upload ZIP</button>
      <button class="btn-act" id="btn-show-folder" type="button" disabled>📂 Show Unzipped Folder</button>
      <button class="btn-act" id="btn-copy-md" type="button" disabled>📋 Copy SKILL.md Instructions</button>
    </div>
    <div class="cloud-grid" id="cloud-grid"></div>
  </section>

  <section class="card" id="installed-card" style="display:none;">
    <div class="step">Shared Master Hub (~/.agents/skills)</div>
    <h2>Uninstall Shared Skills Completely</h2>
    <div class="installed-list" id="installed-list"></div>
  </section>
</div>

<div class="modal-backdrop" id="modal-backdrop">
  <div class="modal-win" id="modal-win"></div>
</div>

<div class="toast" id="toast"></div>

<script>
let currentZipB64 = null;
let currentSkillName = "my-skill";
let currentSkillMd = "";
let lastCleanZip = "";
let lastMasterDir = "";
let cloudAppsData = [];

let pwWindows = [];
const pwState = {};
let expandedPlatId = null;

let agData = null;
let agFilterMode = "all";
let agManifestPath = "";

const dropzone = document.getElementById("dropzone");
const fileInput = document.getElementById("file-input");
const sampleRow = document.getElementById("sample-row");
const btnLoadSample = document.getElementById("btn-load-sample");
const readyBox = document.getElementById("ready-box");
const skillNameEl = document.getElementById("skill-name");
const skillSourceEl = document.getElementById("skill-source");
const skillDescEl = document.getElementById("skill-desc");
const skillFilesEl = document.getElementById("skill-files");
const platGrid = document.getElementById("plat-grid");
const chkIgnoreAg = document.getElementById("chk-ignore-antigravity");
const cloudGrid = document.getElementById("cloud-grid");
const btnInstall = document.getElementById("btn-install");
const banner = document.getElementById("banner");
const btnShowZip = document.getElementById("btn-show-zip");
const btnShowFolder = document.getElementById("btn-show-folder");
const btnCopyMd = document.getElementById("btn-copy-md");
const installedCard = document.getElementById("installed-card");
const installedList = document.getElementById("installed-list");
const toastEl = document.getElementById("toast");

const pwGrid = document.getElementById("pw-grid");
const btnPwRefreshAll = document.getElementById("btn-pw-refresh-all");
const modalBackdrop = document.getElementById("modal-backdrop");
const modalWin = document.getElementById("modal-win");

const agStats = document.getElementById("ag-stats");
const agSearch = document.getElementById("ag-search");
const agList = document.getElementById("ag-list");
const agError = document.getElementById("ag-error");
const agWsInput = document.getElementById("ag-workspace-input");
const btnAgDisableShown = document.getElementById("btn-ag-disable-shown");
const btnAgRefresh = document.getElementById("btn-ag-refresh");
const btnAgOpenManifest = document.getElementById("btn-ag-open-manifest");
const btnAgScanWs = document.getElementById("btn-ag-scan-ws");

function toast(msg) {
  toastEl.textContent = msg;
  toastEl.style.display = "block";
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => { toastEl.style.display = "none"; }, 2800);
}

function escapeHtml(str) {
  return String(str || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function api(path, body = null) {
  const opts = body ? {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  } : { method: "GET" };
  const res = await fetch(path, opts);
  const data = await res.json();
  if (!res.ok || data.error) throw new Error(data.error || "Something went wrong");
  return data;
}

function syncIgnoreAntigravityCheckboxes() {
  const ignored = chkIgnoreAg.checked;
  ["antigravity", "gemini"].forEach(id => {
    const inp = platGrid.querySelector(`input[value="${id}"]`);
    if (!inp) return;
    const label = inp.closest(".plat");
    if (ignored) {
      inp.dataset.prevChecked = inp.checked ? "1" : "0";
      inp.checked = false;
      inp.disabled = true;
      if (label) label.classList.add("muted-locked");
    } else {
      inp.disabled = false;
      if (inp.dataset.prevChecked !== undefined) {
        inp.checked = inp.dataset.prevChecked === "1";
      }
      if (label) label.classList.remove("muted-locked");
    }
  });
}

chkIgnoreAg.addEventListener("change", syncIgnoreAntigravityCheckboxes);

function getPwState(platId) {
  if (!pwState[platId]) pwState[platId] = { query: "", filter: "all" };
  return pwState[platId];
}

function buildPlatformWindowElement(winData, isModal = false) {
  const st = getPwState(winData.id);
  const q = (st.query || "").trim().toLowerCase();
  const filtered = (winData.skills || []).filter(s => {
    if (st.filter === "active" && s.status !== "active") return false;
    if (st.filter === "disabled" && s.status !== "disabled") return false;
    if (q) {
      const hay = `${s.name} ${s.display_name} ${s.description} ${(s.sources || []).join(" ")}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });

  const activeInView = filtered.filter(x => x.status === "active");
  const disabledInView = filtered.filter(x => x.status === "disabled");

  const container = document.createElement("div");
  container.className = isModal ? "" : "pw-win";

  const detectedPill = winData.detected
    ? `<span class="pill green">Detected</span>`
    : `<span class="pill">Not Installed Yet</span>`;

  const actionRightBtn = isModal
    ? `<button class="btn-act" type="button" data-close-modal="1">✕ Close Window</button>`
    : `<button class="btn-act" type="button" data-expand="${winData.id}">⤢ Expand</button>`;

  container.innerHTML = `
    <div class="pw-titlebar">
      <div class="pw-left">
        <div class="traffic-dots"><span class="dot-r"></span><span class="dot-y"></span><span class="dot-g"></span></div>
        <span class="pw-dot-accent" style="background:${winData.accent};"></span>
        <div>
          <div class="pw-title">${escapeHtml(winData.name)}</div>
          <div class="pw-sub">${escapeHtml(winData.subtitle)}</div>
        </div>
      </div>
      <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
        ${detectedPill}
        <span class="pill green">${winData.summary.active} On</span>
        <span class="pill amber">${winData.summary.disabled} Off</span>
        ${actionRightBtn}
      </div>
    </div>
    <div class="pw-body">
      <div class="pw-controls">
        <input class="pw-search" type="search" value="${escapeHtml(st.query)}" placeholder="Search ${escapeHtml(winData.name)} skills..." data-pw-search="${winData.id}" />
        <button class="btn-act ${st.filter === "all" ? "active-tab" : ""}" type="button" data-pw-filter="all">All</button>
        <button class="btn-act ${st.filter === "active" ? "active-tab" : ""}" type="button" data-pw-filter="active">On</button>
        <button class="btn-act ${st.filter === "disabled" ? "active-tab" : ""}" type="button" data-pw-filter="disabled">Off</button>
        <button class="btn-act warn" type="button" data-pw-bulk="disable" ${activeInView.length === 0 ? "disabled" : ""}>Disable All</button>
        <button class="btn-act primary" type="button" data-pw-bulk="enable" ${disabledInView.length === 0 ? "disabled" : ""}>Enable All</button>
      </div>
      <div class="pw-list" data-pw-list="${winData.id}"></div>
    </div>
    <div class="pw-footer">
      <span>${escapeHtml(winData.cloud_note)}</span>
      <button class="btn-act" type="button" data-pw-reveal="${encodeURIComponent(winData.config_path || winData.primary_dir)}">Open Folder/Config</button>
    </div>
  `;

  const listEl = container.querySelector(`[data-pw-list="${winData.id}"]`);
  if (!filtered.length) {
    listEl.innerHTML = `<div class="ag-empty">${winData.skills.length ? "No skills match your filter." : `No local skills installed for ${escapeHtml(winData.name)} yet.`}</div>`;
  } else {
    filtered.forEach(sk => {
      const isOn = sk.status === "active";
      const row = document.createElement("div");
      row.className = "pw-skill-row" + (isOn ? "" : " is-disabled");

      const badges = [];
      (sk.sources || []).forEach(s => badges.push(`<span class="pill">${escapeHtml(s)}</span>`));
      (sk.stashed_sources || []).forEach(s => badges.push(`<span class="pill amber">Paused: ${escapeHtml(s)}</span>`));
      if (sk.config_disabled) badges.push(`<span class="pill amber">Config disabled</span>`);

      row.innerHTML = `
        <div class="pw-skill-info">
          <div class="pw-skill-head">
            <span class="pw-skill-name">${escapeHtml(sk.trigger)}</span>
          </div>
          ${sk.description ? `<div class="pw-skill-desc" title="${escapeHtml(sk.description)}">${escapeHtml(sk.description)}</div>` : ""}
          <div class="pw-skill-src">${badges.join("")}</div>
        </div>
        <label class="switch-wrap" title="${isOn ? "Disable" : "Enable"} ${escapeHtml(sk.name)} in ${escapeHtml(winData.name)}">
          <span class="switch-lbl ${isOn ? "on" : "off"}">${isOn ? "Enabled" : "Disabled"}</span>
          <span class="switch">
            <input type="checkbox" ${isOn ? "checked" : ""} data-skill-toggle="${escapeHtml(sk.name)}" />
            <span class="slider"></span>
          </span>
        </label>
      `;

      const toggleInput = row.querySelector("[data-skill-toggle]");
      toggleInput.addEventListener("change", async () => {
        const nextEnabled = toggleInput.checked;
        toggleInput.disabled = true;
        try {
          await api("/api/platforms/toggle", {
            platform: winData.id,
            name: sk.name,
            enabled: nextEnabled,
          });
          toast(`${nextEnabled ? "Enabled" : "Disabled"} ${sk.name} in ${winData.name}`);
          await refreshAllSkillViews();
        } catch (err) {
          toggleInput.checked = !nextEnabled;
          toggleInput.disabled = false;
          toast("Error: " + err.message);
        }
      });

      listEl.appendChild(row);
    });
  }

  const searchInp = container.querySelector(`[data-pw-search="${winData.id}"]`);
  searchInp.addEventListener("input", () => {
    getPwState(winData.id).query = searchInp.value;
    const pos = searchInp.selectionStart;
    renderPlatformWindows();
    const selector = isModal
      ? `#modal-win [data-pw-search="${winData.id}"]`
      : `#pw-grid [data-pw-search="${winData.id}"]`;
    const fresh = document.querySelector(selector);
    if (fresh) {
      fresh.focus();
      try { fresh.setSelectionRange(pos, pos); } catch (_) {}
    }
  });

  container.querySelectorAll("[data-pw-filter]").forEach(btn => {
    btn.addEventListener("click", () => {
      getPwState(winData.id).filter = btn.dataset.pwFilter;
      renderPlatformWindows();
    });
  });

  container.querySelectorAll("[data-pw-bulk]").forEach(btn => {
    btn.addEventListener("click", async () => {
      const enableFlag = btn.dataset.pwBulk === "enable";
      const targets = (enableFlag ? disabledInView : activeInView).map(x => x.name);
      if (!targets.length) return;
      if (!confirm(`${enableFlag ? "Enable" : "Disable"} ${targets.length} skill(s) for ${winData.name}?\n\n${targets.join(", ")}`)) return;
      btn.disabled = true;
      try {
        await api("/api/platforms/bulk-toggle", {
          platform: winData.id,
          names: targets,
          enabled: enableFlag,
        });
        toast(`${enableFlag ? "Enabled" : "Disabled"} ${targets.length} skill(s) in ${winData.name}`);
        await refreshAllSkillViews();
      } catch (err) {
        toast("Error: " + err.message);
        btn.disabled = false;
      }
    });
  });

  const expandBtn = container.querySelector("[data-expand]");
  if (expandBtn) {
    expandBtn.addEventListener("click", () => {
      expandedPlatId = winData.id;
      modalBackdrop.classList.add("open");
      renderPlatformWindows();
    });
  }

  const closeModalBtn = container.querySelector("[data-close-modal]");
  if (closeModalBtn) {
    closeModalBtn.addEventListener("click", () => {
      expandedPlatId = null;
      modalBackdrop.classList.remove("open");
    });
  }

  const revBtn = container.querySelector("[data-pw-reveal]");
  if (revBtn) {
    revBtn.addEventListener("click", () => {
      api("/api/reveal", { path: decodeURIComponent(revBtn.dataset.pwReveal) })
        .then(r => toast(r.message || "Opened"))
        .catch(e => toast(e.message));
    });
  }

  return container;
}

function renderPlatformWindows() {
  pwGrid.innerHTML = "";
  pwWindows.forEach(w => {
    pwGrid.appendChild(buildPlatformWindowElement(w, false));
  });
  if (expandedPlatId) {
    const found = pwWindows.find(w => w.id === expandedPlatId);
    if (found) {
      modalWin.innerHTML = "";
      modalWin.appendChild(buildPlatformWindowElement(found, true));
    }
  }
}

modalBackdrop.addEventListener("click", e => {
  if (e.target === modalBackdrop) {
    expandedPlatId = null;
    modalBackdrop.classList.remove("open");
  }
});

async function refreshPlatformWindows() {
  const res = await api("/api/platforms/skills");
  pwWindows = res.windows || [];
  renderPlatformWindows();
}

btnPwRefreshAll.addEventListener("click", () => {
  refreshPlatformWindows().then(() => toast("Refreshed all 5 AI platform windows")).catch(e => toast(e.message));
});

function getFilteredAgSkills() {
  if (!agData || !agData.skills) return [];
  const q = (agSearch.value || "").trim().toLowerCase();
  return agData.skills.filter(s => {
    if (agFilterMode === "active" && s.status !== "active") return false;
    if (agFilterMode === "disabled" && s.status !== "disabled") return false;
    if (q) {
      const hay = `${s.name} ${s.display_name} ${s.description} ${(s.active_sources || []).join(" ")}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
}

function renderAntigravitySection() {
  if (!agData) return;
  agManifestPath = agData.manifest_path || "";

  if (agData.manifest_error) {
    agError.style.display = "block";
    agError.textContent = agData.manifest_error;
  } else {
    agError.style.display = "none";
  }

  const s = agData.summary || { active: 0, disabled: 0, approx_active_tokens: 0 };
  agStats.innerHTML = `
    <span class="pill green">${s.active} Active</span>
    <span class="pill amber">${s.disabled} Disabled</span>
    <span class="pill blue">~${s.approx_active_tokens.toLocaleString()} est. tokens</span>
  `;

  const filtered = getFilteredAgSkills();
  const activeFiltered = filtered.filter(x => x.status === "active");
  btnAgDisableShown.disabled = activeFiltered.length === 0;
  btnAgDisableShown.textContent = activeFiltered.length > 0
    ? `Disable Shown (${activeFiltered.length})`
    : "Disable Shown";

  if (!filtered.length) {
    agList.innerHTML = `<div class="ag-empty">No matching skills found in Google Antigravity IDE folders.</div>`;
    return;
  }

  agList.innerHTML = "";
  filtered.forEach(item => {
    const isActive = item.status === "active";
    const row = document.createElement("div");
    row.className = "ag-row" + (isActive ? "" : " is-disabled");

    const sourceChips = [];
    (item.active_sources || []).forEach(src => sourceChips.push(`<span class="pill">${escapeHtml(src)}</span>`));
    (item.stashed_sources || []).forEach(src => sourceChips.push(`<span class="pill amber">Paused from ${escapeHtml(src)}</span>`));
    if (item.in_exclude_manifest) sourceChips.push(`<span class="pill amber">skills.json exclude</span>`);

    const tokPill = item.approx_tokens ? `<span class="pill">~${item.approx_tokens} tok</span>` : "";
    const statusPill = isActive ? `<span class="pill green">Active</span>` : `<span class="pill amber">Disabled</span>`;

    row.innerHTML = `
      <div class="ag-row-main">
        <div class="ag-row-top">
          <span class="ag-skill-name">/${escapeHtml(item.name)}</span>
          ${statusPill}
          ${tokPill}
        </div>
        ${item.description ? `<div class="ag-desc" title="${escapeHtml(item.description)}">${escapeHtml(item.description)}</div>` : ""}
        ${item.note ? `<div class="plat-sub" style="color:#fcd34d;">${escapeHtml(item.note)}</div>` : ""}
        <div class="ag-chips">${sourceChips.join("")}</div>
      </div>
      <div>
        <button class="btn-act ${isActive ? "warn" : "primary"}" type="button" data-toggle="${escapeHtml(item.name)}" data-enable="${isActive ? "0" : "1"}">
          ${isActive ? "Disable in Antigravity" : "Enable in Antigravity"}
        </button>
      </div>
    `;

    row.querySelector("[data-toggle]").addEventListener("click", async (e) => {
      const btn = e.currentTarget;
      const skillName = btn.dataset.toggle;
      const enableFlag = btn.dataset.enable === "1";
      btn.disabled = true;
      try {
        await api("/api/antigravity/toggle", { name: skillName, enabled: enableFlag });
        toast(enableFlag ? `Enabled /${skillName} in Antigravity` : `Disabled /${skillName} in Antigravity`);
        await refreshAllSkillViews();
      } catch (err) {
        toast("Error: " + err.message);
        btn.disabled = false;
      }
    });

    agList.appendChild(row);
  });
}

async function refreshAntigravity() {
  const ws = (agWsInput.value || "").trim();
  const qs = ws ? `?workspace=${encodeURIComponent(ws)}` : "";
  try {
    agData = await api(`/api/antigravity/skills${qs}`);
    renderAntigravitySection();
  } catch (err) {
    agError.style.display = "block";
    agError.textContent = err.message;
  }
}

async function refreshAllSkillViews() {
  await Promise.all([refreshPlatformWindows(), refreshAntigravity()]);
}

document.querySelectorAll("[data-ag-filter]").forEach(btn => {
  btn.addEventListener("click", () => {
    agFilterMode = btn.dataset.agFilter;
    document.querySelectorAll("[data-ag-filter]").forEach(b => b.classList.remove("active-tab"));
    btn.classList.add("active-tab");
    renderAntigravitySection();
  });
});

agSearch.addEventListener("input", renderAntigravitySection);
btnAgRefresh.addEventListener("click", () => refreshAntigravity().then(() => toast("Refreshed Antigravity skills")));
btnAgScanWs.addEventListener("click", () => refreshAntigravity().then(() => toast("Scanned workspace & global Antigravity folders")));
btnAgOpenManifest.addEventListener("click", () => {
  if (agManifestPath) {
    api("/api/reveal", { path: agManifestPath }).then(() => toast("Opened skills.json location")).catch(e => toast(e.message));
  }
});

btnAgDisableShown.addEventListener("click", async () => {
  const activeFiltered = getFilteredAgSkills().filter(x => x.status === "active");
  if (!activeFiltered.length) return;
  const names = activeFiltered.map(x => x.name);
  if (!confirm(`Disable ${names.length} skill(s) in Google Antigravity IDE?\n\n${names.join(", ")}`)) return;
  btnAgDisableShown.disabled = true;
  try {
    await api("/api/antigravity/bulk-toggle", { names, enabled: false });
    toast(`Disabled ${names.length} skill(s) in Antigravity IDE`);
    await refreshAllSkillViews();
  } catch (err) {
    toast("Error: " + err.message);
    btnAgDisableShown.disabled = false;
  }
});

function renderCloudCards(skillSlug) {
  const slug = skillSlug || "my-skill";
  cloudGrid.innerHTML = "";
  cloudAppsData.forEach(c => {
    const card = document.createElement("div");
    card.className = "cloud-card" + (c.id === "claude-web" ? " featured" : "");
    const badge = (c.badge_template || "").replaceAll("{skill}", slug);
    const callout = (c.highlight_box || "").replaceAll("{skill}", slug);
    const calloutHtml = callout ? `<div class="callout">${callout}</div>` : "";
    const resolvedSteps = c.steps.map(s => s.replaceAll("{skill}", slug));
    const stepsHtml = c.id === "claude-web"
      ? `<div class="check-list">${resolvedSteps.map((s, idx) => `<label class="cloud-check"><input type="checkbox" /><span><strong>${idx + 1}.</strong> ${s}</span></label>`).join("")}</div>`
      : `<ol class="cloud-steps">${resolvedSteps.map(s => `<li>${s}</li>`).join("")}</ol>`;

    card.innerHTML = `
      <div>
        <div class="cloud-head">
          <span class="cloud-title">${c.name}</span>
          <span class="pill green">${badge}</span>
        </div>
        ${calloutHtml}
        ${stepsHtml}
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <a class="btn-act primary" href="${c.url}" target="_blank" rel="noopener">${c.button_label}</a>
        <button class="btn-act" type="button" data-reveal-kind="${c.reveal}">${c.reveal === "zip" ? "Show ZIP" : "Show Folder"}</button>
      </div>
    `;
    card.querySelector("[data-reveal-kind]").addEventListener("click", () => {
      const target = c.reveal === "zip" ? lastCleanZip : lastMasterDir;
      if (!target) {
        toast("Click the green Install button in Step 2 first!");
        return;
      }
      api("/api/reveal", { path: target }).then(() => toast("Opened file location")).catch(e => toast(e.message));
    });
    cloudGrid.appendChild(card);
  });
}

function setLoadedSkill(skill, label) {
  currentSkillName = skill.name;
  readyBox.classList.add("show");
  skillNameEl.textContent = "/" + skill.name;
  skillSourceEl.textContent = label;
  skillDescEl.textContent = skill.description;
  currentSkillMd = skill.skill_md || "";
  btnCopyMd.disabled = !currentSkillMd;
  skillFilesEl.innerHTML = "";
  skill.files.forEach(f => {
    const s = document.createElement("span");
    s.className = "pill";
    s.textContent = f;
    skillFilesEl.appendChild(s);
  });
  btnInstall.textContent = `Install "/${skill.name}" into All Selected Apps`;
  btnInstall.disabled = false;
  renderCloudCards(skill.name);
}

function renderInstalled(items) {
  if (!items || !items.length) {
    installedCard.style.display = "none";
    return;
  }
  installedCard.style.display = "block";
  installedList.innerHTML = "";
  items.forEach(item => {
    const row = document.createElement("div");
    row.className = "inst-row";
    row.innerHTML = `
      <div><strong>/${escapeHtml(item.name)}</strong><div class="plat-sub">${escapeHtml(item.path)}</div></div>
      <div style="display:flex;gap:7px;flex-wrap:wrap;">
        <button class="btn-act" data-act="zip">Show ZIP</button>
        <button class="btn-act" data-act="copy">Copy Instructions</button>
        <button class="btn-act danger" data-act="remove">Uninstall Everywhere</button>
      </div>
    `;
    row.querySelector('[data-act="zip"]').addEventListener("click", () => {
      api("/api/reveal", { path: item.zip }).then(() => toast("Highlighted ZIP file")).catch(e => toast(e.message));
    });
    row.querySelector('[data-act="copy"]').addEventListener("click", async () => {
      await navigator.clipboard.writeText(item.skill_md || "");
      toast(`Copied /${item.name} instructions!`);
    });
    row.querySelector('[data-act="remove"]').addEventListener("click", async () => {
      if (!confirm(`Uninstall /${item.name} from ALL local AI apps?`)) return;
      await api("/api/uninstall", { name: item.name });
      toast(`Removed /${item.name}`);
      const st = await api("/api/status");
      renderInstalled(st.installed);
      await refreshAllSkillViews();
    });
    installedList.appendChild(row);
  });
}

async function boot() {
  const data = await api("/api/status");
  cloudAppsData = data.cloud_apps;

  platGrid.innerHTML = "";
  data.platforms.forEach(p => {
    const label = document.createElement("label");
    label.className = "plat";
    const checked = p.master || p.detected || p.default_checked;
    const foundBadge = p.detected ? `<span class="pill green" style="margin-left:5px;">Found</span>` : "";
    const attr = p.master ? "disabled checked" : (checked ? "checked" : "");
    label.innerHTML = `
      <input type="checkbox" value="${p.id}" ${attr} />
      <div>
        <div class="plat-title">${p.short}${foundBadge}</div>
        <div class="plat-sub">${p.name}</div>
      </div>
    `;
    platGrid.appendChild(label);
  });

  renderCloudCards(currentSkillName);
  renderInstalled(data.installed);
  await refreshAllSkillViews();

  if (data.installed && data.installed.length) {
    lastCleanZip = data.installed[0].zip;
    lastMasterDir = data.installed[0].path;
    btnShowZip.disabled = false;
    btnShowFolder.disabled = false;
  }

  if (data.has_sample) sampleRow.style.display = "flex";
  if (data.preloaded_skill) {
    currentZipB64 = "__PRELOADED__";
    setLoadedSkill(data.preloaded_skill, data.preloaded_label || "Pre-loaded ZIP");
  }
}

async function handleFile(file) {
  if (!file || !file.name.toLowerCase().endsWith(".zip")) {
    banner.className = "banner err";
    banner.textContent = "Please choose a .zip skill file.";
    return;
  }
  banner.className = "banner";
  const bytes = new Uint8Array(await file.arrayBuffer());
  let bin = "";
  for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
  const b64 = btoa(bin);
  try {
    const info = await api("/api/inspect", { zip_base64: b64 });
    currentZipB64 = b64;
    setLoadedSkill(info.skill, file.name);
    toast(`Loaded /${info.skill.name}`);
  } catch (err) {
    banner.className = "banner err";
    banner.textContent = err.message;
  }
}

btnLoadSample.addEventListener("click", async () => {
  try {
    const info = await api("/api/load-sample", {});
    currentZipB64 = "__SAMPLE__";
    setLoadedSkill(info.skill, "examples/hello-skill.zip");
    toast(`Loaded /${info.skill.name}`);
  } catch (err) {
    banner.className = "banner err";
    banner.textContent = err.message;
  }
});

dropzone.addEventListener("click", () => fileInput.click());
fileInput.addEventListener("change", () => handleFile(fileInput.files[0]));
dropzone.addEventListener("dragover", e => { e.preventDefault(); dropzone.classList.add("dragover"); });
dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
dropzone.addEventListener("drop", e => {
  e.preventDefault();
  dropzone.classList.remove("dragover");
  if (e.dataTransfer.files.length) handleFile(e.dataTransfer.files[0]);
});

btnInstall.addEventListener("click", async () => {
  if (!currentZipB64) return;
  btnInstall.disabled = true;
  banner.className = "banner";
  const selected = Array.from(platGrid.querySelectorAll("input:checked")).map(i => i.value);
  const ignoreAg = chkIgnoreAg.checked;
  try {
    const payload = { platforms: selected, ignore_antigravity: ignoreAg };
    if (currentZipB64 === "__PRELOADED__") payload.use_preloaded = true;
    else if (currentZipB64 === "__SAMPLE__") payload.use_sample = true;
    else payload.zip_base64 = currentZipB64;

    const res = await api("/api/install", payload);
    lastCleanZip = res.clean_zip;
    lastMasterDir = res.master_dir;
    currentSkillMd = res.skill.skill_md || currentSkillMd;
    btnShowZip.disabled = false;
    btnShowFolder.disabled = false;
    btnCopyMd.disabled = !currentSkillMd;

    const listHtml = res.results.map(r => {
      const cls = r.status === "ignored" ? "code-cmd ignored" : "code-cmd";
      const icon = r.status === "ignored" ? "⊘" : "✓";
      return `<li><span><strong>${icon} ${escapeHtml(r.full_name)}</strong><div class="plat-sub">${escapeHtml(r.detail)}</div></span><span class="${cls}">${escapeHtml(r.invoke)}</span></li>`;
    }).join("");

    banner.className = "banner ok";
    banner.innerHTML = `
      <strong>All done! "/${escapeHtml(res.skill.name)}" is installed locally!</strong>
      <div class="plat-sub" style="margin-top:3px;">${res.ignored_in_antigravity ? "Excluded from Google Antigravity IDE and installed for your other selected apps." : "Open a fresh chat (or run the reload command shown below) in your local AI apps."}</div>
      <ul class="res-list">${listHtml}</ul>
    `;
    toast(`Installed /${res.skill.name} locally!`);
    const st = await api("/api/status");
    renderInstalled(st.installed);
    await refreshAllSkillViews();
  } catch (err) {
    banner.className = "banner err";
    banner.textContent = "Install failed: " + err.message;
  } finally {
    btnInstall.disabled = false;
  }
});

btnShowZip.addEventListener("click", () => {
  if (lastCleanZip) api("/api/reveal", { path: lastCleanZip }).then(() => toast("Highlighted ZIP file")).catch(e => toast(e.message));
});
btnShowFolder.addEventListener("click", () => {
  if (lastMasterDir) api("/api/reveal", { path: lastMasterDir }).then(() => toast("Opened skill folder")).catch(e => toast(e.message));
});
btnCopyMd.addEventListener("click", async () => {
  if (!currentSkillMd) return;
  await navigator.clipboard.writeText(currentSkillMd);
  toast("Copied SKILL.md instructions to clipboard!");
});
document.getElementById("btn-quit").addEventListener("click", async () => {
  try { await api("/api/shutdown", {}); } catch (_) {}
  document.body.innerHTML = '<div style="max-width:460px;margin:18vh auto;text-align:center;color:#f5f8fd;font-family:sans-serif;"><h2>Installer Closed</h2><p style="color:#9aa7bd;margin-top:8px;">You can close this browser tab now.</p></div>';
});

boot();
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def send_json(self, payload, status=200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path

        if path in ("/", "/index.html"):
            body = INDEX_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if path in ("/favicon.svg", "/icon.svg"):
            body = APP_ICON_SVG.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "image/svg+xml; charset=utf-8")
            self.send_header("Cache-Control", "public, max-age=3600")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if path == "/api/ping":
            self.send_json({"ok": True, "version": "1.3.0"})
            return

        if path == "/api/status":
            home = get_home()
            plats = [
                {
                    "id": p["id"],
                    "name": p["name"],
                    "short": p["short"],
                    "master": p["master"],
                    "default_checked": p["default_checked"],
                    "detected": p["detected_override"] if p["detected_override"] is not None else p["detect_dir"].exists(),
                }
                for p in get_platforms(home)
            ]
            preloaded_skill = None
            preloaded_label = None
            if PRELOAD_ZIP and PRELOAD_ZIP.exists():
                try:
                    info = validate_and_inspect_zip(PRELOAD_ZIP.read_bytes())
                    preloaded_skill = {
                        "name": info["name"],
                        "description": info["description"],
                        "file_count": info["file_count"],
                        "files": info["files"],
                        "skill_md": info["skill_md"],
                    }
                    preloaded_label = PRELOAD_ZIP.name
                except Exception:
                    preloaded_skill = None
            self.send_json({
                "platforms": plats,
                "cloud_apps": CLOUD_APPS,
                "preloaded_skill": preloaded_skill,
                "preloaded_label": preloaded_label,
                "has_sample": find_sample_zip() is not None,
                "installed": list_installed_skills(),
            })
            return

        if path == "/api/platforms/skills":
            self.send_json(scan_all_platform_windows(get_home()))
            return

        if path == "/api/antigravity/skills":
            qs = urllib.parse.parse_qs(parsed_url.query)
            ws_raw = (qs.get("workspace") or [""])[0].strip()
            ws_dir = Path(ws_raw) if ws_raw else None
            if ws_dir and not ws_dir.expanduser().exists():
                self.send_json({"error": f"Workspace folder not found: {ws_raw}"}, status=400)
                return
            self.send_json(scan_antigravity_skills(get_home(), workspace_dir=ws_dir))
            return

        self.send_json({"error": "Not found"}, status=404)

    def do_POST(self):
        try:
            body = self.read_json()
        except Exception:
            self.send_json({"error": "Invalid JSON body"}, status=400)
            return

        if self.path == "/api/inspect":
            try:
                raw = base64.b64decode(body.get("zip_base64", ""))
                info = validate_and_inspect_zip(raw)
                self.send_json({
                    "ok": True,
                    "skill": {
                        "name": info["name"],
                        "description": info["description"],
                        "file_count": info["file_count"],
                        "files": info["files"],
                        "skill_md": info["skill_md"],
                    },
                })
            except Exception as exc:
                self.send_json({"error": str(exc)}, status=400)
            return

        if self.path == "/api/load-sample":
            sample = find_sample_zip()
            if not sample:
                self.send_json({"error": "Sample skill ZIP not found."}, status=404)
                return
            try:
                info = validate_and_inspect_zip(sample.read_bytes())
                self.send_json({
                    "ok": True,
                    "skill": {
                        "name": info["name"],
                        "description": info["description"],
                        "file_count": info["file_count"],
                        "files": info["files"],
                        "skill_md": info["skill_md"],
                    },
                })
            except Exception as exc:
                self.send_json({"error": str(exc)}, status=400)
            return

        if self.path == "/api/install":
            try:
                if body.get("use_preloaded"):
                    if not (PRELOAD_ZIP and PRELOAD_ZIP.exists()):
                        raise ValueError("Pre-loaded ZIP not found. Please drop a .zip file.")
                    raw = PRELOAD_ZIP.read_bytes()
                elif body.get("use_sample"):
                    sample = find_sample_zip()
                    if not sample:
                        raise ValueError("Sample skill ZIP not found.")
                    raw = sample.read_bytes()
                else:
                    raw = base64.b64decode(body.get("zip_base64", ""))
                self.send_json(install_skill(
                    raw,
                    body.get("platforms", []),
                    ignore_antigravity=bool(body.get("ignore_antigravity", False)),
                ))
            except Exception as exc:
                self.send_json({"error": str(exc)}, status=400)
            return

        if self.path == "/api/platforms/toggle":
            try:
                res = set_platform_skill_state(
                    get_home(),
                    body.get("platform", ""),
                    body.get("name", ""),
                    enabled=bool(body.get("enabled", False)),
                )
                self.send_json(res)
            except Exception as exc:
                self.send_json({"error": str(exc)}, status=400)
            return

        if self.path == "/api/platforms/bulk-toggle":
            try:
                plat_id = body.get("platform", "")
                names = body.get("names", [])
                enabled = bool(body.get("enabled", False))
                if not isinstance(names, list) or not names:
                    raise ValueError("Provide a non-empty list of skill names.")
                home = get_home()
                results = [set_platform_skill_state(home, plat_id, n, enabled=enabled) for n in names]
                self.send_json({"ok": True, "platform": plat_id, "count": len(results), "results": results})
            except Exception as exc:
                self.send_json({"error": str(exc)}, status=400)
            return

        if self.path == "/api/antigravity/toggle":
            try:
                res = set_antigravity_skill_state(
                    get_home(),
                    body.get("name", ""),
                    enabled=bool(body.get("enabled", False)),
                )
                self.send_json(res)
            except Exception as exc:
                self.send_json({"error": str(exc)}, status=400)
            return

        if self.path == "/api/antigravity/bulk-toggle":
            try:
                names = body.get("names", [])
                enabled = bool(body.get("enabled", False))
                if not isinstance(names, list) or not names:
                    raise ValueError("Provide a non-empty list of skill names.")
                home = get_home()
                results = [set_antigravity_skill_state(home, n, enabled=enabled) for n in names]
                self.send_json({"ok": True, "count": len(results), "results": results})
            except Exception as exc:
                self.send_json({"error": str(exc)}, status=400)
            return

        if self.path == "/api/uninstall":
            try:
                self.send_json(uninstall_skill(body.get("name", "")))
            except Exception as exc:
                self.send_json({"error": str(exc)}, status=400)
            return

        if self.path == "/api/reveal":
            ok, msg = reveal_in_file_manager(body.get("path", ""))
            self.send_json({"ok": ok, "message": msg}, status=200 if ok else 400)
            return

        if self.path == "/api/shutdown":
            self.send_json({"ok": True})
            threading.Thread(target=self.server.shutdown, daemon=True).start()
            return

        self.send_json({"error": "Not found"}, status=404)


def run_server(open_browser=True, port=0):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    actual_port = server.server_address[1]
    url = f"http://127.0.0.1:{actual_port}/"
    try:
        STATE_FILE.write_text(json.dumps({"pid": os.getpid(), "url": url}) + "\n", encoding="utf-8")
    except OSError:
        pass
    if open_browser:
        threading.Timer(0.35, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        try:
            if STATE_FILE.exists():
                cur = json.loads(STATE_FILE.read_text(encoding="utf-8"))
                if cur.get("pid") == os.getpid():
                    STATE_FILE.unlink()
        except Exception:
            pass


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args:
        candidate = Path(args[0]).expanduser().resolve()
        if candidate.exists() and candidate.suffix.lower() == ".zip":
            PRELOAD_ZIP = candidate
    run_server(open_browser="--no-browser" not in sys.argv)
