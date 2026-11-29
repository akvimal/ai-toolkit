#!/usr/bin/env python3
"""Checks that skill instructions required by an acceptance criterion are present.
They prove the text is there, not that a model follows it (that is what evals are for).
Run directly or via scripts/validate.py."""
import re
import sys
from pathlib import Path

SKILLS = Path(__file__).resolve().parent.parent / "bundles/sdlc/skills"

results = []


def check(label, text, *needles):
    flat = " ".join(text.split()).lower()
    missing = [n for n in needles if n.lower() not in flat]
    results.append(not missing)
    print(f"{'FAIL' if missing else 'PASS'} {label}" + (f" (missing {missing!r})" if missing else ""))


def read(path: str) -> str:
    return (SKILLS / path).read_text(encoding="utf-8")


def section(text: str, heading: str) -> str:
    """The `## ` section whose title starts with heading, or '' if there is none."""
    found = re.search(rf"^## {re.escape(heading)}.*?(?=^## |\Z)", text, re.M | re.S)
    return found.group(0) if found else ""


def test_design_system():
    step = section(read("init/SKILL.md"), "4.")
    template = read("init/templates/docs/sdlc/design-system.md")
    source = section(template, "Source")
    inputs = read("mockup/SKILL.md").split("## 1.")[0]
    build = read("build/SKILL.md")

    check("AC-1 init asks which of the three sources applies", step,
          "ask which source", "extract from code", "import a provided system", "start from a chosen library")
    check("AC-1 init records the answer under Source", step, "`## Source`", "docs/sdlc/design-system.md")
    check("AC-1 template has a Source section", source, "{{", "extracted", "provided", "library")
    check("AC-2 init records link or package and who wins", step, "link or package", "wins on conflict")
    check("AC-2 init never invents values", step, "not defined", "never invent")
    check("AC-2 template asks for link, package and conflict rule", source, "link or package", "on conflict")
    check("AC-3 mockup treats placeholders as missing and stops", inputs,
          "missing or still contains", "`{{`", "before mocking", "step 4", "../init/SKILL.md")
    check("AC-3 init offers two sources without UI code", step, "no UI code", "only the provided and library")
    check("AC-4 build reads the file before UI code", build,
          "docs/sdlc/design-system.md", "before writing any UI code", "listed components", "reason for any new component")
    check("AC-4 build handles a missing or unfilled file", build, "`{{`", "step 4", "../init/SKILL.md")
    check("AC-5 init skips a repo with no UI", step, "no UI", "do not ask")
    check("AC-5 init does not replace a filled file silently", step, "already filled", "diff", "yes")
    check("AC-5 init keeps values in a partly filled file", step,
          "partly filled", "keep the existing values", "only the placeholders", "show the diff and get a yes before saving")
    check("AC-3 init creates a missing file from the template", step,
          "file is missing", "copy", "templates/docs/sdlc/design-system.md")
    check("AC-2 init asks the conflict rule for a library", step,
          "ask which library, and which wins on conflict")
    check("AC-2 init states the conflict value for extraction", step,
          "link or package `not defined`, on conflict the code wins")
    plan = section(build, "2.")
    before_show = plan.split("Show the plan")[0]
    check("AC-4 build settles the design file before showing the plan", before_show,
          "docs/sdlc/design-system.md", "`{{`", "reason for any new component")


if __name__ == "__main__":
    test_design_system()
    failed = results.count(False)
    print(f"skill tests: {len(results) - failed}/{len(results)} passed")
    sys.exit(1 if failed else 0)
