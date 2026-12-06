---
name: spec
description: Write the specification for an issue - user story, numbered acceptance criteria, scope, affected modules and the NFRs triggered by the change with measurable targets and how each is verified. Use on Standard and Full track issues after discovery (and mockup approval when required), and on any issue returned because an acceptance criterion was wrong.
metadata:
  hermes:
    category: sdlc
    tags: [sdlc, development]
---

# spec - acceptance criteria and NFRs

Phase: BA. Deliverable: `docs/specs/<n>.md`.

Inputs: the issue, `docs/discovery/<n>.md`, approved mockup, `docs/sdlc/nfr-baseline.md`, `docs/sdlc/nfr-triggers.md`, and the code the change touches (read it - name real modules and files).

## Write `docs/specs/<n>.md`

```
# Spec - #<n> <title>
## User story            As a <role>, I want <capability> so that <outcome from discovery>.
## Acceptance criteria   AC-1 Given ... When ... Then ...   (each one testable; include error and edge cases)
## Out of scope
## Affected modules      (real paths; API endpoints; DB tables)
## UX                    (mockup link; states; wording; accessibility; rollout note if users must be told)
## NFRs                  (table below)
## Test plan             (AC-n → test type and location)
## Risks and open questions
```

## NFR section

1. Apply `nfr-triggers.md` to the change type(s): API, PHI/PII or financial data, schema, UI, external call, background job, new dependency.
2. Start from the baseline targets; override only with a reason.
3. One row per triggered NFR - measurable, with its check:

| NFR | Target | Verified by |
|---|---|---|
| Authorization | Only role X can call POST /claims; others get 403 | Integration test AC-NFR-1 |
| Performance | Search over 50k claims p95 < 500 ms | k6 smoke in CI |
| Audit | Viewing a record writes user, time, record id | Unit + integration test |

If a target cannot be met now, record a waiver: reason, risk, follow-up issue (create it), and add label `nfr/waiver` to the issue.

## Returned issues

An issue with a `Returned to spec:` comment came back from **build** or **review** because an AC was wrong, missing or untestable.

1. Read that comment, then update only the affected ACs, in the spec on the issue's branch if one exists. Keep AC ids stable: a new AC takes the next number, a dropped one stays listed as removed. Update the test plan and NFRs the change touches.
2. Note each change in the spec under `## Changes`: date, AC id, old wording, new wording, reason, accepted by.
3. On the Fast track there is no spec file: edit the ACs in the issue body and record the same note as an issue comment.
4. Show the old and new wording and get a yes before setting `status/ready`. A Full issue must sign off again (gate G3); the earlier sign-off does not cover changed ACs.
5. Set `status/ready`, remove `status/analysis`, and point to **build** for `<n>`.

Solo is the default: the person you are working with accepts the change. A project may name who accepts it in `docs/sdlc/definition-of-ready-done.md`; follow that.

## Efficiency

- Read the discovery file and the mockup notes, not the session history. Find affected modules with `grep`/`rg` and read only the relevant functions.
- The spec stays within about 2 pages: one line per AC, one row per triggered NFR, no restated background.
- For a large codebase, ask a sub-agent (delegated task with its own context, if your agent supports one) "which files handle <X>?" rather than scanning yourself.

## Publish

After writing or changing `docs/specs/<n>.md`, run **publish** for it (if that skill cannot be invoked, read `../publish/SKILL.md`). It warns and carries on when no shared folder is set.

## Gate

- Standard: post a short comment linking the spec and set `status/ready`.
- Full (gate G3): ask the user to sign off the ACs and NFR targets before setting `status/ready`.
Next step: **build** for `<n>`.

## Agent notes

<!-- shared:agent-notes - generated from shared/snippets/agent-notes.md; edit the snippet, not this block -->
- **Skill names in bold** (e.g. **build**) are sibling skills in the `sdlc` bundle. Claude Code: `/sdlc:<name>` (the `/sdlc` shortcut runs **route**). Hermes: `/<name>`, or `/sdlc` (bundle) to start from **route**.
- **Fresh session**: Claude Code `/clear` (or `/compact` to continue); Hermes `/new` (or `/compress`).
- **Sub-agents**: Claude Code uses the plugin's agents (`code-reviewer`, `issue-analyst`) or the Explore agent for searches; Hermes delegates a task with the brief from this skill's `references/` folder. Without sub-agents, do the work in-session following the same brief.
- **Model**: steps marked strong in `bundle.yaml` need a capable model; on a small local model, prefer the Fast track.
<!-- /shared:agent-notes -->
