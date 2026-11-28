---
name: groom
description: Analyse the GitHub backlog against the code and history - find obsolete, already-done, duplicate, stale, incomplete and unprioritised issues and open NFR waivers - produce a report, and apply only the changes the user approves. Use for the first backlog clean-up and then every week or two.
disable-model-invocation: true
metadata:
  hermes:
    category: sdlc
    tags: [sdlc, development]
---

# groom - backlog analysis and clean-up

Nothing changes on GitHub until the user approves the report. Close, never delete.

## 1. Snapshot

```
mkdir -p docs/backlog
gh issue list --state open --limit 500 \
  --json number,title,body,labels,createdAt,updatedAt,assignees \
  --jq '[.[] | .body = ((.body // "") | .[0:1500]) | .labels = [.labels[].name] | .assignees = [.assignees[].login]]' \
  > docs/backlog/snapshot-$(date +%F).json
```

The snapshot is a file for the agents and for rollback; do not read the whole file into this session. Comments are fetched per issue by the agent only when the body is not enough.

Scope: all open issues on the first pass; afterwards, issues untouched for 30+ days plus anything without priority or status.

## 2. Analyse in batches of 20-30

Hand each batch to an issue-analyst sub-agent (several batches in parallel, on a smaller, cheaper model where possible), giving it `references/issue-analyst-brief.md`, the snapshot path and the batch's issue numbers - not the issue text. Each sub-agent returns only its table rows, so the issue text never enters this session. Without sub-agents, work through the batches yourself following the same brief. For under 15 issues, analyse directly. For each issue it checks:

- **Done already?** `git log --oneline --all --grep "#<n>"`; search the code for the feature, endpoint or file named in the issue.
- **Obsolete?** The module, page, API or library it refers to no longer exists, or a later issue/decision replaced it.
- **Duplicate?** Overlaps another open issue (title, body, same files).
- **Stale?** No activity for 90+ days and no assignee.
- **Incomplete?** No type; bug without repro steps; feature without problem or ACs; size L (needs splitting).
- **Unprioritised?** No `priority/` label → propose one with **assess** rules.
- **Waiver?** Labelled `nfr/waiver` → list with age.

## 3. Report

Write `docs/backlog/groom-<date>.md`. In chat show only the totals per action and the rows that are not "keep" (the full table is in the file):

| # | Title | Finding | Evidence | Action | Confidence | Proposed change |
|---|---|---|---|---|---|---|

Actions: keep, update (rewrite to template / add labels), split, merge into #x, close completed, close not planned, close duplicate. Also give totals per action.

## 4. Apply after approval

Ask: approve all, only high-confidence, or a list of numbers. Then for each approved row:
- Update: `gh issue edit <n> --body-file ... --add-label ...`
- Close: `gh issue close <n> --reason "completed"|"not planned" --comment "<reason, evidence, link to commit or replacing issue>"`
- Duplicate: close as not planned with `Duplicate of #x`, and comment on #x linking back.
Report what changed. Commit the snapshot and report on a `chore/groom-<date>` branch if the user wants them kept in the repo.

## Agent notes

<!-- shared:agent-notes - generated from shared/snippets/agent-notes.md; edit the snippet, not this block -->
- **Skill names in bold** (e.g. **build**) are sibling skills in the `sdlc` bundle. Claude Code: `/sdlc:<name>` (the `/sdlc` shortcut runs **route**). Hermes: `/<name>`, or `/sdlc` (bundle) to start from **route**.
- **Fresh session**: Claude Code `/clear` (or `/compact` to continue); Hermes `/new` (or `/compress`).
- **Sub-agents**: Claude Code uses the plugin's agents (`code-reviewer`, `issue-analyst`) or the Explore agent for searches; Hermes delegates a task with the brief from this skill's `references/` folder. Without sub-agents, do the work in-session following the same brief.
- **Model**: steps marked strong in `bundle.yaml` need a capable model; on a small local model, prefer the Fast track.
<!-- /shared:agent-notes -->
- Analyst brief for any agent: `references/issue-analyst-brief.md` (the Claude `issue-analyst` agent embeds the same text).
