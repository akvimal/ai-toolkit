---
name: ship
description: Verify a branch with the same checks CI runs, then open a pull request that links the issue, maps every acceptance criterion to its test, lists NFR evidence and shows screenshots against the approved mockup. Use when implementation on a branch is complete.
metadata:
  hermes:
    category: sdlc
    tags: [sdlc, development]
---

# ship - verify, then open the PR

Phase: dev. Deliverable: the pull request.

## 1. Verify (same as CI)

Run the commands listed in `AGENTS.md` under "Quality checks", in order: lint, typecheck, unit tests with coverage, integration tests, security (dependency audit, Semgrep if installed), build.
- Any failure → fix it on the branch, commit, re-run. Do not open the PR red.
- Coverage lower than main → add tests or explain why in the PR.

Efficiency: run the full suite once, with quiet output piped through `| tail -n 40`; on failure, re-run only the failing tests until green, then the full suite one final time. Report results as pass/fail counts, not logs.

## 2. Collect evidence

- **AC → test map**: for each AC in `docs/specs/<n>.md`, the test file and test name that proves it. On the Fast track there is no spec file: the issue's expected behaviour is AC-1 (further ones AC-2 ...); take them from the issue (`gh issue view <n> --json body`).
- **NFR table**: each triggered NFR → how it was met → evidence (test, scan output, measurement), or the waiver issue.
- **UI**: screenshots of what was built next to the approved mockup (`docs/mockups/<n>/`). Note any intentional difference.

## 3. Open the PR

Fill `.github/pull_request_template.md` completely, then:

```
git push -u origin HEAD
gh pr create --title "<type>(<scope>): <summary> (#<n>)" --body-file <filled template>
```

The body must contain `Closes #<n>` (CI checks it). Set the issue to `status/in-review`, then point to **review** for `<pr>`.

## Agent notes

<!-- shared:agent-notes - generated from shared/snippets/agent-notes.md; edit the snippet, not this block -->
- **Skill names in bold** (e.g. **build**) are sibling skills in the `sdlc` bundle. Claude Code: `/sdlc:<name>` (the `/sdlc` shortcut runs **route**). Hermes: `/<name>`, or `/sdlc` (bundle) to start from **route**.
- **Fresh session**: Claude Code `/clear` (or `/compact` to continue); Hermes `/new` (or `/compress`).
- **Sub-agents**: Claude Code uses the plugin's agents (`code-reviewer`, `issue-analyst`) or the Explore agent for searches; Hermes delegates a task with the brief from this skill's `references/` folder. Without sub-agents, do the work in-session following the same brief.
- **Model**: steps marked strong in `bundle.yaml` need a capable model; on a small local model, prefer the Fast track.
<!-- /shared:agent-notes -->
