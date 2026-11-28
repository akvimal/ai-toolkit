#!/usr/bin/env python3
"""Connect Hermes Agent to this toolkit.

  python scripts/install_hermes.py           # dry run: show what would change
  python scripts/install_hermes.py --write   # apply (backs up config.yaml first)

What it does:
  1. Adds each Hermes-targeted bundle's skills/ folder to skills.external_dirs in
     ~/.hermes/config.yaml (or $HERMES_HOME/config.yaml). Existing entries are kept.
  2. Copies each bundle's hermes/*.yaml to ~/.hermes/skill-bundles/ (gives e.g. /sdlc).

Run it from the machine (or WSL distro) where Hermes runs: the paths it writes are this
checkout's paths as seen from there (e.g. /mnt/d/workspace/ai-toolkit under WSL).
Note: rewriting config.yaml with PyYAML drops comments - the backup keeps the original.
"""
import shutil
import sys
import time
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _common import bundles, load_yaml  # noqa: E402

HOME = Path(os.environ.get("HERMES_HOME", Path.home() / ".hermes"))
MANAGED = "# managed by ai-toolkit (scripts/install_hermes.py) - edit the toolkit copy, not this file\n"


def main(write: bool) -> int:
    import yaml

    targets = [(d, m) for d, m in bundles() if "hermes" in (m.get("targets") or [])]
    if not targets:
        print("No bundles target hermes.")
        return 0
    wanted = [(d / "skills").resolve().as_posix() for d, _ in targets]

    cfg_path = HOME / "config.yaml"
    cfg = load_yaml(cfg_path) if cfg_path.exists() else {}
    cfg = cfg or {}
    skills = cfg.setdefault("skills", {}) or {}
    cfg["skills"] = skills
    current = list(skills.get("external_dirs") or [])
    missing = [p for p in wanted if p not in current]

    print(f"Hermes home: {HOME}")
    for d, m in targets:
        need = m.get("model_need", "any")
        print(f"  bundle {m['name']} v{m['version']} (model: {need}) -> {(d / 'skills').resolve().as_posix()}")
    if missing:
        print("external_dirs to add:\n" + "\n".join(f"  - {p}" for p in missing))
    else:
        print("external_dirs already up to date.")

    bundle_dir = HOME / "skill-bundles"
    copies = [hb for d, _ in targets for hb in sorted((d / "hermes").glob("*.yaml"))]
    for hb in copies:
        print(f"skill bundle: {hb.name} -> {bundle_dir / hb.name}")

    if not write:
        print("\nDry run. Re-run with --write to apply.")
        return 0

    if missing:
        HOME.mkdir(parents=True, exist_ok=True)
        if cfg_path.exists():
            backup = cfg_path.with_name(f"config.yaml.bak-{time.strftime('%Y%m%d-%H%M%S')}")
            shutil.copyfile(cfg_path, backup)
            print(f"backup: {backup}")
        skills["external_dirs"] = current + missing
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
    sys.exit(main("--write" in sys.argv))
