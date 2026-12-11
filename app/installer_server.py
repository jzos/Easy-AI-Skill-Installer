#!/usr/bin/env python3
"""Easy AI Skill Installer v1.1 — Zero-Dependency Visual GUI for macOS, Windows & Linux.

Runs 100% locally on 127.0.0.1 with zero external Python packages.
- Drag & drop ANY agentskills.io SKILL.md .zip package (or pass a .zip path via CLI).
- Installs a single master copy to ~/.agents/skills/<skill-name>/ and automatically
  links/syncs Hermes Agent, Claude Code, Google Antigravity IDE, Gemini CLI,
  Grok Build, Cursor, Windsurf, and Goose.
- Optional "Ignore in Google Antigravity IDE" checkbox during install (writes
  ~/.gemini/config/skills.json exclude entry and skips Antigravity/Gemini paths).
- Dedicated "Google Antigravity IDE — Active & Disabled Skills" section to inspect
  currently loaded Antigravity skills and disable or re-enable them non-destructively.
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
    return [
        {
            "id": "agents",
            "name": "Universal Shared Hub (Codex CLI, Gemini CLI, Cursor, VS Code/Copilot)",
            "short": "Universal Hub (~/.agents)",
            "detect_dir": home / ".agents",
            "detected_override": None,
            "skills_dir": home / ".agents" / "skills",
            "master": True,
            "default_checked": True,
            "invoke": "$skill-name (Codex) / /skill-name",
            "reload_hint": "Restart CLI or IDE if already open",
        },
        {
            "id": "hermes",
            "name": "Hermes Agent (Nous Research)",
            "short": "Hermes Agent",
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
            "name": "Claude Code (Local CLI / VS Code)",
            "short": "Claude Code",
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
            "name": "Gemini CLI (~/.gemini/skills)",
            "short": "Gemini CLI",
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
            "name": "Grok Build (xAI Local Agent)",
            "short": "Grok Build",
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
        {
            "id": "ag_config",
            "label": "~/.gemini/config/skills",
            "path": home / ".gemini" / "config" / "skills",
            "direct_ag": True,
            "shared_hub": False,
        },
        {
            "id": "ag_ide",
            "label": "~/.gemini/antigravity/skills",
            "path": home / ".gemini" / "antigravity" / "skills",
            "direct_ag": True,
            "shared_hub": False,
        },
        {
            "id": "ag_cli",
            "label": "~/.gemini/antigravity-cli/skills",
            "path": home / ".gemini" / "antigravity-cli" / "skills",
            "direct_ag": True,
            "shared_hub": False,
        },
        {
            "id": "gemini_shared",
            "label": "~/.gemini/skills",
            "path": home / ".gemini" / "skills",
            "direct_ag": True,
            "shared_hub": False,
        },
        {
            "id": "agents_hub",
            "label": "~/.agents/skills",
            "path": home / ".agents" / "skills",
            "direct_ag": False,
            "shared_hub": True,
        },
    ]
    if workspace_dir:
        ws = workspace_dir.expanduser().resolve()
        if ws.exists() and ws.is_dir():
            sources.append({
                "id": "ws_agents",
                "label": f"{ws.name}/.agents/skills",
                "path": ws / ".agents" / "skills",
                "direct_ag": False,
                "shared_hub": False,
                "workspace": True,
            })
            sources.append({
                "id": "ws_agent_legacy",
                "label": f"{ws.name}/.agent/skills",
                "path": ws / ".agent" / "skills",
                "direct_ag": False,
                "shared_hub": False,
                "workspace": True,
            })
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
    p = get_antigravity_manifest_path(home)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return p


def read_stash_manifest(home: Path) -> dict:
    p = get_antigravity_stash_manifest_path(home)
    if not p.exists():
        return {}
    try:
        data = json.loads(p.read_text(encoding="utf-8", errors="replace"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def write_stash_manifest(home: Path, data: dict) -> None:
    p = get_antigravity_stash_manifest_path(home)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def validate_skill_folder_name(skill_name: str) -> str:
    clean = (skill_name or "").strip()
    if not clean or "/" in clean or "\\" in clean or clean in (".", "..") or ".." in clean:
        raise ValueError(f"Invalid skill name: {skill_name!r}")
    return clean


def estimate_skill_tokens(skill_dir: Path, name: str, description: str) -> int:
    # Antigravity loads skill metadata (name + description + header overhead) into context
    base_chars = len(name) + len(description)
    md = skill_dir / "SKILL.md"
    if base_chars == 0 and md.exists():
        try:
            text = md.read_text(encoding="utf-8", errors="ignore")[:800]
            base_chars = len(text)
        except OSError:
            pass
    return max(20, int(round(base_chars / 3.6)) + 16)


def is_same_resolved_dir(a: Path, b: Path) -> bool:
    try:
        return a.exists() and b.exists() and a.resolve() == b.resolve()
    except OSError:
        return False


def set_antigravity_skill_state(home: Path, skill_name: str, enabled: bool) -> dict:
    """Enable or disable a skill specifically for Google Antigravity IDE.

    Non-destructive:
    - Disabling adds the skill to ~/.gemini/config/skills.json ("exclude") AND
      moves/records any direct copies/symlinks inside Antigravity/Gemini-specific
      folders (~/.gemini/config/skills, ~/.gemini/antigravity/skills,
      ~/.gemini/antigravity-cli/skills, ~/.gemini/skills) into
      ~/.gemini/.antigravity-disabled/ so Antigravity cannot bypass skills.json.
      Never modifies ~/.agents/skills, ~/.hermes/skills, ~/.claude/skills, etc.
    - Enabling removes the skill from ~/.gemini/config/skills.json ("exclude") AND
      restores any stashed Antigravity folders/symlinks.
    """
    skill_name = validate_skill_folder_name(skill_name)
    manifest = read_antigravity_manifest(home)
    excludes = [x for x in manifest.get("exclude", []) if isinstance(x, str)]
    stash = read_stash_manifest(home)
    agents_skills_dir = home / ".agents" / "skills"
    actions = []

    if not enabled:
        if skill_name not in excludes:
            excludes.append(skill_name)
            excludes = sorted(set(excludes))
            manifest["exclude"] = excludes
            write_antigravity_manifest(home, manifest)
            actions.append("Added to ~/.gemini/config/skills.json exclude list")
        else:
            actions.append("Already listed in ~/.gemini/config/skills.json exclude list")

        skill_stash_entries = list(stash.get(skill_name, []))
        for src in get_antigravity_sources(home):
            if not src.get("direct_ag"):
                continue
            parent = src["path"]
            # Safety guard: if user symlinked the entire folder to ~/.agents/skills, never touch master files!
            if is_same_resolved_dir(parent, agents_skills_dir):
                continue
            item = parent / skill_name
            if not (item.exists() or item.is_symlink()):
                continue

            if item.is_symlink():
                link_target = os.readlink(item)
                item.unlink()
                skill_stash_entries = [
                    e for e in skill_stash_entries
                    if e.get("original_path") != str(item)
                ]
                skill_stash_entries.append({
                    "kind": "symlink",
                    "source_id": src["id"],
                    "source_label": src["label"],
                    "original_path": str(item),
                    "target": link_target,
                })
                actions.append(f"Paused symlink in {src['label']}")
            elif item.is_dir():
                stash_dst = get_antigravity_stash_dir(home) / src["id"] / skill_name
                stash_dst.parent.mkdir(parents=True, exist_ok=True)
                if stash_dst.exists():
                    shutil.rmtree(stash_dst)
                shutil.move(str(item), str(stash_dst))
                skill_stash_entries = [
                    e for e in skill_stash_entries
                    if e.get("original_path") != str(item)
                ]
                skill_stash_entries.append({
                    "kind": "dir",
                    "source_id": src["id"],
                    "source_label": src["label"],
                    "original_path": str(item),
                    "stash_path": str(stash_dst),
                })
                actions.append(f"Stashed folder from {src['label']} (reversible)")

        if skill_stash_entries:
            stash[skill_name] = skill_stash_entries
            write_stash_manifest(home, stash)

        return {"ok": True, "skill": skill_name, "enabled": False, "actions": actions}

    # Re-enabling
    if skill_name in excludes:
        excludes = [x for x in excludes if x != skill_name]
        if excludes:
            manifest["exclude"] = excludes
        else:
            manifest.pop("exclude", None)
        write_antigravity_manifest(home, manifest)
        actions.append("Removed from ~/.gemini/config/skills.json exclude list")

    restored_any = False
    entries = stash.pop(skill_name, [])
    for entry in entries:
        orig = Path(entry["original_path"])
        orig.parent.mkdir(parents=True, exist_ok=True)
        if orig.exists() or orig.is_symlink():
            continue
        if entry.get("kind") == "symlink":
            target = entry.get("target", "")
            if target:
                try:
                    os.symlink(target, orig, target_is_directory=True)
                    restored_any = True
                    actions.append(f"Restored symlink in {entry.get('source_label', orig.parent)}")
                except OSError:
                    target_path = Path(target)
                    if target_path.exists() and target_path.is_dir():
                        shutil.copytree(target_path, orig)
                        restored_any = True
                        actions.append(f"Restored copy in {entry.get('source_label', orig.parent)}")
        elif entry.get("kind") == "dir":
            stash_path = Path(entry.get("stash_path", ""))
            if stash_path.exists():
                shutil.move(str(stash_path), str(orig))
                restored_any = True
                actions.append(f"Restored folder to {entry.get('source_label', orig.parent)}")

    if entries:
        write_stash_manifest(home, stash)

    if not actions and not restored_any:
        actions.append("Already enabled for Antigravity IDE")

    return {"ok": True, "skill": skill_name, "enabled": True, "actions": actions}


def scan_antigravity_skills(home: Path, workspace_dir: Path | None = None) -> dict:
    """Discover all skills visible to or disabled in Google Antigravity IDE."""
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

    # 1. Scan active directories
    seen_resolved_dirs = set()
    for src in get_antigravity_sources(home, workspace_dir=workspace_dir):
        p = src["path"]
        exists = p.exists() and p.is_dir()
        scanned_paths.append({
            "id": src["id"],
            "label": src["label"],
            "path": str(p),
            "exists": exists,
            "workspace": bool(src.get("workspace")),
        })
        if not exists:
            continue

        is_symlink_to_agents = src.get("direct_ag") and is_same_resolved_dir(p, agents_skills_dir)
        resolved_key = str(p.resolve())

        for child in sorted(p.iterdir()):
            if child.name.startswith("."):
                continue
            if not child.is_dir():
                continue
            md = child / "SKILL.md"
            if not md.exists():
                continue

            rec = ensure_record(child.name)
            label = src["label"] + (" (→ ~/.agents/skills)" if is_symlink_to_agents else "")
            if label not in rec["active_sources"]:
                rec["active_sources"].append(label)

            if src.get("direct_ag") and not is_symlink_to_agents:
                rec["has_direct_bypass_copy"] = True

            if not rec["description"]:
                text = md.read_text(encoding="utf-8", errors="ignore")
                fm = parse_frontmatter(text)
                rec["display_name"] = fm.get("name") or child.name
                rec["description"] = fm.get("description", "")
                rec["approx_tokens"] = estimate_skill_tokens(child, rec["display_name"], rec["description"])

        seen_resolved_dirs.add(resolved_key)

    # 2. Include stashed (disabled) skills so users can re-enable them even if they were Antigravity-only
    for skill_name, entries in stash.items():
        rec = ensure_record(skill_name)
        for entry in entries:
            lbl = entry.get("source_label") or str(Path(entry.get("original_path", "")).parent)
            if lbl not in rec["stashed_sources"]:
                rec["stashed_sources"].append(lbl)
            if not rec["description"] and entry.get("kind") == "dir":
                sp = Path(entry.get("stash_path", ""))
                md = sp / "SKILL.md"
                if md.exists():
                    text = md.read_text(encoding="utf-8", errors="ignore")
                    fm = parse_frontmatter(text)
                    rec["display_name"] = fm.get("name") or skill_name
                    rec["description"] = fm.get("description", "")
                    rec["approx_tokens"] = estimate_skill_tokens(sp, rec["display_name"], rec["description"])

    # 3. Include manifest-only excluded skills (e.g., manually added to skills.json)
    for ex_name in sorted(excludes):
        ensure_record(ex_name)

    # Compute final status per skill
    items = []
    active_count = 0
    disabled_count = 0
    active_tokens = 0
    for name, rec in skills_map.items():
        # A skill is truly disabled only if:
        # - It has no direct bypass copy in ~/.gemini/antigravity/skills etc., AND
        # - Either it's in skills.json exclude OR it only exists in stash (no active sources)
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

        skill_md_candidates = [
            info for info in valid_members
            if Path(info.filename).name.lower() == "skill.md"
        ]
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
            extracted_files[rel_posix] = {
                "data": zf.read(info),
                "executable": is_exec,
            }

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
        "~/.agents/skills" in text
        or str(agents_skills_dir) in text
        or ".agents/skills" in text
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
        # Prevent Antigravity from picking it up via direct ~/.gemini paths
        selected_set.discard("antigravity")
        selected_set.discard("gemini")

    results = []
    for plat in get_platforms(home):
        pid = plat["id"]
        if pid == "agents":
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

        if pid == "hermes" and hermes_uses_agents_external_dir(home, agents_skills_dir):
            results.append({
                "id": pid,
                "name": plat["short"],
                "full_name": plat["name"],
                "status": "linked",
                "detail": f"Auto-synced via external_dirs in ~/.hermes/config.yaml ({plat['reload_hint']})",
                "invoke": f"/{skill_name}",
            })
            continue

        if pid == "antigravity":
            # Ensure not left excluded if user explicitly opted to install for Antigravity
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

    # Also clean extra Antigravity paths & exclude entry
    for extra in [
        home / ".gemini" / "antigravity" / "skills" / skill_name,
        home / ".gemini" / "antigravity-cli" / "skills" / skill_name,
    ]:
        if extra.is_symlink() or extra.is_file():
            extra.unlink()
        elif extra.is_dir():
            shutil.rmtree(extra)

    # Clean stash & exclude entry if present
    stash = read_stash_manifest(home)
    if skill_name in stash:
        for entry in stash.pop(skill_name, []):
            sp = Path(entry.get("stash_path", ""))
            if sp.exists() and sp.is_dir():
                shutil.rmtree(sp)
        write_stash_manifest(home, stash)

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
    if not p.exists():
        # If skills.json doesn't exist yet, create an empty valid one when asked to open it
        home = get_home()
        if p == get_antigravity_manifest_path(home):
            write_antigravity_manifest(home, {"exclude": []})
        else:
            return False, "File or folder not found."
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


INDEX_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Easy AI Skill Installer</title>
<style>
  :root {
    --bg: #0a0d14;
    --surface: #121722;
    --surface-2: #192131;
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
    padding: 26px 18px 64px;
    min-height: 100vh;
  }
  .wrap { max-width: 880px; margin: 0 auto; }
  header {
    display: flex; justify-content: space-between; align-items: center;
    gap: 14px; margin-bottom: 22px; flex-wrap: wrap;
  }
  .brand { display: flex; align-items: center; gap: 12px; }
  .icon {
    width: 46px; height: 46px; border-radius: 13px;
    background: linear-gradient(135deg, var(--mint), var(--blue));
    display: grid; place-items: center; color: #041510; font-size: 22px; font-weight: 800;
  }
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
  .card.ag-card {
    border-color: rgba(56,189,248,0.28);
  }
  .step {
    display: inline-flex; align-items: center; gap: 6px;
    font-size: 11px; font-weight: 800; letter-spacing: 0.06em;
    text-transform: uppercase; color: var(--mint); margin-bottom: 6px;
  }
  .step.blue { color: var(--blue); }
  h2 { font-size: 17px; margin-bottom: 10px; }
  .hint { font-size: 13px; color: var(--muted); margin-bottom: 14px; }

  .dropzone {
    border: 2px dashed rgba(24,224,164,0.40);
    background: rgba(24,224,164,0.04);
    border-radius: 14px; padding: 26px 20px; text-align: center;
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
    font-size: 11px; padding: 3px 9px; border-radius: 999px;
    background: rgba(255,255,255,0.08); color: var(--muted);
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

  .toolbar { display: flex; gap: 9px; flex-wrap: wrap; margin-bottom: 14px; align-items: center; }
  .btn-act {
    background: rgba(255,255,255,0.07); border: 1px solid var(--border);
    color: var(--text); padding: 8px 12px; border-radius: 10px;
    font-size: 12.3px; font-weight: 700; cursor: pointer; text-decoration: none;
    display: inline-flex; align-items: center; gap: 6px;
  }
  .btn-act:hover { background: rgba(255,255,255,0.14); }
  .btn-act.primary { border-color: rgba(24,224,164,0.5); color: var(--mint); background: rgba(24,224,164,0.08); }
  .btn-act.warn { border-color: rgba(245,158,11,0.45); color: #fcd34d; background: rgba(245,158,11,0.08); }
  .btn-act.active-tab { border-color: var(--blue); color: #7dd3fc; background: rgba(56,189,248,0.14); }
  .btn-act:disabled { opacity: 0.4; cursor: not-allowed; }
  .btn-act.danger { color: #fca5a5; border-color: rgba(248,113,113,0.35); }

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

  .ag-list { display: flex; flex-direction: column; gap: 8px; max-height: 430px; overflow-y: auto; padding-right: 2px; }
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
    text-align: center; padding: 22px 14px; font-size: 13px; color: var(--muted);
    background: rgba(255,255,255,0.02); border-radius: 11px; border: 1px dashed var(--border);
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
      <div class="icon">⚡</div>
      <div>
        <h1>Easy AI Skill Installer</h1>
        <div class="sub">Install any <code>SKILL.md</code> .zip across Hermes, Claude, Antigravity IDE, Codex, Gemini, Grok &amp; Cursor.</div>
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
    <p class="hint">Detected AI apps on your computer are marked <strong>Found</strong>. Clicking install saves one master copy to <code>~/.agents/skills/</code> and links every checked app so updates stay in sync.</p>
    <div class="plat-grid" id="plat-grid"></div>

    <label class="ag-ignore-box" for="chk-ignore-antigravity">
      <input type="checkbox" id="chk-ignore-antigravity" />
      <div>
        <div class="ag-ignore-title">Ignore this skill in Google Antigravity IDE</div>
        <div class="plat-sub">
          Adds this skill to <code>~/.gemini/config/skills.json</code> (<code>exclude</code>) and skips Antigravity &amp; <code>~/.gemini/skills</code> folders so Antigravity IDE won't load it or spend context tokens on it. Gemini CLI still loads it automatically from <code>~/.agents/skills</code>, and Hermes, Claude, Codex, Grok &amp; Cursor install normally.
        </div>
      </div>
    </label>

    <button class="btn-big" id="btn-install" type="button" disabled>Drop a Skill .zip Above to Install</button>
    <div class="banner" id="banner"></div>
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
      Scans all Google Antigravity global skill folders (<code>~/.gemini/config/skills</code>, <code>~/.gemini/antigravity/skills</code>, <code>~/.gemini/antigravity-cli/skills</code>, <code>~/.gemini/skills</code>, and <code>~/.agents/skills</code>) plus <code>~/.gemini/config/skills.json</code>. Disable unwanted skills here without deleting them from Hermes, Claude, or Codex.
    </p>

    <div class="toolbar">
      <input class="ag-search" id="ag-search" type="search" placeholder="Filter skills (e.g. remotion, reanimate)..." />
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
      After disabling or re-enabling skills, fully restart <strong>Google Antigravity IDE</strong> (or run <code>/skills reload</code> in Antigravity CLI) and check <strong>Settings → Antigravity Settings</strong> to confirm the updated token usage.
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
    <div class="step">Installed Skills</div>
    <h2>Manage Shared Skills on This Computer</h2>
    <div class="installed-list" id="installed-list"></div>
  </section>
</div>

<div class="toast" id="toast"></div>

<script>
let currentZipB64 = null;
let currentSkillName = "my-skill";
let currentSkillMd = "";
let lastCleanZip = "";
let lastMasterDir = "";
let cloudAppsData = [];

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
    (item.active_sources || []).forEach(src => {
      sourceChips.push(`<span class="pill">${escapeHtml(src)}</span>`);
    });
    (item.stashed_sources || []).forEach(src => {
      sourceChips.push(`<span class="pill amber">Paused from ${escapeHtml(src)}</span>`);
    });
    if (item.in_exclude_manifest) {
      sourceChips.push(`<span class="pill amber">skills.json exclude</span>`);
    }

    const tokPill = item.approx_tokens ? `<span class="pill">~${item.approx_tokens} tok</span>` : "";
    const statusPill = isActive
      ? `<span class="pill green">Active</span>`
      : `<span class="pill amber">Disabled</span>`;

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
        await refreshAntigravity();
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
  if (!confirm(`Disable ${names.length} skill(s) in Google Antigravity IDE?\n\n${names.join(", ")}\n\nThey will remain available in Hermes, Claude, Codex, and other apps.`)) {
    return;
  }
  btnAgDisableShown.disabled = true;
  try {
    await api("/api/antigravity/bulk-toggle", { names, enabled: false });
    toast(`Disabled ${names.length} skill(s) in Antigravity IDE`);
    await refreshAntigravity();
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
  btnInstall.textContent = `Install "/${skill.name}" into Hermes & All Selected Apps`;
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
        <button class="btn-act danger" data-act="remove">Remove</button>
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
      if (!confirm(`Remove /${item.name} from all local AI apps?`)) return;
      await api("/api/uninstall", { name: item.name });
      toast(`Removed /${item.name}`);
      const st = await api("/api/status");
      renderInstalled(st.installed);
      await refreshAntigravity();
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
  await refreshAntigravity();

  if (data.installed && data.installed.length) {
    lastCleanZip = data.installed[0].zip;
    lastMasterDir = data.installed[0].path;
    btnShowZip.disabled = false;
    btnShowFolder.disabled = false;
  }

  if (data.has_sample) {
    sampleRow.style.display = "flex";
  }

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
    await refreshAntigravity();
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
    if open_browser:
        threading.Timer(0.35, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args:
        candidate = Path(args[0]).expanduser().resolve()
        if candidate.exists() and candidate.suffix.lower() == ".zip":
            PRELOAD_ZIP = candidate
    run_server(open_browser="--no-browser" not in sys.argv)
