---
name: init
description: Set up the current repository for the lean SDLC - copies standards, GitHub templates, CI, labels and settings, then sets up the design system and checks NFR gaps. Use once per repo, or to update a repo to the latest templates.
disable-model-invocation: true
metadata:
  hermes:
    category: sdlc
    tags: [sdlc, development]
---

# init - set up this repo

The templates live in the `templates/` folder next to this SKILL.md (this skill's base directory).
Never overwrite an existing file without showing the diff and getting a yes.

## 1. Inspect the repo

- Confirm it is a git repo with a GitHub remote (`git remote -v`, `gh repo view --json nameWithOwner`).
  No remote: stop and ask the user to create one (`gh repo create`) before continuing.
- Detect the stack:
  - `package.json` with `next` → Next.js; with `@nestjs/core` → NestJS
  - `pom.xml` / `mvnw` → Spring Boot (Maven); `build.gradle*` / `gradlew` → Spring Boot (Gradle)
  - Several apps (monorepo) → list them and ask which CI template(s) apply.
- Read the real build, lint, test and run commands from `package.json` scripts, `pom.xml` or `build.gradle`.
- Note the current test coverage if a report exists or can be produced quickly.

## 2. Copy templates (show the plan first)

List every file you will create or change, then copy after a yes:

| Template | Destination | Notes |
|---|---|---|
**For every agent (provider-neutral):**

| Template | Destination | Notes |
|---|---|---|
| `AGENTS.md` | `AGENTS.md` | The single source of project instructions. Fill in the stack and the real commands. If one exists, merge: keep their content, add the SDLC sections |
| `docs/sdlc/*` | `docs/sdlc/` | Standards the skills read |
| `.githooks/*` | `.githooks/` | Git hooks: no commits/pushes on main, no secret files, Conventional Commits. Then run `git config core.hooksPath .githooks` |
| - | `.gitattributes` | Append `.githooks/* text eol=lf` and `scripts/*.sh text eol=lf` so hooks keep LF endings on Windows |
| `.github/ISSUE_TEMPLATE/*` | same | Bug, feature, chore, idea forms |
| `.github/pull_request_template.md` | same | |
| `.github/workflows/ci-node.yml` or `ci-java.yml` | `.github/workflows/ci.yml` | Pick by stack; replace command placeholders with the real ones |
| `.github/workflows/pr-checks.yml` | same | Issue link + mockup approval checks |
| `.semgrep/phi-logging.yml` | same | PHI/PII logging rule |
| `scripts/setup-labels.sh`, `scripts/quick-check.sh` | `scripts/` | Make executable |

<!-- agent-specific -->
**Per agent the team uses (ask which: Claude Code, Hermes, or both):**

| Agent | Template | Destination | Notes |
|---|---|---|---|
| Claude Code | `CLAUDE.md` | `CLAUDE.md` | Imports `AGENTS.md` and adds Claude-only notes. If one exists, move its project content into `AGENTS.md` and keep the import |
| Claude Code | `.claude/settings.json` | same | Enables the plugin and the quick-check Stop hook. Merge with existing settings; never drop their keys |
| Claude Code | `.claude/skills/sdlc/SKILL.md` | same | `/sdlc` shortcut; skip if installed personally in `~/.claude/skills/sdlc` |
| Hermes | nothing per repo | - | Hermes loads the toolkit's skills globally (`scripts/install_hermes.py`). Mention that project-level skills in `.agents/skills/` need `hermes skills trust` |

In `.claude/settings.json`, replace `OWNER/ai-toolkit` with the toolkit's GitHub repo if it has been pushed (keep `"ref": "stable"` so the project gets released versions only); if it is used only locally, remove the `extraKnownMarketplaces` block and keep `enabledPlugins`.
<!-- /agent-specific -->

Also make sure `.gitignore` lists `.sdlc.local.yml` (the per-person shared-folder path for **publish**); add the line when missing, and never write a real path into the repo. Tell the user to create it as `shared_folder: <path to your shared folder>` if they want BA and QA files copied to a shared folder.

## 3. GitHub setup

1. Run `bash scripts/setup-labels.sh` (creates or updates all labels).
2. Show the branch-protection command and ask before running it (it changes repo settings):
   ```
   gh api -X PUT repos/{owner}/{repo}/branches/main/protection \
     -H "Accept: application/vnd.github+json" \
     -f required_status_checks[strict]=true \
     -f required_status_checks[contexts][]=fast \
     -f required_status_checks[contexts][]=full \
     -f required_status_checks[contexts][]=pr-checks \
     -F enforce_admins=false \
     -F required_pull_request_reviews[required_approving_review_count]=0 \
     -F restrictions=null
   ```
   Set the approving review count to 1 if the team requires human review. Branch protection on private repos needs a paid GitHub plan; if the API refuses, say so and continue.
3. Suggest enabling Dependabot alerts and CodeQL default setup in the repo's Security settings (no files needed).

## 4. Set up the design system (UI repos only)

A repo with no UI (backend, library or CLI with none planned): skip this step and do not ask.

**Unfilled placeholders** are the `{{…}}` strings from the template `templates/docs/sdlc/design-system.md`, still unchanged in the project's file. Any other `{{` text, such as `style={{...}}` or `{{ value }}`, is real content.

If `docs/sdlc/design-system.md` is already filled (it exists with no unfilled placeholder), keep it. Replace it only after showing the diff and getting a yes.

If the file is missing, copy it from `templates/docs/sdlc/design-system.md` first. If it is partly filled, keep the existing values, fill only the placeholders, and show the diff and get a yes before saving.

Otherwise, and for a partly filled file too, ask which source applies unless `## Source` already records it. With no UI code yet, offer only the provided and library routes.

| Source | Fill the file from |
|---|---|
| Extract from code | The theme / Tailwind config, global styles, shared component folder (e.g. `components/ui`) and 2-3 representative pages. Only record what exists in the code |
| Import a provided system | The values, files or package the user supplies. Ask for its link or package, and which wins on conflict: the provided system or the code |
| Start from a chosen library | Ask which library, and which wins on conflict: the library or the code. Use its package, the project's theme settings and the choices the user makes |

Record the answer under `## Source` in `docs/sdlc/design-system.md`: the source and, for a provided system or library, its link or package and what wins on conflict. When extracted from code, record link or package `not defined`, on conflict the code wins.
Then fill the rest: colour and spacing tokens, typography, the component inventory with file paths (or package imports), page layouts, form, table, empty/loading/error patterns, and wording conventions.
Write `not defined` for anything the source does not give; never invent a value. No unfilled placeholder may remain.

## 5. NFR gap check

Compare the code against `docs/sdlc/nfr-baseline.md` at a high level (authorization middleware, logging of sensitive fields, timeouts on HTTP clients, migrations tool, health endpoint, a11y tests, coverage). Report gaps as a short table and offer to file each as a `chore` issue via **intake** (do not file without a yes).

## Efficiency

Init is the most read-heavy skill. A sub-agent cannot ask the user anything, so ask every step 4 question (source, link or package, conflict rule, library choices) and get every diff confirmation in the main session. Delegate only reading and filling to a sub-agent (delegated task with its own context, if your agent supports one): "read this source (code, provided system or library) and fill a draft of this template; do not save over an existing file". Hand step 5 to another ("check these NFR items, return a gap table"). This keeps the codebase scan out of this session. Copy templates with `cp`, not by reading and rewriting them; edit only the placeholders.

## 6. Finish

Commit on a branch `chore/sdlc-setup`, open a PR, and tell the user the next step: run **groom** for the first backlog pass.

## Agent notes

<!-- shared:agent-notes - generated from shared/snippets/agent-notes.md; edit the snippet, not this block -->
- **Skill names in bold** (e.g. **build**) are sibling skills in the `sdlc` bundle. Claude Code: `/sdlc:<name>` (the `/sdlc` shortcut runs **route**). Hermes: `/<name>`, or `/sdlc` (bundle) to start from **route**.
- **Fresh session**: Claude Code `/clear` (or `/compact` to continue); Hermes `/new` (or `/compress`).
- **Sub-agents**: Claude Code uses the plugin's agents (`code-reviewer`, `issue-analyst`) or the Explore agent for searches; Hermes delegates a task with the brief from this skill's `references/` folder. Without sub-agents, do the work in-session following the same brief.
- **Model**: steps marked strong in `bundle.yaml` need a capable model; on a small local model, prefer the Fast track.
<!-- /shared:agent-notes -->
- Hermes needs nothing per repo: its skills load globally from the toolkit via `external_dirs`.
