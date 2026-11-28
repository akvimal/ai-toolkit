---
name: idea
description: 'Record a "maybe later" thought, idea or plan so it is not lost: park it, discard it or develop it now. Use whenever the user mentions something for later, "some day", "what if" or "don''t let me forget", instead of only acknowledging it.'
metadata:
  hermes:
    category: sdlc
    tags: [sdlc, development]
---

# idea - capture, park or discard

Read `docs/sdlc/priority-rubric.md` if present.

1. **Capture** in at most 5 lines: problem, rough approach, who benefits, value, open questions.
   If a plan was already drafted in this conversation, keep it in full for step 4.
2. **Check for duplicates**: `gh issue list --state all --search "<3-4 key words>" --limit 10`.
   A match → show it and offer to add this as a comment on that issue instead of a new one.
3. **Light assessment** (from the rubric): who is affected, value (high/low), effort (S/M/L).
4. **Ask one question: park, discard, or develop now?**
   - **Park**: `gh issue create --template idea.yml` (or `--title/--body`) with labels `type/<best guess>,status/parked`.
     Post the full plan as the first comment so it is never lost.
   - **Discard**: create the issue the same way, then
     `gh issue close <n> --reason "not planned" --comment "Discarded: <one-line reason>"`.
     The reasoning stays searchable for "didn't we think about this before?".
   - **Develop now**: hand over to **intake** with the captured text.
5. Reply with the issue number and its state. Nothing else.

Never write code in this skill.

## Efficiency

This is a 2-minute step: no code reading, one duplicate search with `--json number,title,state`, no research. If the plan is long, post it as the issue comment from a file rather than repeating it in chat.

## Agent notes

<!-- shared:agent-notes - generated from shared/snippets/agent-notes.md; edit the snippet, not this block -->
- **Skill names in bold** (e.g. **build**) are sibling skills in the `sdlc` bundle. Claude Code: `/sdlc:<name>` (the `/sdlc` shortcut runs **route**). Hermes: `/<name>`, or `/sdlc` (bundle) to start from **route**.
- **Fresh session**: Claude Code `/clear` (or `/compact` to continue); Hermes `/new` (or `/compress`).
- **Sub-agents**: Claude Code uses the plugin's agents (`code-reviewer`, `issue-analyst`) or the Explore agent for searches; Hermes delegates a task with the brief from this skill's `references/` folder. Without sub-agents, do the work in-session following the same brief.
- **Model**: steps marked strong in `bundle.yaml` need a capable model; on a small local model, prefer the Fast track.
<!-- /shared:agent-notes -->
