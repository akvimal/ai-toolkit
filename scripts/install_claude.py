#!/usr/bin/env python3
"""Install or update the released toolkit in Claude Code.

  python scripts/install_claude.py                                    # dry run: print the commands
  python scripts/install_claude.py --run                              # bundles with scope: user
  python scripts/install_claude.py --run --bundle sdlc --project <path>   # also enable one in a project

Installs from the 'stable' branch on GitHub, never from this working folder (to try
unreleased work: claude --plugin-dir bundles/<name>). Steps:
  1. Add the 'vimal-ai' marketplace pinned to stable, or update it if already added.
  2. Install or update the released bundles: those with 'scope: user' for your user, and any
     named with --bundle in the project given by --project.
  3. Copy providers/claude/personal-skills/<bundle> to ~/.claude/skills/ for user bundles.
Nothing is uninstalled. Then restart Claude Code or run /reload-plugins.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import REPO, ROOT, STABLE, bundle_scope, bundles  # noqa: E402

MARKETPLACE = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["name"]


def marketplace_action(entry) -> str:
    """'add', 'update' or 'conflict' for the currently registered marketplace entry (or None)."""
    if entry is None:
        return "add"
    wanted = ("github", REPO, STABLE)
    return "update" if (entry.get("source"), entry.get("repo"), entry.get("ref")) == wanted else "conflict"


def plan(scopes: dict, requested: list, project):
    """Return ([(bundle, install scope)], errors) for released bundles {name: scope}."""
    errors = [f"no released Claude bundle named '{n}'" for n in requested if n not in scopes]
    if project and not requested:
        errors.append("--project needs --bundle")
    steps = [(n, "user") for n, scope in sorted(scopes.items()) if scope == "user" and n not in requested]
    for name in requested:
        if name not in scopes:
            continue
        if project:
            steps.append((name, "project"))
        elif scopes[name] == "user":
            steps.append((name, "user"))
        else:
            errors.append(f"'{name}' is a project bundle - add --project <path>")
    return steps, errors


def misplaced(scopes: dict, installed: list, marketplace: str) -> list:
    """Project bundles that are installed for the whole user."""
    user = {p["id"] for p in installed if p.get("scope") == "user"}
    return sorted(n for n, scope in scopes.items() if scope == "project" and f"{n}@{marketplace}" in user)


def capture(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, encoding="utf-8", errors="replace")


def run(cmd, execute, cwd=None) -> bool:
    # The CLI prints symbols that a piped Windows stream cannot encode; replace them, don't crash.
    sys.stdout.reconfigure(errors="replace")
    print("$ " + " ".join(cmd) + (f"    (in {cwd})" if cwd else ""))
    if not execute:
        return True
    r = capture(cmd, cwd)
    text = (r.stdout + r.stderr).strip()
    if text:
        print("  " + text.replace("\n", "\n  "))
    return r.returncode == 0


def listed(claude, *what) -> list:
    r = capture([claude, "plugin", *what, "--json"])
    if r.returncode:
        raise SystemExit(f"claude plugin {' '.join(what)} failed:\n{r.stderr.strip()}")
    return json.loads(r.stdout)


def registered(claude):
    return next((m for m in listed(claude, "marketplace", "list") if m.get("name") == MARKETPLACE), None)


def claude_scopes(root: Path) -> dict:
    return {m["name"]: bundle_scope(m) for _, m in bundles(root) if "claude" in (m.get("targets") or [])}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Install or update the released toolkit in Claude Code.")
    parser.add_argument("--run", action="store_true", help="run the commands (default: dry run)")
    parser.add_argument("--bundle", action="append", default=[], help="also install this bundle (repeatable)")
    parser.add_argument("--project", type=Path, help="project folder in which to enable the --bundle bundles")
    args = parser.parse_args(argv)
    execute = args.run
    if args.project and not args.project.is_dir():
        print(f"ERROR --project {args.project} is not a folder")
        return 1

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

    scopes = claude_scopes(released)
    steps, errors = plan(scopes, args.bundle, args.project)
    if errors:
        for e in errors:
            print(f"ERROR {e}")
        return 1
    if not steps:
        print(f"No bundle to install. Available: {', '.join(sorted(scopes))} (use --bundle <name> --project <path>)")

    ok = True
    for name, scope in steps:
        plugin = f"{name}@{MARKETPLACE}"
        cwd = args.project if scope == "project" else None
        for verb in ("install", "update"):
            ok = run([exe, "plugin", verb, plugin, "--scope", scope], execute, cwd) and ok

    personal = released / "providers/claude/personal-skills"
    dest_root = Path.home() / ".claude" / "skills"
    for name, scope in steps:
        skill = personal / name
        if scope == "user" and (skill / "SKILL.md").exists():
            print(f"copy {skill.relative_to(released).as_posix()} -> {dest_root / name}")
            if execute:
                shutil.copytree(skill, dest_root / name, dirs_exist_ok=True)

    for name in misplaced(scopes, listed(exe, "list") if execute else [], MARKETPLACE):
        print(f"\n'{name}' is a project bundle but is installed for your user. To remove that:")
        print(f"  claude plugin uninstall {name}@{MARKETPLACE} --scope user")
        if (dest_root / name).is_dir():
            print(f"  and delete its personal shortcut: {dest_root / name}")

    print("\nThen restart Claude Code or run /reload-plugins. Check with: /plugin")
    if not execute:
        print("Dry run. Re-run with --run to execute.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
