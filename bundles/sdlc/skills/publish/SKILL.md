---
name: publish
description: Copy BA and QA deliverables (discovery, spec, QA report and CSV) from docs/ to the shared folder set in .sdlc.local.yml, as .docx and .csv, so stakeholders read them without git. Use after discover, spec or review writes a deliverable, or when asked to publish or share one.
metadata:
  hermes:
    category: sdlc
    tags: [sdlc, development]
---

# publish - copy deliverables to the shared folder

Phase: any (called by **discover**, **spec** and **review**). One-way copy; `docs/` stays the source.

## Steps

1. Pick the files: `docs/discovery/<n>.md`, `docs/specs/<n>.md`, `docs/qa/<n>.md`, `docs/qa/<n>.csv` - only the ones the calling step just wrote.
2. Run `python <this skill's folder>/scripts/publish.py <n> <file> [<file> ...]` from the repo root.
3. Report its output in one line. It prints `<shared folder>/<n>/<name>`; show exactly that, never the real path.

What the script does: reads `shared_folder` from `.sdlc.local.yml`; writes `<shared folder>/<n>/discovery.docx`, `spec.docx`, `qa.docx` and `qa.csv`; overwrites those names and touches nothing else. Only `docs/{discovery,specs,qa}/<n>.md` and `<n>.csv` up to 1 MB are accepted, and `<n>` must be a positive integer. Put the path alone on the `shared_folder:` line (no trailing `# comment`).

## Setup

Create `.sdlc.local.yml` at the repo root (it is git-ignored; **init** adds the line to `.gitignore` when missing):

```
shared_folder: <path to your shared folder>
```

## Rules

- Never fail the calling step: an unset, missing or read-only folder gives one warning and `docs/` stays the source. A file that will not convert to `.docx` is copied as `.md` with a warning.
- Never commit, comment or put in a PR the real folder path; use `<shared folder>`. Publishing changes nothing in the repo.
- The `.docx` keeps headings, paragraphs, bullets, tables and bold; other text stays as plain paragraphs.

## Efficiency

- Run the script; do not read the files or convert them yourself. Its one-line output is the whole report.

## Agent notes

<!-- shared:agent-notes - generated from shared/snippets/agent-notes.md; edit the snippet, not this block -->
- **Skill names in bold** (e.g. **build**) are sibling skills in the `sdlc` bundle. Claude Code: `/sdlc:<name>` (the `/sdlc` shortcut runs **route**). Hermes: `/<name>`, or `/sdlc` (bundle) to start from **route**.
- **Fresh session**: Claude Code `/clear` (or `/compact` to continue); Hermes `/new` (or `/compress`).
- **Sub-agents**: Claude Code uses the plugin's agents (`code-reviewer`, `issue-analyst`) or the Explore agent for searches; Hermes delegates a task with the brief from this skill's `references/` folder. Without sub-agents, do the work in-session following the same brief.
- **Model**: steps marked strong in `bundle.yaml` need a capable model; on a small local model, prefer the Fast track.
<!-- /shared:agent-notes -->
