# ai-toolkit - working on this repo

Instructions for any AI agent (Claude Code, Hermes, ...) or person changing this toolkit.

## Layout rules

- `bundles/<name>/` is one bundle. `bundle.yaml` is its provider-neutral manifest (name, version, description, targets, model_need).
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
2. Bump `version` in both `bundle.yaml` and `.claude-plugin/plugin.json` of each changed bundle (Claude Code only updates on a version change) and add a `CHANGELOG.md` line.
3. `python scripts/validate.py` must pass (CI runs it on every PR).
4. Conventional Commits on a branch; PR to main.

## Releasing

- `main` is for testing, `stable` is what installed agents read. Never commit or push to `stable` by hand.
- Do not install the toolkit from a working folder. To try unreleased work, load a bundle for one session (Claude: `claude --plugin-dir bundles/<name>`).
- `python scripts/promote.py` is a dry run. Run it with `--run` only when a person asks for a release.
