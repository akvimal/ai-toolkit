#!/usr/bin/env python3
"""Fail if a bundle (its evals/ aside) changed without a higher version and a CHANGELOG.md entry. CI runs it on PRs.

  python scripts/check_versions.py [base-ref]    # default: origin/main
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import ROOT, bundles  # noqa: E402
from promote import git, has_changelog_entry, out, released_paths  # noqa: E402


def version_key(version: str):
    return tuple(int(part) for part in version.split("."))


def check(root: Path = ROOT, base: str = "origin/main") -> list[str]:
    import yaml

    errors = []
    fork = out(root, "merge-base", base, "HEAD")
    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    for bdir, m in bundles(root):
        path = f"bundles/{bdir.name}"
        if not git(root, "diff", "--quiet", fork, "HEAD", "--", *released_paths(bdir.name)).returncode:
            continue
        name, version = m["name"], str(m["version"])
        old = git(root, "show", f"{fork}:{path}/bundle.yaml")
        if not old.returncode:  # a new bundle has no earlier version to compare with
            before = str(yaml.safe_load(old.stdout)["version"])
            if version_key(version) <= version_key(before):
                errors.append(f"{name} changed but its version is {version} (was {before}) - bump it")
                continue
        if not has_changelog_entry(changelog, name, version):
            errors.append(f"CHANGELOG.md has no '## {name} {version}' entry")
    return errors


if __name__ == "__main__":
    found = check(base=sys.argv[1] if len(sys.argv) > 1 else "origin/main")
    for e in found:
        print(f"ERROR {e}")
    print(f"version check: {len(found)} error(s)")
    sys.exit(1 if found else 0)
