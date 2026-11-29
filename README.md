# ai-toolkit

One repo for all AI skills, agents and plugins - written once, used by Claude Code and Hermes Agent (and any other agent that reads the Agent Skills format).

## How it stays provider-agnostic

| Layer | Portable? | Lives in |
|---|---|---|
| Skills (SKILL.md + references/scripts/templates) | Yes - Agent Skills standard | `bundles/<b>/skills/` - the only copy |
| MCP servers | Yes - open standard | `mcp/` |
| Safety guards | Yes - git runs them, not the agent | `git-hooks/` |
| Project instructions | Yes | `AGENTS.md` per project (Claude imports it from `CLAUDE.md`) |
| Subagents | No | Claude: `bundles/<b>/agents/`; briefs shared via `shared/snippets/` |
| In-session hooks | No | Claude: `bundles/<b>/hooks/` (early feedback; git hooks are the real guard) |
| Plugin / bundle manifests | No | Claude: `.claude-plugin/`; Hermes: `bundles/<b>/hermes/` |

## Layout

```
ai-toolkit/
├── AGENTS.md  CLAUDE.md               # how to work on this repo (CLAUDE.md imports AGENTS.md)
├── .claude-plugin/marketplace.json    # Claude: marketplace "vimal-ai" → ./bundles/*
├── bundles/
│   └── sdlc/
│       ├── bundle.yaml                # neutral manifest: name, version, targets, model_need
│       ├── skills/                    # PORTABLE - read by Claude and Hermes
│       │   ├── route/ idea/ intake/ assess/ discover/ mockup/ spec/
│       │   ├── build/ ship/ review/ groom/
│       │   └── init/templates/        # per-project files (AGENTS.md, CLAUDE.md, .githooks, CI, docs/sdlc)
│       ├── .claude-plugin/plugin.json # Claude adapter
│       ├── agents/  hooks/            # Claude adapter
│       └── hermes/sdlc.yaml           # Hermes adapter → /sdlc
├── providers/
│   ├── claude/                        # personal /sdlc shortcut, project settings example
│   └── hermes/                        # config snippet, notes
├── git-hooks/                         # pre-commit, commit-msg, pre-push (any agent, any person)
├── shared/                            # snippets + sync.yaml → copied into bundles
├── mcp/                               # shared MCP server definitions
├── scripts/                           # install_*.py, promote.py, check_versions.py, new_skill.py, sync_shared.py, validate.py
├── tests/                             # test_hooks.py, test_release.py, test_skills.py
└── .github/workflows/validate.yml
```

## Domain bundles

Keep the skills, agents and hooks for one domain (SDLC, travel, personal assistant, ...) in **one bundle**. A bundle is one Claude Code plugin and/or one Hermes skill bundle, with its own version and tags.

```
bundles/<name>/
├── bundle.yaml          # name, version, description, targets, model_need, scope
├── skills/              # portable: Claude Code and Hermes
├── agents/  hooks/      # Claude only, added by hand when needed
├── evals/               # behaviour checks for the skills
├── .claude-plugin/      # Claude manifest
└── hermes/              # Hermes manifest
```

**Create one** (examples only):
```
python scripts/new_skill.py bundle travel "Trip planning and booking checklists" --targets claude,hermes
python scripts/new_skill.py skill travel travel-itinerary "Plan a day-by-day itinerary. Use when the user is planning a trip."
python scripts/sync_shared.py
```
Then, for a Hermes target, replace `TODO-first-skill` in `bundles/travel/hermes/travel.yaml` with the skill names, and run `python scripts/validate.py`. A Claude target is added to `.claude-plugin/marketplace.json` for you.

To track its changes, add a `bundle/<name>` label to `docs/sdlc/labels.json`, run `bash scripts/setup-labels.sh`, and add the name to the **Bundle** dropdown in `.github/ISSUE_TEMPLATE/`. This repo's issues are public, like its files.

**Skill, agent or hook?**

| You need | Add |
|---|---|
| A repeatable procedure in the conversation | A skill |
| Separate context: broad reading or an independent opinion | An agent |
| Something that must happen or be blocked every time | A hook, plus a check outside the agent (git hook, CI, branch rules) |

**Where to enable it** (Claude Code, after the marketplace is added - see Install):

| Bundle is | Enable | Command |
|---|---|---|
| For certain projects (e.g. `sdlc`) | In each of those projects | `claude plugin install <name>@vimal-ai --scope project` |
| For all your work (e.g. a personal assistant) | For your user | `claude plugin install <name>@vimal-ai --scope user` |
| Only meaningful to one application | Not here | Keep it in that repo's `.claude/skills/` |

