---
name: route
description: 'Single entry point for the lean SDLC. Works out where a request or issue stands - new idea, new work, backlog clean-up, an issue at some stage, a branch in progress, a PR to review - and runs the right sdlc skill next, without skipping approval gates. Use for any development request in a repo that uses the sdlc plugin when the user has not named a specific sdlc skill, including "what''s next", "continue", an issue number or a PR number. Use before answering any request to change the software. Not for general programming questions.'
argument-hint: "[request text | #issue | PR number | next | status]"
metadata:
  hermes:
    category: sdlc
    tags: [sdlc, development]
---

# route - pick the right SDLC step

Input: whatever the user wrote after invoking this skill (may be empty).

Announce the routing in one line ("#42 is ready and has a spec → building it with **build**"), then load the chosen sibling skill by name and follow it fully. Never skip a gate (G1 priority, G2 mockup, G3 spec, G4 merge) to save time. The user can always invoke a specific sdlc skill directly; that overrides routing.

## 0. Is the repo set up?

`docs/sdlc/` missing → route to **init** (unless the request is only an idea - then **idea** works without it).

## 1. Read the signal

| Input looks like | Do |
|---|---|
| Empty, `status`, `next`, `continue` | Go to step 3 (current work) |
| `#123` or `issue 123` | Go to step 2 with that issue |
| A PR number or URL, "review PR..." | **review** |
| Backlog words: clean up / analyse / update tickets, obsolete, duplicate, triage the backlog | **groom** |
| Idea words: "thought", "what if", "maybe later", "save this plan", "park", "not now" | **idea** |
| "set up", "install the process", "add templates/CI" | **init** |
| Any other request for a change (bug, feature, refactor, question about building something) | Search for an existing issue first (`gh issue list --state open --search "<key words>"`). Match → step 2 with it. No match → **intake** |

Ambiguous between idea and real work → ask one question: "Build it now, or park it?"

## 2. Route an issue by its labels

`gh issue view <n> --json number,title,labels,state` and check files in `docs/discovery/`, `docs/specs/`, `docs/mockups/`.

| State | Route |
|---|---|
| Closed | Say so; offer to reopen or open a follow-up via **intake** |
| No `type/` or no `priority/` or no `track/` label | **intake** (it classifies and assesses) |
| `status/idea` or `status/parked` | Ask "develop now?" → yes: **intake**; no: stop |
| `status/blocked` | Show the blocker from the latest comments; ask how to proceed |
| `status/analysis`, Fast track, no mockup approval pending | **spec** (returned issue: update its ACs), never **build** |
| `status/analysis` and `docs/specs/<n>.md` exists, no mockup approval pending | **spec** (returned, or not yet signed off: gate G3), never **build** |
| `status/analysis`, track standard or full, no `docs/discovery/<n>.md` | **discover** (lite for standard) |
| `status/analysis` or `status/design`, `mockup/required` without `mockup/approved` | **mockup** |
| `status/analysis`, track standard or full, no `docs/specs/<n>.md` | **spec** |
| Spec exists but Full track not signed off (no `status/ready`) | **spec** (gate G3) |
| `status/ready` | **build** |
| `status/in-progress` | Find the branch (`git branch -a --list "*/<n>-*"`). Work left or checks failing → **build** (continue). Done and clean → **ship** |
| `status/in-review` | Open PR found → **review**; latest review requests changes (review state, or a `Verdict: request changes` line) → **build** on that branch |

## 3. Current work (no issue given)

1. Branch name `<type>/<n>-...` → step 2 with issue `<n>`.
2. On `main`: show a short status, then ask what to do:
   - Open PRs waiting for review (`gh pr list --state open`)
   - Your in-progress issues (`gh issue list --label status/in-progress`)
   - Top ready issues by priority (`gh issue list --label status/ready --search "sort:created-asc"`, Must first)
   - Issues needing a decision: parked ideas older than 30 days, `nfr/waiver`, no priority
   Offer the obvious next action as the default ("Pick up #57 (Must, ready)?").

## Rules

- One route per turn. After the chosen skill finishes, say the next step and stop unless the user says to continue.
- If the request is clearly bigger than its issue's track (new screen on a Fast issue, sensitive data on a Standard issue), route to **assess** before building.
- If `gh` is not authenticated, ask the user to run `gh auth login` and stop.

## Efficiency

- Route from labels and file existence only: `gh issue view <n> --json number,title,labels,state` and `ls docs/specs/<n>.md` etc. Do not read issue bodies, comments or code to route - the chosen skill reads what it needs.
- Status view: one `gh` call per list, `--limit 5`, `--json number,title,labels`.
- Session boundary: when a step finishes and the next one is a different issue, or the session already holds a long build, review or interview, say "Good point to start a fresh session - resume with the **route** skill for `#<n>`." All state is in GitHub and `docs/`, so nothing is lost.

## Agent notes

<!-- shared:agent-notes - generated from shared/snippets/agent-notes.md; edit the snippet, not this block -->
- **Skill names in bold** (e.g. **build**) are sibling skills in the `sdlc` bundle. Claude Code: `/sdlc:<name>` (the `/sdlc` shortcut runs **route**). Hermes: `/<name>`, or `/sdlc` (bundle) to start from **route**.
- **Fresh session**: Claude Code `/clear` (or `/compact` to continue); Hermes `/new` (or `/compress`).
- **Sub-agents**: Claude Code uses the plugin's agents (`code-reviewer`, `issue-analyst`) or the Explore agent for searches; Hermes delegates a task with the brief from this skill's `references/` folder. Without sub-agents, do the work in-session following the same brief.
- **Model**: steps marked strong in `bundle.yaml` need a capable model; on a small local model, prefer the Fast track.
<!-- /shared:agent-notes -->
- Arguments: the text typed after the command is the input (Claude passes it to the skill; Hermes attaches it as an instruction).
