#!/usr/bin/env python3
"""Validate the whole toolkit. Run before every commit; CI runs it on every PR.

  python scripts/validate.py            # all checks
  python scripts/validate.py --no-tests # skip hook tests (e.g. no bash available)

Checks: JSON/YAML parse, Agent Skills limits, unique skill names, portability lint,
bundle <-> Claude manifest consistency, Hermes bundle files, shared-copy drift,
shell syntax, hook and release behaviour tests, and Hermes name shadowing (warning).
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _common import SCOPES, bundle_scope, bundles, load_yaml, skill_dirs, split_frontmatter  # noqa: E402

errors: list[str] = []
warnings: list[str] = []
SKIP_DIRS = {".git", "node_modules", "dist", "__pycache__"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
KNOWN_TARGETS = {"claude", "hermes", "codex"}

# Words that tie a skill body to one agent. Allowed only in the "## Agent notes" section
# (or anywhere in single-target bundles).
PROVIDER_TERMS = {
    "claude": [r"AskUserQuestion", r"\bSkill tool\b", r"\bExplore\b", r"\$ARGUMENTS", r"CLAUDE_PLUGIN_ROOT",
               r"(?<![\w/])/(clear|compact|context|model|plugin)\b", r"/sdlc:", r"\bClaude Code\b", r"\bCLAUDE\.md\b"],
    "hermes": [r"\bskill_view\b", r"\bdelegate_task\b", r"(?<![\w/])/(new|compress)\b", r"~/.hermes"],
}


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT)).replace("\\", "/")


def files(*suffixes):
    for p in ROOT.rglob("*"):
        if p.is_file() and p.suffix in suffixes and not (set(p.relative_to(ROOT).parts) & SKIP_DIRS):
            yield p


def check_parse():
    for p in files(".json"):
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:
            errors.append(f"{rel(p)}: invalid JSON - {e}")
    for p in files(".yml", ".yaml"):
        try:
            load_yaml(p)
        except Exception as e:
            errors.append(f"{rel(p)}: invalid YAML - {e}")


def frontmatter(path: Path):
    fm_text, body = split_frontmatter(path.read_text(encoding="utf-8"))
    if fm_text is None:
        errors.append(f"{rel(path)}: missing --- frontmatter")
        return None, body
    try:
        import yaml
        return yaml.safe_load(fm_text) or {}, body
    except Exception as e:
        errors.append(f"{rel(path)}: frontmatter is not valid YAML - {e}")
        return None, body


def strip_for_lint(body: str) -> str:
    """Keep line numbers stable: blank out excluded regions instead of deleting them."""
    blank = lambda m: "\n" * m.group(0).count("\n")  # noqa: E731
    body = body.split("\n## Agent notes", 1)[0]
    body = re.sub(r"```.*?```", blank, body, flags=re.S)  # code blocks show commands, not instructions
    # Deliberate per-agent content (e.g. a setup table) is wrapped in agent-specific markers.
    return re.sub(r"<!-- agent-specific -->.*?<!-- /agent-specific -->", blank, body, flags=re.S)


def check_bundles():
    seen: dict[str, str] = {}
    marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    listed = {p["name"]: p for p in marketplace.get("plugins", [])}

    for bdir, m in bundles():
        b = rel(bdir)
        for key in ("name", "version", "description", "targets"):
            if not m or key not in m:
                errors.append(f"{b}/bundle.yaml: missing '{key}'")
        if not m:
            continue
        if m.get("name") != bdir.name:
            errors.append(f"{b}/bundle.yaml: name '{m.get('name')}' must equal folder name '{bdir.name}'")
        if bundle_scope(m) not in SCOPES:
            errors.append(f"{b}/bundle.yaml: scope must be one of {', '.join(SCOPES)}")
        targets = set(m.get("targets") or [])
        if targets - KNOWN_TARGETS:
            errors.append(f"{b}/bundle.yaml: unknown targets {sorted(targets - KNOWN_TARGETS)}")

        # Claude adapter
        if "claude" in targets:
            pj = bdir / ".claude-plugin/plugin.json"
            if not pj.exists():
                errors.append(f"{b}: targets claude but has no .claude-plugin/plugin.json")
            else:
                pdata = json.loads(pj.read_text(encoding="utf-8"))
                if pdata.get("name") != m.get("name"):
                    errors.append(f"{rel(pj)}: name must be '{m.get('name')}'")
                if pdata.get("version") != str(m.get("version")):
                    errors.append(f"{rel(pj)}: version {pdata.get('version')} != bundle.yaml {m.get('version')} - bump both")
            entry = listed.get(m["name"])
            if not entry:
                errors.append(f".claude-plugin/marketplace.json: bundle '{m['name']}' targets claude but is not listed")
            elif entry.get("source") != f"./bundles/{bdir.name}":
                errors.append(f".claude-plugin/marketplace.json: '{m['name']}' source should be ./bundles/{bdir.name}")
            for agent in sorted((bdir / "agents").glob("*.md")):
                fm, _ = frontmatter(agent)
                if fm is not None and not (fm.get("name") and fm.get("description")):
                    errors.append(f"{rel(agent)}: agent needs name and description")

        # Skills
        skills_here = set()
        for sdir in skill_dirs(bdir):
            sk = sdir / "SKILL.md"
            fm, body = frontmatter(sk)
            if fm is None:
                continue
            name, desc = fm.get("name"), fm.get("description")
            if name != sdir.name:
                errors.append(f"{rel(sk)}: name '{name}' must equal folder name '{sdir.name}'")
            if not name or not NAME_RE.match(str(name)) or len(str(name)) > 64:
                errors.append(f"{rel(sk)}: name must be lowercase-hyphenated, max 64 chars")
            if not desc or len(str(desc)) > 1024:
                errors.append(f"{rel(sk)}: description required, max 1024 chars (has {len(str(desc or ''))})")
            if name in seen:
                errors.append(f"{rel(sk)}: skill name '{name}' already used in {seen[name]} - names must be unique (Hermes has no plugin prefix)")
            seen[name] = rel(sk)
            skills_here.add(name)
            if len(targets) > 1:
                text = strip_for_lint(body)
                for provider, pats in PROVIDER_TERMS.items():
                    for pat in pats:
                        for mt in re.finditer(pat, text):
                            line = text[: mt.start()].count("\n") + 1
                            errors.append(f"{rel(sk)}: '{mt.group(0)}' is {provider}-specific (body line ~{line}) - "
                                          "move it to '## Agent notes' or phrase it neutrally")

        # Hermes adapter
        if "hermes" in targets:
            for hb in sorted((bdir / "hermes").glob("*.yaml")):
                data = load_yaml(hb) or {}
                listed_skills = data.get("skills") or []
                if not listed_skills:
                    errors.append(f"{rel(hb)}: Hermes bundle needs a non-empty 'skills' list")
                for s in listed_skills:
                    if s not in skills_here:
                        errors.append(f"{rel(hb)}: lists skill '{s}' which is not in {b}/skills")

    for name in listed:
        if not (ROOT / "bundles" / name / "bundle.yaml").exists():
            errors.append(f".claude-plugin/marketplace.json: lists '{name}' but bundles/{name}/bundle.yaml does not exist")
    return seen


def check_hermes_shadowing(names: dict):
    local = Path(os.environ.get("HERMES_HOME", Path.home() / ".hermes")) / "skills"
    if not local.is_dir():
        return
    for sk in local.rglob("SKILL.md"):
        fm_text, _ = split_frontmatter(sk.read_text(encoding="utf-8", errors="ignore"))
        m = re.search(r"^name:\s*['\"]?([^'\"\n]+)", fm_text or "", re.M)
        n = m.group(1).strip() if m else sk.parent.name
        if n in names:
            warnings.append(f"Hermes: local skill '{n}' ({sk}) shadows {names[n]} - Hermes loads local skills before external_dirs")


def check_sync():
    r = subprocess.run([sys.executable, str(ROOT / "scripts/sync_shared.py"), "--check"], capture_output=True, text=True)
    if r.returncode:
        errors.append("shared copies out of date - run: python scripts/sync_shared.py\n" + r.stdout.rstrip())


def check_shell():
    bash = shutil.which("bash")
    if not bash:
        warnings.append("bash not found - shell syntax checks skipped")
        return
    scripts = [p for p in ROOT.rglob("*") if p.is_file() and not (set(p.relative_to(ROOT).parts) & SKIP_DIRS)
               and (p.suffix == ".sh" or p.parent.name in {"git-hooks", ".githooks"}) and p.suffix != ".md"]
    for p in scripts:
        r = subprocess.run([bash, "-n", str(p)], capture_output=True, text=True)
        if r.returncode:
            errors.append(f"{rel(p)}: bash syntax error - {r.stderr.strip()}")


def check_claude_cli():
    """Run Claude Code's own validator when the CLI is installed (skipped in CI without it)."""
    claude = shutil.which("claude")
    if not claude:
        return
    targets = [ROOT] + [d for d, m in bundles() if "claude" in (m.get("targets") or [])]
    for t in targets:
        try:
            r = subprocess.run([claude, "plugin", "validate", str(t)], capture_output=True, encoding="utf-8",
                               errors="replace", timeout=120)
        except subprocess.TimeoutExpired:
            warnings.append(f"claude plugin validate {rel(t) if t != ROOT else '.'}: timed out")
            continue
        if r.returncode:
            errors.append(f"claude plugin validate {rel(t) if t != ROOT else '.'} failed:\n{(r.stdout + r.stderr).strip()[-1500:]}")


def run_tests():
    for test in ("test_hooks.py", "test_release.py", "test_skills.py", "test_publish.py"):
        r = subprocess.run([sys.executable, str(ROOT / "tests" / test)], capture_output=True, text=True)
        print(r.stdout.rstrip())
        if r.returncode:
            errors.append(f"{test} failed (see above)" + ("\n" + r.stderr.rstrip() if r.stderr.strip() else ""))


if __name__ == "__main__":
    check_parse()
    names = check_bundles()
    check_hermes_shadowing(names)
    check_sync()
    check_shell()
    check_claude_cli()
    if "--no-tests" not in sys.argv:
        run_tests()
    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    print(f"\n{len(names)} skills checked - {len(errors)} error(s), {len(warnings)} warning(s)")
    sys.exit(1 if errors else 0)