**Current limits**
- Hermes has no per-project setting: a connected bundle loads in every Hermes session.
- Versions and tags are per bundle, but `stable` is shared: promoting releases whatever is on `main` for all bundles. Keep unfinished work on branches.

**Rules**
- Skill names are unique across all bundles, so prefix generic ones (`travel-budget`, not `budget`).
- A bundle's hooks run wherever the bundle is enabled; keep domain rules inside that bundle.
- This repository is public. No itineraries, contacts, account details or other personal data in any bundle; keep those local or in a private repository.

## Install

Prerequisites: Python 3.10+ with `pip install pyyaml`, git, GitHub CLI (`gh auth login`), bash (Windows: Git for Windows).

Installers read the **released** toolkit (the `stable` branch), never the folder you are editing. Nothing can be installed until the first promotion (see Release).

**Claude Code** (every project on this machine):
```
python scripts/install_claude.py         # dry run
python scripts/install_claude.py --run   # add/update the marketplace and install 'scope: user' bundles
python scripts/install_claude.py --run --bundle sdlc --project <path>   # enable sdlc in one project (also updates it)
```
Each bundle's `bundle.yaml` says `scope: project` (the default; `sdlc` is one) or `scope: user`. Nothing is uninstalled for you: if a project bundle is still installed for your user, the installer prints the command that removes it.
Then `/reload-plugins`. If the earlier toolkit is installed: `/plugin marketplace remove lean-sdlc-tools`.
Without a checkout, run inside the project:
```
claude plugin marketplace add akvimal/ai-toolkit#stable
claude plugin install sdlc@vimal-ai --scope project
```

**Hermes** (run where Hermes runs - inside WSL if that's where it is):
```
python scripts/install_hermes.py         # dry run
python scripts/install_hermes.py --write --bundle sdlc   # clone or update ../ai-toolkit-stable, then connect Hermes
```
Hermes has no per-project setting, so it connects `scope: user` bundles plus those named with `--bundle`. Then start a new Hermes session: `/bundles`, `/sdlc`.

**Each project:** open it in either agent and run the sdlc **init** skill (`/sdlc:init` in Claude, `/init` in Hermes). It writes `AGENTS.md`, `docs/sdlc/`, `.githooks/`, CI and templates, plus `CLAUDE.md` and `.claude/` if the team uses Claude Code.

## Release

| Stage | What runs | How it moves on |
|---|---|---|
| Develop | A feature branch, loaded for one session: `claude --plugin-dir <repo>/bundles/sdlc` | PR passes CI and merges to `main` |
| Test | `main`, loaded the same way inside a sample project | You decide it is ready |
| Use | `stable`, installed as above | Only `scripts/promote.py` moves it |

Promote a tested `main`:
```
python scripts/promote.py          # dry run: checks, new tags, what stable moves to
python scripts/promote.py --run    # tag <bundle>--v<version> and fast-forward stable
```
Then run the installer again on each machine. Never commit to `stable` directly. To roll back, revert on `main`, bump the version and promote again.

## Evals

`validate.py` tests scripts and hooks. Eval cases in `bundles/<name>/evals/` test whether the skills make a model behave correctly. They spend model credit.

One case locally, once with the plugin and once without:
```
claude plugin eval bundles/sdlc --case gate-g1-holds --runs 1 --scaffold --trust-plugin --no-publish --max-cost-usd 2
```
`--scaffold` runs the case's `fixture.sh` on your machine, so use it only on cases you trust. Results go to `bundles/sdlc/evals/results/` (gitignored).

A bundle's whole suite in CI: **Actions → evals → Run workflow** (input `bundle`, default `sdlc`). It needs the repository secret `ANTHROPIC_API_KEY`. Scores are reported and do not block pull requests or promotion.

## Daily use

| | Claude Code | Hermes |
|---|---|---|
| Anything | `/sdlc <request \| #issue \| PR>` | `/sdlc <request \| #issue \| PR>` |
| A specific step | `/sdlc:groom` | `/groom` |
| Fresh session between steps | `/clear` | `/new` |

## Changing the toolkit

See `AGENTS.md`. In short: edit → `python scripts/sync_shared.py` → bump the bundle version (both manifests) → `python scripts/validate.py` → PR → test `main` → promote.

`validate.py` checks: JSON/YAML, Agent Skills limits (name ≤ 64, description ≤ 1024), unique skill names across bundles, agent-specific wording in shared skill bodies, manifest/version consistency, Hermes bundle references, shared-copy drift, shell syntax, hook and release behaviour tests, and (warning) Hermes local skills that would shadow toolkit skills.

## Cost and performance

Every skill has an Efficiency section. Bundles declare `model_need` - use a capable model for `strong` bundles such as sdlc, and keep small local models for `light` bundles. Start a fresh session between steps; all state is in GitHub and `docs/`.
