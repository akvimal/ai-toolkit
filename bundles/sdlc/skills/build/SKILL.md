---
name: build
description: Implement an issue test-first on its own branch - feature mode (plan, tests, code), bugfix mode (reproduce, failing test, root cause, fix) or chore mode - with conventional commits. Use when an issue is ready to be coded.
metadata:
  hermes:
    category: sdlc
    tags: [sdlc, development]
---

# build - test-first implementation

Phase: dev. Deliverables: the branch and the tests.

## 0. Definition of Ready check (refuse if it fails)

Read `gh issue view <n>` and `docs/sdlc/definition-of-ready-done.md`.
- No issue number → stop; run **intake** first.
- An issue labelled `status/analysis` that has a spec, a branch or a `Returned to spec:` comment → stop; run **spec**. This holds even with an open PR or a requested-changes review.
- Standard or Full issue that has not reached `status/ready` → stop; finish **spec** (a Full issue gets `status/ready` only after spec sign-off, gate G3). An issue already `status/in-progress`, or returned from review (its latest review requests changes, as a review state or a `Verdict: request changes` line), can continue.
- On the Fast track there is no spec file: the issue's expected behaviour is AC-1 (further ones AC-2 ...), read from a bug's expected result, a chore's "Done when" or a feature's acceptance criteria. None stated → stop; run **intake**.
- Standard/Full without `docs/specs/<n>.md` or numbered ACs → stop; run **spec**.
- `mockup/required` without `mockup/approved` and the change touches UI → stop; run **mockup**.
- Work clearly bigger than assessed (new screens, sensitive data, schema change not in the spec) → stop and propose re-running **assess**.

## 1. Branch

From an up-to-date main: `git switch main && git pull && git switch -c <type>/<n>-<short-slug>` (feat/, fix/, chore/). Never commit on main. Set `status/in-progress` and remove `status/ready` or `status/in-review`. Continuing work: switch to the issue's existing branch instead.

## 2. Plan

**UI changes:** read `docs/sdlc/design-system.md` before planning and before writing any UI code. Use the listed components and tokens, follow its conflict rule, and give a reason for any new component in the plan and the PR.
If the file is missing or still contains any unfilled placeholder, first run step 4 of **init** (if that skill cannot be invoked, read `../init/SKILL.md` and follow the step).
Unfilled placeholders are the `{{…}}` strings from the template `../init/templates/docs/sdlc/design-system.md`, still unchanged in the file. Any other `{{` text, such as `style={{...}}` or `{{ value }}`, is real content.

List the files to change, the tests to write (one or more per AC, named with the AC id), and the triggered NFR checks from the spec. Show the plan; continue unless the user objects.

## 3. Mode

**Feature / chore**
1. Write tests for each AC first (names include the id, e.g. `AC-2 rejects expired authorization`). Run them; confirm they fail for the right reason.
2. Implement the smallest change that passes. Follow `AGENTS.md` conventions and reuse existing components and helpers.
3. Implement the NFR items (authorization, validation, timeouts, audit logging, masking, indexes, accessibility).

**Bugfix**
1. Reproduce: write a test that fails exactly as the bug report describes. Do not change production code before this test exists and fails.
2. Find the root cause (not just the symptom); state it in one sentence.
3. Fix with the smallest change; the test now passes. Keep it as a regression test.
4. Search for the same faulty pattern elsewhere and mention any hits.

## Return to spec

When an acceptance criterion turns out to be wrong, missing or untestable, stop coding the affected part. Never change an AC yourself, and never build one you know is wrong.

1. Commit finished work on the branch, so nothing is lost.
2. Comment the reason on the issue: `gh issue comment <n> --body "Returned to spec: AC-<k> is <wrong|missing|untestable> - <what was found> - <suggested wording>"`.
3. Move it back: `gh issue edit <n> --add-label status/analysis --remove-label <its current status label>`.
4. Tell the user, point to **spec** for `<n>`, and stop.

An unclear detail that does not change any AC is a question for the user, not a return.

## 4. Commit

Small commits, Conventional Commits with the issue: `feat(claims): add expiry check (#123)`, `fix(auth): ... (#123)`, `test: ...`, `chore: ...`.
No secrets, no PHI/PII in fixtures (use synthetic data), no unrelated refactors.

## Efficiency

- Read the spec's ACs and affected-modules list, then only those files (or the relevant ranges). For "where is X done?" across many files, use a sub-agent (delegated task with its own context, if your agent supports one).
- While iterating, run only the tests for the files you touched (e.g. `npx jest path/to/file`, `npx vitest run path`, `./mvnw -q test -Dtest=ClassName`). Leave the full suite to **ship**.
- Quiet test output (`--silent`, `-q`, `--reporter=dot`) and `| tail -n 40`; read the failure, not the log.
- Edit with targeted replacements; don't rewrite whole files or re-read files you just edited.
- If the session is already long when coding starts, start a fresh session and resume with the **route** skill for `#<n>` - the plan is in the spec.

## 5. Hand over

Run the fast checks (`bash scripts/quick-check.sh` if present, else lint + unit tests from `AGENTS.md`), fix failures, then point to **ship** for `<n>`.

## Agent notes

<!-- shared:agent-notes - generated from shared/snippets/agent-notes.md; edit the snippet, not this block -->
- **Skill names in bold** (e.g. **build**) are sibling skills in the `sdlc` bundle. Claude Code: `/sdlc:<name>` (the `/sdlc` shortcut runs **route**). Hermes: `/<name>`, or `/sdlc` (bundle) to start from **route**.
- **Fresh session**: Claude Code `/clear` (or `/compact` to continue); Hermes `/new` (or `/compress`).
- **Sub-agents**: Claude Code uses the plugin's agents (`code-reviewer`, `issue-analyst`) or the Explore agent for searches; Hermes delegates a task with the brief from this skill's `references/` folder. Without sub-agents, do the work in-session following the same brief.
- **Model**: steps marked strong in `bundle.yaml` need a capable model; on a small local model, prefer the Fast track.
<!-- /shared:agent-notes -->
