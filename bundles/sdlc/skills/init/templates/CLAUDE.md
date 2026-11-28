@AGENTS.md

## Claude Code notes

- Commands: `/sdlc` routes any request; specific steps are `/sdlc:<skill>` (e.g. `/sdlc:groom`).
- Sessions: after a step, `/clear` and resume with `/sdlc #<n>`. `/compact` if a session must continue; `/context` shows what is filling it.
- Broad searches: use the Explore subagent.
- Model: Sonnet day to day; `/model opus` only for Full-track discover/spec or a hard bug.
- Plugin hooks also block edits to `.env*`/credential files and `git commit`/`push` on main inside the session.
