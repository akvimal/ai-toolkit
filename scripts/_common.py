"""Shared helpers for toolkit scripts. Standard library only, plus PyYAML if installed."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Released toolkit: installed agents read this branch of this repo, never a working copy.
REPO = "akvimal/ai-toolkit"
STABLE = "stable"


def load_yaml(path: Path):
    text = Path(path).read_text(encoding="utf-8")
    try:
        import yaml  # type: ignore
    except ImportError as exc:  # pragma: no cover
        raise SystemExit("PyYAML is required: pip install pyyaml") from exc
    return yaml.safe_load(text)


def split_frontmatter(text: str):
    """Return (frontmatter_text, body) for a markdown file with --- frontmatter."""
    if not text.startswith("---"):
        return None, text
    end = text.find("\n---", 3)
    if end == -1:
        return None, text
    return text[3:end].strip("\n"), text[end + 4:]


def bundles(root: Path = ROOT):
    """Yield (bundle_dir, manifest dict) for every bundle with a bundle.yaml."""
    for manifest in sorted((root / "bundles").glob("*/bundle.yaml")):
        yield manifest.parent, load_yaml(manifest)


SCOPES = ("user", "project")


def bundle_scope(manifest: dict) -> str:
    """Where a bundle is installed: for the user, or only in chosen projects (the default)."""
    return manifest.get("scope") or "project"


def skill_dirs(bundle_dir: Path):
    return sorted(p.parent for p in (bundle_dir / "skills").glob("*/SKILL.md"))
