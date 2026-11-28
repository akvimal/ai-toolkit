# git-hooks

Provider-agnostic guards. They run for Claude Code, Hermes, any other agent, and people - because git runs them, not the agent.

| Hook | Blocks |
|---|---|
| `pre-commit` | Commits on main/master (except a new repo's first commit); staged `.env*`, keys, keystores, credential JSON; gitleaks findings if gitleaks is installed |
| `commit-msg` | Messages that are not Conventional Commits |
| `pre-push` | Pushes to main/master (except creating it on a new remote) |

Install in a project (the sdlc **init** skill does this):

```
cp -r <ai-toolkit>/git-hooks/. .githooks/      # init copies them from its templates
git config core.hooksPath .githooks
```

On Windows these run under Git for Windows' bash. `--no-verify` skips them, so the Claude plugin hook also blocks `--no-verify`, and branch protection + CI remain the final gate.

This folder is the canonical copy; `scripts/sync_shared.py` copies it into `bundles/sdlc/skills/init/templates/.githooks/`.
