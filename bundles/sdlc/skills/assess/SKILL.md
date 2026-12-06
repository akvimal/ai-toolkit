---
name: assess
description: 'Rate priority and impact: MoSCoW, severity, security and data risk, effort and delivery track. Use when the user asks how urgent or important a bug, request or issue is, or to assess or prioritise it.'
metadata:
  hermes:
    category: sdlc
    tags: [sdlc, development]
---

# assess - impact and priority

Phase: BA. Deliverable: the issue's Impact section.

Rules come from `docs/sdlc/priority-rubric.md` and `docs/sdlc/nfr-triggers.md`. The agent proposes; the user decides priority.

## Produce this Impact section (add it to the issue body)

```
## Impact
- Who is affected: <roles> - <how many: all users / one client / internal admins>
- Business impact: <revenue | cost | compliance | operations | reputation - one line each, only those that apply>
- UX impact: <changes a familiar flow? new screens or states? wording? accessibility? breaking change users must be told about?>
- Cost of not doing it: <what happens if it waits 3 months>
- Effort: <S | M | L>
- NFR triggers: <from nfr-triggers.md, e.g. API, PHI/PII, schema, UI> - risk <high | medium | low>
- Recommendation: priority/<must|should|could|wont> - <one-line reason>; quadrant <quick win | plan it | batch | won't>; track/<fast|standard|full>
```

## Priority rules (summary - the rubric file wins if it differs)

- **Must**: compliance, security, PHI/PII or financial data integrity; core flow broken with no workaround; contractual commitment
- **Should**: clear value, but a workaround exists or it can wait one cycle
- **Could**: polish, convenience, small UX improvements
- **Won't (now)**: low value for the effort or not aligned → park or close as not planned
- **Bugs**: S1 data loss / security / outage → Must · S2 core flow broken → Must or Should by reach · S3 degraded with workaround → Should or Could · S4 cosmetic → Could

## Track rules

- **Fast**: chore, S3/S4 bug, wording/config, size S, no sensitive data
- **Standard**: size M feature, S2 bug, small visible UI change
- **Full**: size L, new screen or flow, PHI/PII or financial data, external integration, or high NFR risk
- Escalation: anything touching PHI/PII or financial data gets the full NFR section in its spec, whatever the track.

Return the section and the recommended labels; do not apply labels yourself unless the calling skill says the user approved.

## Efficiency

Assess from what is already known (the request, the issue, the rubric). Read code only to answer one specific question, such as whether a feature touches a PHI table, and then with `grep`, not whole files. The Impact section stays under 12 lines.

## Agent notes

<!-- shared:agent-notes - generated from shared/snippets/agent-notes.md; edit the snippet, not this block -->
- **Skill names in bold** (e.g. **build**) are sibling skills in the `sdlc` bundle. Claude Code: `/sdlc:<name>` (the `/sdlc` shortcut runs **route**). Hermes: `/<name>`, or `/sdlc` (bundle) to start from **route**.
- **Fresh session**: Claude Code `/clear` (or `/compact` to continue); Hermes `/new` (or `/compress`).
- **Sub-agents**: Claude Code uses the plugin's agents (`code-reviewer`, `issue-analyst`) or the Explore agent for searches; Hermes delegates a task with the brief from this skill's `references/` folder. Without sub-agents, do the work in-session following the same brief.
- **Model**: steps marked strong in `bundle.yaml` need a capable model; on a small local model, prefer the Fast track.
<!-- /shared:agent-notes -->
