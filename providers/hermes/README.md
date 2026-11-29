# Hermes Agent adapter

Hermes reads the toolkit's skills straight from `bundles/*/skills/` - nothing is built. Because it reads from disk, it gets its own checkout of the released `stable` branch, not your working folder.

```
python scripts/install_hermes.py          # dry run
python scripts/install_hermes.py --write  # clones/updates the stable checkout, sets external_dirs, copies skill bundles
python scripts/install_hermes.py --write --bundle sdlc   # sdlc is scope: project, so name it
```

Run it where Hermes runs (inside WSL if Hermes is in WSL - the script writes the paths it sees, e.g. `/mnt/d/workspace/ai-toolkit-stable/...`). The checkout defaults to `<repo>-stable` next to this folder; change it with `--dir`.

| Toolkit piece | In Hermes |
|---|---|
| `bundles/<b>/skills/*` | Loaded via `skills.external_dirs`; each skill is `/<skill-name>` |
| `bundles/<b>/hermes/<b>.yaml` | Skill bundle in `~/.hermes/skill-bundles/` → `/<b>` (e.g. `/sdlc`) |
| Claude agents (`agents/*.md`) | Not used. Skills point to the same brief in their `references/` folder for delegated tasks |
| Claude hooks | Not used. `git-hooks/` guard every agent at the git level |
| `model_need: strong` bundles | Use a capable provider (e.g. Anthropic via OAuth); small local models suit `light` bundles |

Project-level skills: Hermes also reads `<repo>/.agents/skills/` and `<repo>/.hermes/skills/`, but only after `hermes skills trust` in that repo.
