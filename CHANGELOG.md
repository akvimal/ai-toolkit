# Changelog

## Toolkit - 2026-11-28

- Fix on Windows: hook test sends LF input to `pre-push`; Claude CLI output is read as UTF-8.
- Add `.gitignore` (Python caches, local env and settings files, OS files).

## sdlc 0.2.0 - 2026-11-28

- Moved into the provider-neutral `ai-toolkit` layout (`bundles/sdlc`); marketplace renamed `lean-sdlc-tools` → `vimal-ai`.
- Skill bodies are agent-neutral; agent-specific details moved to `## Agent notes`.
- Reviewer and issue-analyst briefs shared between Claude agents and skill `references/` (usable by Hermes).
- Project setup writes `AGENTS.md` (single source) and a `CLAUDE.md` that imports it.
- Provider-agnostic git hooks: no commits/pushes on main, no secret files, Conventional Commits.
- Hermes skill bundle: `/sdlc` in Hermes.

## sdlc 0.1.0 - 2026-11-27

- First version: route, idea, intake, assess, discover, mockup, spec, build, ship, review, groom, init; Claude agents and guard hooks.
