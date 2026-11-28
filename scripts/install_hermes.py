#!/usr/bin/env python3
"""Connect Hermes Agent to the released toolkit, or update it.

  python scripts/install_hermes.py           # dry run: show what would change
  python scripts/install_hermes.py --write   # apply (backs up config.yaml first)
  ... --bundle <name>                        # also connect this bundle (repeatable)
  ... --dir <path>                           # where the stable checkout lives

Hermes has no per-project setting: it connects bundles with 'scope: user' plus any you name.
Bundles connected earlier stay connected.

Hermes reads skills straight from disk, so it gets its own checkout of the 'stable' branch
(default: next to this one, named <folder>-stable), never this working folder.

What it does:
  0. Clones the stable branch, or fast-forwards the existing checkout.
  1. Adds each Hermes-targeted bundle's skills/ folder to skills.external_dirs in
     ~/.hermes/config.yaml (or $HERMES_HOME/config.yaml). Entries that point into this
     working folder are removed; other entries are kept.
  2. Copies each bundle's hermes/*.yaml to ~/.hermes/skill-bundles/ (gives e.g. /sdlc).

Run it from the machine (or WSL distro) where Hermes runs: the paths it writes are the
stable checkout's paths as seen from there (e.g. /mnt/d/workspace/ai-toolkit-stable).
Note: rewriting config.yaml with PyYAML drops comments - the backup keeps the original.
"""
import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path
import os

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import REPO, ROOT, STABLE, bundle_scope, bundles, load_yaml  # noqa: E402

HOME = Path(os.environ.get("HERMES_HOME", Path.home() / ".hermes"))
MANAGED = "# managed by ai-toolkit (scripts/install_hermes.py) - edit the toolkit copy, not this file\n"


def default_checkout(root: Path = ROOT) -> Path:
    return root if root.name.endswith(f"-{STABLE}") else root.with_name(f"{root.name}-{STABLE}")


def select(scopes: dict, requested: list):
    """Return (bundle names to connect, errors) for released Hermes bundles {name: scope}."""
    errors = [f"no released Hermes bundle named '{n}'" for n in requested if n not in scopes]
    return sorted(n for n, scope in scopes.items() if scope == "user" or n in requested), errors


def external_dirs(current, wanted, dev_root: Path, checkout: Path):
    """Return (new list, removed entries): drop paths into the working folder, add released ones."""
    prefix = (dev_root / "bundles").as_posix() + "/"
    removed = [] if dev_root == checkout else [p for p in current if str(p).startswith(prefix)]
    kept = [p for p in current if p not in removed]
    return kept + [p for p in wanted if p not in kept], removed


def sync_checkout(checkout: Path) -> bool:
    """Clone the stable branch, or fast-forward an existing clean checkout of it."""
    def git(*args):
        return subprocess.run(["git", *args], capture_output=True, encoding="utf-8", errors="replace")

    if not checkout.exists():
        r = git("clone", "--branch", STABLE, f"https://github.com/{REPO}.git", str(checkout))
    else:
        branch = git("-C", str(checkout), "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
        dirty = git("-C", str(checkout), "status", "--porcelain").stdout.strip()
        if branch != STABLE or dirty:
            print(f"{checkout} is not a clean checkout of '{STABLE}' - fix or remove it, or pass --dir")
            return False
        r = git("-C", str(checkout), "pull", "--ff-only")
    if r.returncode:
        print(f"could not get '{STABLE}' into {checkout}:\n{r.stderr.strip()}")
    return r.returncode == 0


def main(write: bool, checkout: Path, requested: list) -> int:
    import yaml

    checkout = checkout.resolve()
    print(f"stable checkout: {checkout}")
    if write and not sync_checkout(checkout):
        return 1
    source = checkout if (checkout / "bundles").is_dir() else ROOT  # dry run before the first clone
    available = [(d, m) for d, m in bundles(source) if "hermes" in (m.get("targets") or [])]
    names, errors = select({m["name"]: bundle_scope(m) for _, m in available}, requested)
    if errors:
        for e in errors:
            print(f"ERROR {e}")
        return 1
    targets = [(checkout / "bundles" / d.name, m) for d, m in available if m["name"] in names]
    if not targets:
        everything = ", ".join(sorted(m["name"] for _, m in available)) or "none"
        print(f"No bundle to connect. Available: {everything} (use --bundle <name>)")
        return 0
    wanted = [(d / "skills").as_posix() for d, _ in targets]

    cfg_path = HOME / "config.yaml"
    cfg = load_yaml(cfg_path) if cfg_path.exists() else {}
    cfg = cfg or {}
    skills = cfg.setdefault("skills", {}) or {}
    cfg["skills"] = skills
    current = list(skills.get("external_dirs") or [])
    updated, removed = external_dirs(current, wanted, ROOT, checkout)
    missing = [p for p in wanted if p not in current]

    print(f"Hermes home: {HOME}")
    for d, m in targets:
        need = m.get("model_need", "any")
        print(f"  bundle {m['name']} v{m['version']} (model: {need}) -> {(d / 'skills').as_posix()}")
    if missing:
        print("external_dirs to add:\n" + "\n".join(f"  - {p}" for p in missing))
    if removed:
        print("external_dirs to remove (working folder):\n" + "\n".join(f"  - {p}" for p in removed))
    if updated == current:
        print("external_dirs already up to date.")

    bundle_dir = HOME / "skill-bundles"
    copies = [hb for d, _ in targets for hb in sorted((source / "bundles" / d.name / "hermes").glob("*.yaml"))]
    for hb in copies:
        print(f"skill bundle: {hb.name} -> {bundle_dir / hb.name}")

    if not write:
        print("\nDry run. Re-run with --write to apply.")
        return 0

    if updated != current:
        HOME.mkdir(parents=True, exist_ok=True)
        if cfg_path.exists():
            backup = cfg_path.with_name(f"config.yaml.bak-{time.strftime('%Y%m%d-%H%M%S')}")
            shutil.copyfile(cfg_path, backup)
            print(f"backup: {backup}")
        skills["external_dirs"] = updated
        cfg_path.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
        print(f"updated: {cfg_path}")

    bundle_dir.mkdir(parents=True, exist_ok=True)
    for hb in copies:
        dest = bundle_dir / hb.name
        if dest.exists() and not dest.read_text(encoding="utf-8").startswith(MANAGED):
            print(f"skip: {dest} exists and is not managed by ai-toolkit (rename one of them)")
            continue
        dest.write_text(MANAGED + hb.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"wrote: {dest}")

    print("\nDone. Start a new Hermes session and check: /bundles and /sdlc")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Connect Hermes Agent to the released toolkit.")
    parser.add_argument("--write", action="store_true", help="apply the changes (default: dry run)")
    parser.add_argument("--bundle", action="append", default=[], help="also connect this bundle (repeatable)")
    parser.add_argument("--dir", type=Path, default=default_checkout(), help="stable checkout folder")
    args = parser.parse_args()
    sys.exit(main(args.write, args.dir, args.bundle))
