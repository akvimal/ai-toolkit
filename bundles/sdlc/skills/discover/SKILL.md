---
name: discover
description: Requirement analysis by interviewing the user one question at a time to find the real bottlenecks, root cause, measurable outcome, constraints and NFR needs before anything is specified. Use on Full-track issues (full interview) and Standard-track issues (lite, 3-5 questions), or to analyse notes from an interview with a real end user.
metadata:
  hermes:
    category: sdlc
    tags: [sdlc, development]
---

# discover - interview for bottlenecks

Phase: BA. Deliverable: `docs/discovery/<n>.md`.

Question bank and stop criteria: `docs/sdlc/interview-guide.md`. Read the issue first: `gh issue view <n> --comments`.

## Choose the mode

- **Full** (track/full): 8-15 questions across all six phases.
- **Lite** (track/standard): 3-5 questions, phases 2, 3 and 5 only.
- **Proxy**: the real user is someone else (client, staff, ops). Write an interview guide tailored to this issue to `docs/discovery/<n>-guide.md`, then stop. When the user pastes notes or a transcript, analyse them with the steps below.

## Interview rules

- Ask ONE question per message. When the answer fits 2-4 options, use a multiple-choice prompt if your agent has one; otherwise ask in plain text.
- Ask about real past events ("walk me through the last time you did this"), not hypotheticals.
- No leading questions: ask "how do you handle X today?", never "would a button for X help?".
- Turn every vague answer into a number: "slow" → how long; "often" → how many times a week; "lots" → how many records.
- Adapt: each question follows from the last answer. Skip phases already answered in the issue.

## Phases

1. **Context**: who does this, how often, which part of the system.
2. **Current workflow**: the steps as they happen today.
3. **Bottlenecks**: waiting, re-entering data, switching screens or tools, hand-offs, manual checks, workarounds (Excel, WhatsApp, paper), frequent errors.
4. **Root cause**: "why?" up to 5 times on the costliest bottleneck.
5. **Outcome**: what better looks like, as a number (time saved, fewer errors, fewer clicks).
6. **Constraints and NFRs**: users and record volumes, busy periods, what happens if it is down for an hour, who must not see the data, audit or regulatory needs, how fast it must feel, integrations, deadline.

Stop when you can name the top 1-3 bottlenecks with numbers and draft testable acceptance criteria.

## Output

Write `docs/discovery/<n>.md`:

```
# Discovery - #<n> <title>
## As-is flow            (numbered steps; who does each)
## Bottlenecks           (table: bottleneck | frequency | cost in time/errors | evidence)
## Root cause
## Desired outcome       (measurable)
## Constraints and NFR inputs
## Options               (2-3 options: approach, effort, trade-offs, which bottlenecks it removes)
## Decision              (filled after the user chooses)
```

After writing it, run **publish** for the file (if that skill cannot be invoked, read `../publish/SKILL.md`). It copies the file to the shared folder when one is set, and only warns otherwise. Phases: `docs/sdlc/phases.md`.

## Efficiency

An interview is many short turns, and every turn re-sends the whole session, so keep the session small:
- Start discovery in a fresh session, then run the **route** skill for `#<n>`.
- Do not read code during the interview. If an option needs a code fact, check it once with `grep` after the last question.
- Keep each question to 1-2 lines; no recaps between questions. One short summary at the end.
- Hard caps: Full 15 questions, Lite 5. If the stop criteria are not met by then, list what is still unknown as open questions in the file.
- The discovery file stays under about one page; the chat gets the bottleneck table and the options only.

Present the options and ask the user to choose. Record the choice, post a summary comment on the issue with a link to the file, set `status/design` if a mockup is required, else stay in analysis, and point to the next command (**mockup** for `<n>` or **spec** for `<n>`).

## Agent notes

<!-- shared:agent-notes - generated from shared/snippets/agent-notes.md; edit the snippet, not this block -->
- **Skill names in bold** (e.g. **build**) are sibling skills in the `sdlc` bundle. Claude Code: `/sdlc:<name>` (the `/sdlc` shortcut runs **route**). Hermes: `/<name>`, or `/sdlc` (bundle) to start from **route**.
- **Fresh session**: Claude Code `/clear` (or `/compact` to continue); Hermes `/new` (or `/compress`).
- **Sub-agents**: Claude Code uses the plugin's agents (`code-reviewer`, `issue-analyst`) or the Explore agent for searches; Hermes delegates a task with the brief from this skill's `references/` folder. Without sub-agents, do the work in-session following the same brief.
- **Model**: steps marked strong in `bundle.yaml` need a capable model; on a small local model, prefer the Fast track.
<!-- /shared:agent-notes -->
- Multiple-choice prompts: Claude Code has a question tool; in Hermes or plain chat, list the options as 1-4.
