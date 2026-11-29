#!/usr/bin/env python3
"""Scaffold a new bundle or skill in the provider-neutral layout.

  python scripts/new_skill.py bundle <name> "<description>" --targets claude,hermes
  python scripts/new_skill.py skill  <bundle> <skill-name> "<description>"

Then: write the skill body, run python scripts/sync_shared.py and python scripts/validate.py.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

SKILL = """---
name: {name}
description: {description}
metadata:
  hermes:
    category: {bundle}
    tags: [{bundle}]
---

# {name}

## When to use

- ...

## Procedure

1. ...

## Pitfalls

- ...

## Verification

- ...

## Efficiency

- Read narrowly (search first, then line ranges); write long output to files; keep chat replies short.

## Agent notes

<!-- shared:agent-notes - generated from shared/snippets/agent-notes.md; edit the snippet, not this block -->
<!-- /shared:agent-notes -->
"""


def die(msg):
    print(msg)
    sys.exit(1)


def new_bundle(name, description, targets):
    bdir = ROOT / "bundles" / name
    if bdir.exists():
        die(f"bundles/{name} already exists")
    (bdir / "skills").mkdir(parents=True)
    (bdir / "bundle.yaml").write_text(
        f"name: {name}\nversion: 0.1.0\ndescription: {description}\ntargets: [{', '.join(targets)}]\n"
        "model_need: light   # light | strong\n"
        "scope: project      # project (enabled per project) | user (everywhere)\n", encoding="utf-8")
    if "claude" in targets:
        (bdir / ".claude-plugin").mkdir()
        (bdir / ".claude-plugin/plugin.json").write_text(json.dumps(
            {"name": name, "version": "0.1.0", "description": description, "author": {"name": "Vimal"}}, indent=2) + "\n",
            encoding="utf-8")
        mp_path = ROOT / ".claude-plugin/marketplace.json"
        mp = json.loads(mp_path.read_text(encoding="utf-8"))
        mp["plugins"].append({"name": name, "source": f"./bundles/{name}", "description": description})
        mp_path.write_text(json.dumps(mp, indent=2) + "\n", encoding="utf-8")
    if "hermes" in targets:
        (bdir / "hermes").mkdir()
        (bdir / "hermes" / f"{name}.yaml").write_text(
            f"name: {name}\ndescription: {description}\nskills:\n  - TODO-first-skill\n", encoding="utf-8")
    print(f"created bundles/{name} (targets: {', '.join(targets)}). Add skills with: new_skill.py skill {name} <skill> \"...\"")


def new_skill(bundle, name, description):
    bdir = ROOT / "bundles" / bundle
    if not (bdir / "bundle.yaml").exists():
        die(f"no bundle '{bundle}' - create it first")
    if not NAME_RE.match(name) or len(name) > 64:
        die("skill name must be lowercase-hyphenated, max 64 chars")
    existing = {p.parent.name for p in (ROOT / "bundles").glob("*/skills/*/SKILL.md")}
    if name in existing:
        die(f"skill name '{name}' is already used - names must be unique across all bundles")
    if len(description) > 1024:
        die("description max 1024 chars")
    sdir = bdir / "skills" / name
    sdir.mkdir(parents=True)
    (sdir / "SKILL.md").write_text(SKILL.format(name=name, description=description, bundle=bundle), encoding="utf-8")
    print(f"created {sdir.relative_to(ROOT).as_posix()}/SKILL.md - now run: python scripts/sync_shared.py")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "bundle":
        tg = ["claude", "hermes"]
        if "--targets" in a:
            tg = a[a.index("--targets") + 1].split(",")
        new_bundle(a[1], a[2], tg)
    elif len(a) >= 4 and a[0] == "skill":
        new_skill(a[1], a[2], a[3])
    else:
        print(__doc__)
        sys.exit(1)
