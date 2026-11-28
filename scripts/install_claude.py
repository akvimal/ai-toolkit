#!/usr/bin/env python3
"""Install or update the released toolkit in Claude Code (user scope: every project on this machine).

  python scripts/install_claude.py            # dry run: print the commands
  python scripts/install_claude.py --run      # run them

Installs from the 'stable' branch on GitHub, never from this working folder (to try
unreleased work: claude --plugin-dir bundles/<name>). Steps:
  1. Add the 'vimal-ai' marketplace pinned to stable, or update it if already added.
  2. Install or update every released bundle that targets claude.
  3. Copy the released providers/claude/personal-skills/* to ~/.claude/skills/ (e.g. /sdlc).
Then restart Claude Code or run /reload-plugins.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import REPO, ROOT, STABLE, bundles  # noqa: E402

MARKETPLACE = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["name"]


def marketplace_action(entry) -> str:
    """'add', 'update' or 'conflict' for the currently registered marketplace entry (or None)."""
    if entry is None:
        return "add"
    wanted = ("github", REPO, STABLE)
    return "update" if (entry.get("source"), entry.get("repo"), entry.get("ref")) == wanted else "conflict"


def capture(cmd):
    return subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace")


def run(cmd, execute) -> bool:
    print("$ " + " ".join(cmd))
    if not execute:
        return True
    r = capture(cmd)
    text = (r.stdout + r.stderr).strip()
    if text:
        print("  " + text.replace("\n", "\n  "))
    return r.returncode == 0


def registered(claude):
    r = capture([claude, "plugin", "marketplace", "list", "--json"])
    if r.returncode:
        raise SystemExit(f"Could not list marketplaces:\n{r.stderr.strip()}")
    return next((m for m in json.loads(r.stdout) if m.get("name") == MARKETPLACE), None)


def claude_bundles(root: Path):
    return [m["name"] for _, m in bundles(root) if "claude" in (m.get("targets") or [])]


def main(execute: bool) -> int:
    claude = shutil.which("claude")
    if execute and not claude:
        print("The 'claude' CLI is not on PATH. Install Claude Code first.")
        return 1
    exe = claude or "claude"
    add = [exe, "plugin", "marketplace", "add", f"{REPO}#{STABLE}"]
    released = ROOT  # dry run previews from this checkout; --run reads the installed stable copy

    if execute:
        if capture(["git", "ls-remote", "--exit-code", "--heads", f"https://github.com/{REPO}.git", STABLE]).returncode:
            print(f"No '{STABLE}' branch on {REPO} (or GitHub is unreachable). Promote first: python scripts/promote.py --run")
            return 1
        entry = registered(exe)
        action = marketplace_action(entry)
        if action == "conflict":
            print(f"Marketplace '{MARKETPLACE}' is registered from somewhere else: {json.dumps(entry)}")
            print(f"Remove it, then run this again: claude plugin marketplace remove {MARKETPLACE}")
            return 1
        command = add if action == "add" else [exe, "plugin", "marketplace", "update", MARKETPLACE]
        if not run(command, execute):
            return 1
        released = Path(registered(exe)["installLocation"])
    else:
        run(add, execute)

    ok = True
    for name in claude_bundles(released):
        plugin = f"{name}@{MARKETPLACE}"
        ok = run([exe, "plugin", "install", plugin], execute) and ok
        ok = run([exe, "plugin", "update", plugin], execute) and ok

    personal = released / "providers/claude/personal-skills"
    dest_root = Path.home() / ".claude" / "skills"
    for skill in sorted(p for p in personal.iterdir() if (p / "SKILL.md").exists()):
        dest = dest_root / skill.name
        print(f"copy {skill.relative_to(released).as_posix()} -> {dest}")
        if execute:
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copytree(skill, dest, dirs_exist_ok=True)

    print("\nOld toolkit installed? Remove it once: /plugin marketplace remove lean-sdlc-tools")
    print("Then restart Claude Code or run /reload-plugins. Check with: /plugin  and  /sdlc")
    if not execute:
        print("Dry run. Re-run with --run to execute.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main("--run" in sys.argv))
