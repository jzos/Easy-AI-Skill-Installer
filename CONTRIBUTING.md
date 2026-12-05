# Contributing to Easy AI Skill Installer

Contributions are welcome! Whether you want to add support for a newly released AI agent directory, improve Windows/macOS ergonomics, or tighten security checks, here is how to get started.

## Adding a New Local AI Agent

1. Open `app/installer_server.py` and add an entry to `get_platforms(home)` with its `id`, `name`, `short`, `detect_dir`, `skills_dir`, `invoke`, and `reload_hint`.
2. If you also want it included in the zero-Python Windows fallback, add its target path to `$targets` inside `windows/install_fallback.ps1`.
3. Rebuild the release ZIPs by running:
   ```bash
   python3 scripts/build_releases.py
   ```

## Testing Safely Without Touching Your Real Home Directory

Set `SKILL_INSTALLER_HOME` to a temporary directory before launching:

```bash
mkdir -p /tmp/test-home/.hermes /tmp/test-home/.claude
SKILL_INSTALLER_HOME=/tmp/test-home python3 app/installer_server.py
```

## Guidelines

- Keep `app/installer_server.py` **100% standard library** (no third-party `pip` packages).
- Keep the server bound strictly to `127.0.0.1` with zero external telemetry.
- Never allow archive extraction outside the target skill directory.
