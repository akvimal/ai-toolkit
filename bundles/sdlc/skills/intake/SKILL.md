---
name: intake
description: Classify a new request (bug, feature, chore, spike), check for duplicates, assess impact, pick the delivery track and mockup need, and create or update the GitHub issue. Use at the start of every new piece of work, or with an issue number to promote a parked issue.
metadata:
  hermes:
    category: sdlc
    tags: [sdlc, development]
---

# intake - classify and route

Standards: `docs/sdlc/priority-rubric.md`, `docs/sdlc/nfr-triggers.md`. Missing → suggest **init**.
Never write code in this skill.

## Steps

1. **Restate** the request in one sentence. If an issue number was given, read it: `gh issue view <n> --json title,body,labels` (add `--comments` only if the body is unclear).
2. **Find existing work**: `gh issue list --state all --search "<key words>" --limit 10 --json number,title,state,labels`. Open a match's body only if its title is a likely duplicate.
   An open or parked match → offer to reuse it (update instead of create).
3. **Classify**
   - `bug`: existing behaviour is wrong → need steps to reproduce, expected vs actual, environment
   - `feature`: new behaviour → need the user problem and who has it
   - `chore`: refactor, dependency, config, docs; no behaviour change
   - `spike`: time-boxed research; output is a write-up, not production code
4. **Clarify**: ask at most 3 questions, one at a time, and only if the answer changes classification, scope or priority.
5. **Size**: S (under half a day), M (1-2 days), L (more than 2 days → propose a split into M-or-smaller issues).
6. **Assess**: follow **assess** (priority, impact, NFR risk, track).
7. **Mockup decision** (UI changes only):
   - `mockup/required`: new screen or flow, layout change, several roles, customer-facing, or two developers could build it differently from the text
   - `mockup/light`: small visible change (field, button, wording) → annotated before/after
   - `mockup/not-needed`: backend only, refactor, bug restoring intended behaviour (record the reason)
8. **Gate G1**: show a compact summary - type, size, priority + reason, track, mockup decision, NFR triggers - and ask the user to confirm or change. Business priority is the user's call.
9. **Write the issue** using the matching template's sections (`.github/ISSUE_TEMPLATE/`):
   `gh issue create --title "..." --body-file <tmp> --label "type/<t>,priority/<p>,track/<k>,size/<s>,status/<st>"` (+ mockup label).
   Status: Fast or Standard with enough detail → `status/ready`; Full → `status/analysis`; `priority/could` → `status/parked` unless the user wants it now.
10. **Next step**: tell the user the next command:
    - Fast → **build** for `<n>`
    - Standard → **discover** for `<n>` (lite) then **mockup** if needed, then **spec**
    - Full → **discover** for `<n>`

## Efficiency

Intake decides; it does not investigate. Do not read source code here beyond one `grep` to confirm a module name. Write the issue body to a temp file and pass `--body-file`; don't echo it back in chat - show the G1 summary only.

## Agent notes

<!-- shared:agent-notes - generated from shared/snippets/agent-notes.md; edit the snippet, not this block -->
- **Skill names in bold** (e.g. **build**) are sibling skills in the `sdlc` bundle. Claude Code: `/sdlc:<name>` (the `/sdlc` shortcut runs **route**). Hermes: `/<name>`, or `/sdlc` (bundle) to start from **route**.
- **Fresh session**: Claude Code `/clear` (or `/compact` to continue); Hermes `/new` (or `/compress`).
- **Sub-agents**: Claude Code uses the plugin's agents (`code-reviewer`, `issue-analyst`) or the Explore agent for searches; Hermes delegates a task with the brief from this skill's `references/` folder. Without sub-agents, do the work in-session following the same brief.
- **Model**: steps marked strong in `bundle.yaml` need a capable model; on a small local model, prefer the Fast track.
<!-- /shared:agent-notes -->
