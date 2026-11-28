#!/usr/bin/env python3
"""Promote a tested main to the 'stable' branch that installed agents read.

  python scripts/promote.py          # dry run: show the checks and what would be pushed
  python scripts/promote.py --run    # tag new bundle versions and fast-forward stable

Refuses unless: you are on main, the tree is clean, main matches origin/main, CI passed
for that commit, every changed bundle has a new version with a CHANGELOG.md entry, and
stable can be fast-forwarded. Needs git and an authenticated GitHub CLI (gh).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import ROOT, STABLE, bundles  # noqa: E402


def git(root: Path, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, encoding="utf-8", errors="replace")


def out(root: Path, *args) -> str:
    r = git(root, *args)
    if r.returncode:
        raise SystemExit(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout.strip()


def released_paths(bundle: str):
    """Git pathspec for what a bundle's version covers: everything except its eval cases."""
    return [f"bundles/{bundle}", f":(exclude)bundles/{bundle}/evals"]


def ci_passed(root: Path, sha: str):
    """Return (ok, detail) for the validate workflow on this commit of main."""
    cmd = ["gh", "run", "list", "--workflow", "validate.yml", "--branch", "main", "--commit", sha,
           "--limit", "1", "--json", "status,conclusion"]
    try:
        r = subprocess.run(cmd, cwd=root, capture_output=True, encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return False, "GitHub CLI (gh) not found"
    if r.returncode:
        return False, r.stderr.strip()
    runs = json.loads(r.stdout or "[]")
    if not runs:
        return False, "no CI run found for this commit yet"
    state = runs[0]["conclusion"] or runs[0]["status"]
    return state == "success", state


def has_changelog_entry(text: str, name: str, version: str) -> bool:
    return re.search(rf"^## {re.escape(name)} {re.escape(version)}(\s|$)", text, re.M) is not None


def promote(root: Path = ROOT, execute: bool = False, ci=ci_passed) -> int:
    problems: list[str] = []
    out(root, "fetch", "--quiet", "--tags", "origin")
    head = out(root, "rev-parse", "HEAD")

    branch = out(root, "rev-parse", "--abbrev-ref", "HEAD")
    if branch != "main":
        problems.append(f"on '{branch}' - switch to main")
    if out(root, "status", "--porcelain"):
        problems.append("working tree has uncommitted or untracked files")
    if head != out(root, "rev-parse", "origin/main"):
        problems.append("local main differs from origin/main - pull (or merge your PR) first")
    ok, detail = ci(root, head)
    if not ok:
        problems.append(f"CI has not passed for {head[:7]}: {detail}")

    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    tags, new_tags = [], []
    for bdir, m in bundles(root):
        name, version = m["name"], str(m["version"])
        tag = f"{name}--v{version}"
        tags.append(tag)
        if git(root, "rev-parse", "--quiet", "--verify", f"refs/tags/{tag}").returncode:
            new_tags.append(tag)
            if not has_changelog_entry(changelog, name, version):
                problems.append(f"CHANGELOG.md has no '## {name} {version}' entry")
        elif git(root, "diff", "--quiet", tag, "HEAD", "--", *released_paths(bdir.name)).returncode:
            problems.append(f"{name} changed since {tag} - bump its version")

    stable_ref = f"refs/remotes/origin/{STABLE}"
    exists = git(root, "rev-parse", "--quiet", "--verify", stable_ref).returncode == 0
    current = out(root, "rev-parse", stable_ref) if exists else None
    if exists and git(root, "merge-base", "--is-ancestor", current, head).returncode:
        problems.append(f"origin/{STABLE} has commits that main does not - it cannot be fast-forwarded")

    print(f"commit : {head[:7]} {out(root, 'log', '-1', '--format=%s')}")
    print(f"{STABLE} : {current[:7] if current else '(new branch)'} -> {head[:7]}")
    print(f"new tags: {', '.join(new_tags) or '(none)'}")

    if problems:
        print("\nNot promoting:")
        for p in problems:
            print(f"  - {p}")
        return 1
    if current == head and not new_tags:
        print(f"\nNothing to promote: {STABLE} is already at this commit.")
        return 0
    if not execute:
        print("\nAll checks passed. Dry run - re-run with --run to push.")
        return 0

    for tag in new_tags:
        out(root, "tag", "-a", tag, "-m", f"Release {tag}", head)
    # Atomic: stable and its tags move together or not at all.
    r = git(root, "push", "--atomic", "origin", f"{head}:refs/heads/{STABLE}", *[f"refs/tags/{t}" for t in tags])
    if r.returncode:
        for tag in new_tags:
            git(root, "tag", "-d", tag)
        print(f"\nPush failed, nothing was promoted:\n{r.stderr.strip()}")
        return 1
    print("\nPromoted. On each machine: python scripts/install_claude.py --run  (and/or install_hermes.py --write)")
    return 0


if __name__ == "__main__":
    sys.exit(promote(execute="--run" in sys.argv))
