#!/usr/bin/env python3
"""Copy shared sources into bundles (see shared/sync.yaml).

  python scripts/sync_shared.py          # write copies
  python scripts/sync_shared.py --check  # exit 1 if anything is out of date (used by validate.py)
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _common import load_yaml  # noqa: E402

BLOCK_RE = re.compile(
    r"(<!-- shared:(?P<name>[a-z0-9-]+)[^\n]*-->\n)(?P<body>.*?)(<!-- /shared:(?P=name) -->)",
    re.S,
)


def sync(check: bool) -> list[str]:
    cfg = load_yaml(ROOT / "shared" / "sync.yaml")
    stale: list[str] = []

    for src, dests in (cfg.get("files") or {}).items():
        src_path = ROOT / src
        if not src_path.exists():
            stale.append(f"missing source: {src}")
            continue
        data = src_path.read_bytes()
        for dest in dests:
            dest_path = ROOT / dest
            if dest_path.exists() and dest_path.read_bytes() == data:
                continue
            stale.append(f"file copy out of date: {dest} (from {src})")
            if not check:
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src_path, dest_path)
                shutil.copymode(src_path, dest_path)

    snippets = ROOT / "shared" / "snippets"
    for folder in cfg.get("blocks_in") or []:
        for path in sorted((ROOT / folder).rglob("*")):
            if not path.is_file() or path.suffix not in {".md", ".yaml", ".yml"}:
                continue
            text = path.read_text(encoding="utf-8")
            if "<!-- shared:" not in text:
                continue

            def fill(m: re.Match) -> str:
                snippet = snippets / f"{m.group('name')}.md"
                if not snippet.exists():
                    stale.append(f"unknown snippet '{m.group('name')}' in {path.relative_to(ROOT)}")
                    return m.group(0)
                body = snippet.read_text(encoding="utf-8")
                if not body.endswith("\n"):
                    body += "\n"
                return m.group(1) + body + m.group(4)

            new = BLOCK_RE.sub(fill, text)
            if new != text:
                stale.append(f"block out of date: {path.relative_to(ROOT)}")
                if not check:
                    path.write_text(new, encoding="utf-8")
    return stale


if __name__ == "__main__":
    check = "--check" in sys.argv
    problems = sync(check)
    if check:
        for p in problems:
            print(f"  {p}")
        sys.exit(1 if problems else 0)
    print("\n".join(problems) if problems else "already in sync")
