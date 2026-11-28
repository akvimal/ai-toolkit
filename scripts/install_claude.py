#!/usr/bin/env python3
"""Install this toolkit into Claude Code (user scope: every project on this machine).

  python scripts/install_claude.py            # dry run: print the commands
  python scripts/install_claude.py --run      # run them

Steps:
  1. Register this folder as the 'vimal-ai' plugin marketplace (or update it if already added).
  2. Install every bundle that targets claude.
  3. Copy providers/claude/personal-skills/* to ~/.claude/skills/ (e.g. the /sdlc shortcut).
Then restart Claude Code or run /reload-plugins.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _common import bundles  # noqa: E402

MARKETPLACE = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["name"]


def run(cmd, execute):
    print("$ " + " ".join(cmd))
    if not execute:
        return 0, ""
    r = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace")
    out = (r.stdout + r.stderr).strip()
    if out:
        print("  " + out.replace("\n", "\n  "))
    return r.returncode, out


def main(execute: bool) -> int:
    claude = shutil.which("claude")
    if execute and not claude:
        print("The 'claude' CLI is not on PATH. Install Claude Code, or run these inside Claude Code instead:")
        execute = False
    exe = claude or "claude"

    code, out = run([exe, "plugin", "marketplace", "add", ROOT.as_posix()], execute)
    if code and "already" in out.lower():
        run([exe, "plugin", "marketplace", "update", MARKETPLACE], execute)

    for _, m in bundles():
        if "claude" in (m.get("targets") or []):
            run([exe, "plugin", "install", f"{m['name']}@{MARKETPLACE}"], execute)

    personal = ROOT / "providers/claude/personal-skills"
    dest_root = Path.home() / ".claude" / "skills"
    for skill in sorted(p for p in personal.iterdir() if (p / "SKILL.md").exists()):
        dest = dest_root / skill.name
        print(f"copy {skill.relative_to(ROOT).as_posix()} -> {dest}")
        if execute:
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copytree(skill, dest, dirs_exist_ok=True)

    print("\nOld toolkit installed? Remove it once: /plugin marketplace remove lean-sdlc-tools")
    print("Then restart Claude Code or run /reload-plugins. Check with: /plugin  and  /sdlc")
    if not execute:
        print("Dry run. Re-run with --run to execute.")
    return 0


if __name__ == "__main__":
    sys.exit(main("--run" in sys.argv))
