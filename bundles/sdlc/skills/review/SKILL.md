---
name: review
description: Review a pull request against the project standards - correctness, tests per acceptance criterion, triggered NFR evidence, security, scope (no gold-plating or partial Must) and drift from the approved mockup. Use on every PR before merge.
metadata:
  hermes:
    category: sdlc
    tags: [sdlc, development]
---

# review - standards review (gate G4)

Phase: QA. Deliverable: `docs/qa/<n>.md` and `docs/qa/<n>.csv`, with the verdict.

Get the material: `gh pr view <pr> --json title,body,files,labels,closingIssuesReferences`, the linked issue's labels, and the spec path. On the Fast track there is no spec file: the issue's expected behaviour is AC-1 (further ones AC-2 ...); give the reviewer the issue number in place of the spec path. The diff itself is read by the reviewer agent, not here.

Delegate the line-by-line code review to a reviewer sub-agent with fresh context, so the review is not graded by the session that wrote the code. Give it `references/reviewer-brief.md`, the PR number, the spec path and the NFR table. Without sub-agents, follow the brief yourself, starting from the diff as if seeing it for the first time. Then check the process items yourself:

## Checklist

1. **Traceability**: `Closes #n` present; every AC has a test that would fail without the change.
2. **Tests**: assertions check behaviour, not just "no exception"; edge and error cases from the ACs covered.
3. **NFRs**: every triggered NFR has evidence or an approved waiver issue. Missing evidence blocks approval.
4. **Security and privacy**: authorization on new endpoints, input validation, no secrets, no PHI/PII in logs, URLs or error messages.
5. **Scope**: nothing built that the spec did not ask for (gold-plating); no Must item delivered only in part.
6. **UX**: built UI matches the approved mockup; empty/loading/error states present; only design-system components unless justified.
7. **Maintainability**: follows `AGENTS.md` conventions; no dead code; names say what things do.

## QA report

Write the QA report on the PR branch with the verdict, using `references/qa-report.md`: `docs/qa/<n>.md` (AC to test map, NFR evidence, verdict) and `docs/qa/<n>.csv` (one row per AC: id, test, result). On the Fast track there is no spec: take the ACs from the issue's acceptance behaviour (AC-1 ...). Commit both files to the PR branch, then run **publish** for them (if that skill cannot be invoked, read `../publish/SKILL.md`); it warns and carries on when no shared folder is set.

## Output

Post one review. Start its body with `Verdict: approve` or `Verdict: request changes`, then blocking items first, each with file:line and the fix, and non-blocking suggestions under a separate heading.

Check who you are first: compare `gh pr view <pr> --json author -q .author.login` with `gh api user -q .login`.
- **Your own PR** (same login): `gh pr review <pr> --comment --body-file <file>`. Do not attempt `--approve` or `--request-changes`; GitHub rejects both. The comment records the G4 verdict and the merge decision stays with the person.
- **Someone else's PR**: `--approve` when nothing blocks, otherwise `--request-changes`.

**A bad AC.** If an acceptance criterion is wrong, missing or untestable, the verdict is `Verdict: request changes`, even when the code matches it. After posting the review, follow steps 2-4 of "Return to spec" in **build** (if that skill cannot be invoked, read `../build/SKILL.md`). The next step is then **spec**, not **build**.

Solo is the default: the recorded verdict plus the person's merge is gate G4. A project may require more (such as a second person's approval) in `docs/sdlc/definition-of-ready-done.md` or branch protection; follow that, never less.

After merge, the issue closes automatically via `Closes #n`.

## Efficiency

- Give the reviewer the PR number and the spec path, not pasted diffs or files; it reads what it needs in its own context, and only its findings come back.
- Do the process checklist from the PR body, labels and file list (`gh pr view --json`), without reading the full diff yourself.
- Large PRs (more than about 800 changed lines): ask whether to split before reviewing.

## Agent notes

<!-- shared:agent-notes - generated from shared/snippets/agent-notes.md; edit the snippet, not this block -->
- **Skill names in bold** (e.g. **build**) are sibling skills in the `sdlc` bundle. Claude Code: `/sdlc:<name>` (the `/sdlc` shortcut runs **route**). Hermes: `/<name>`, or `/sdlc` (bundle) to start from **route**.
- **Fresh session**: Claude Code `/clear` (or `/compact` to continue); Hermes `/new` (or `/compress`).
- **Sub-agents**: Claude Code uses the plugin's agents (`code-reviewer`, `issue-analyst`) or the Explore agent for searches; Hermes delegates a task with the brief from this skill's `references/` folder. Without sub-agents, do the work in-session following the same brief.
- **Model**: steps marked strong in `bundle.yaml` need a capable model; on a small local model, prefer the Fast track.
<!-- /shared:agent-notes -->
- Reviewer brief for any agent: `references/reviewer-brief.md` (the Claude `code-reviewer` agent embeds the same text).
