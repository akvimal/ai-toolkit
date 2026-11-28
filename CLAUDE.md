@AGENTS.md

## Claude Code notes

- Commands: `/sdlc` routes any request; specific steps are `/sdlc:<skill>` (e.g. `/sdlc:groom`).
- Sessions: after a step, `/clear` and resume with `/sdlc #<n>`. `/compact` if a session must continue.
- Broad searches: use the Explore subagent.
- Plugin hooks also block edits to `.env*`/credential files and `git commit`/`push` on main inside the session.
- The installed `sdlc` plugin is the released (`stable`) version, not the files in `bundles/`.
