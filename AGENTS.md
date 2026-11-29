# ai-toolkit - working on this repo

Instructions for any AI agent (Claude Code, Hermes, ...) or person changing this toolkit.

## Layout rules

- `bundles/<name>/` is one bundle. `bundle.yaml` is its provider-neutral manifest (name, version, description, targets, model_need, scope: `project` by default or `user`).
- `bundles/<name>/skills/` holds the **only** copy of each skill, in the Agent Skills format (SKILL.md + optional `references/`, `scripts/`, `templates/`). Every target agent reads it from here.
- Provider adapters sit beside the skills and are used by one agent only:
  - Claude Code: `.claude-plugin/plugin.json`, `agents/`, `hooks/`
  - Hermes: `hermes/<bundle>.yaml` (skill bundle)
- `providers/` holds per-agent install material that is not part of a bundle (personal shortcuts, config snippets).
- `git-hooks/` are guards for every agent; `shared/` is copied into bundles by `scripts/sync_shared.py`.

## Writing skills

1. Create with `python scripts/new_skill.py skill <bundle> <name> "<description>"`.
2. `name`: lowercase-hyphenated, max 64 chars, **unique across all bundles** (Hermes has no plugin prefix). `description`: what it does + when to use it, max 1024 chars, keep it short - it is loaded every session.
3. Body is agent-neutral: no tool names or slash commands from one agent. Put those in the `## Agent notes` section at the end, or wrap a deliberately per-agent passage in `<!-- agent-specific -->` ... `<!-- /agent-specific -->`.
4. Refer to sibling skills by name in bold (**build**), not by command.
5. Every skill has an `## Efficiency` section (narrow reads, files over chat, sub-agents for broad work).
6. Agent-specific frontmatter is fine (`metadata.hermes`, Claude's `disable-model-invocation`, `argument-hint`).
7. Text shared between a Claude agent and a skill (e.g. a reviewer brief) lives in `shared/snippets/` and is synced - edit the snippet, never the copies.

## Every change

1. Edit, then `python scripts/sync_shared.py`.
2. Bump `version` in both `bundle.yaml` and `.claude-plugin/plugin.json` of each changed bundle (Claude Code only updates on a version change) and add a `CHANGELOG.md` line. Changes only under `bundles/<name>/evals/` need no bump.
3. `python scripts/validate.py` must pass (CI runs it on every PR).
4. Conventional Commits on a branch; PR to main.

## Stack and commands

Python 3.10+ (needs `pyyaml`), bash scripts and Markdown. No UI, no application build.

| Task | Command |
|---|---|
| Install | `pip install pyyaml` |
| Validate (lint and tests, same as CI) | `python scripts/validate.py` |
| Hook tests only | `python tests/test_hooks.py` |
| Release tests only | `python tests/test_release.py` |
| Skill text tests only | `python tests/test_skills.py` |
| Version check against main | `python scripts/check_versions.py` |
| One eval case (uses model credit) | see README, Evals |

## How we work (lean SDLC)

Every change follows the `sdlc` skills. Standards live in `docs/sdlc/`.

- Any development request: run the **route** skill (the `/sdlc` command) unless the user names a specific sdlc skill.
- No code without a GitHub issue. Branch names: `feat|fix|chore/<issue>-<slug>`. Never commit to `main` (git hooks in `.githooks/` enforce it; run `git config core.hooksPath .githooks` once per clone).
- An issue about one bundle also gets the label `bundle/<name>`; repo-wide work (scripts, CI, release) gets none. Keep one bundle per issue and PR.
- Track decides the path: Fast (intake → build → ship → review), Standard (+ discover lite, spec), Full (+ full interview, spec sign-off).
- Tests first. Test names include the acceptance criterion id (`AC-2 ...`). Bugs start with a failing test.
- Conventional Commits with the issue number: `feat(scope): summary (#123)`. PR bodies say `Closes #<number>`.
- Definition of Ready / Done: `docs/sdlc/definition-of-ready-done.md`.

## Working efficiently (tokens, cost, speed)

- One issue per session. State lives in GitHub labels and `docs/`.
- Read narrowly: search first, then only the needed line ranges.
- Fetch narrowly: `gh ... --json <only needed fields>`.
- Run narrowly: targeted tests while building, the full validator once at ship.
- Write long output to files; reply with a few lines and the path.

## Do not

- Edit `.env*` or credential files.
- Put secrets or real personal data in files, tests or fixtures: this repo is public.
- Skip git hooks (`--no-verify`).

## Releasing

- `main` is for testing, `stable` is what installed agents read. Never commit or push to `stable` by hand.
- Do not install the toolkit from a working folder. To try unreleased work, load a bundle for one session (Claude: `claude --plugin-dir bundles/<name>`).
- `python scripts/promote.py` is a dry run. Run it with `--run` only when a person asks for a release.
