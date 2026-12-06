# Changelog

## sdlc 0.3.0 - 2026-12-06

- #52: every step names its phase (BA, dev or QA) and deliverable (`docs/sdlc/phases.md`); **review** writes a QA report (`docs/qa/<n>.md` and `.csv`); new **publish** skill copies discovery, spec and QA files to a shared folder (e.g. Google Drive) as `.docx` and `.csv`. To use it, create `.sdlc.local.yml` with `shared_folder: <path to your shared folder>` (git-ignored; **init** adds the line to `.gitignore`).

## career 0.3.2 - 2026-11-30

- #50: no save, rebuild, upgrade or scan drops profile entries or a requested skill change without your say: entries that are not skills stay until you agree to move them, a chat change waits for the tracker upgrade, a document offered with a rebuild is imported afterwards, every save asks about untracked skills, and **job-scout** does not scan while the tracker is unreadable. First career eval cases.

## career 0.3.1 - 2026-11-30

- #47: a hand-edited skill tracker rebuilds only the profile's Skills section and search keywords; upgrading a profile without a tracker fills it from the profile without asking for a resume; confirmed levels and exclusions never change without your say.

## career 0.3.0 - 2026-11-30

- #39: **candidate-profile** imports a resume or LinkedIn profile (newer one is the base, you decide every difference) and keeps an editable skill tracker, `skills.csv`, holding real skills only, which you confirm before saving. Existing users get a tracker on the next profile run.

## career 0.2.1 - 2026-11-29

- #37: scans wait for a confirmed profile, verify listings and drop closed roles, record work terms and unknowns, and keep posted budgets apart from actual rates.

## sdlc 0.2.10 - 2026-11-29

- #26: **build** and **review** return an issue to `status/analysis` when an acceptance criterion is wrong, missing or untestable; **spec** records the change and gets it accepted (Full: signed off again); **route** sends it to **spec**. Projects set up earlier keep their copy of `definition-of-ready-done.md`.

## career 0.2.0 - 2026-11-29

- #35: **job-market-scan**, **freelance-scan** and **skill-demand-analysis** keep a research log in the data folder (queries, result snippets, kept or skipped and why). No email text or personal contact details are logged.

## career 0.1.0 - 2026-11-29

- First version (#31): **job-scout** (entry, `/career`), **candidate-profile**, **job-market-scan** (portals, job-alert emails, company career pages), **freelance-scan** (Upwork, Fiverr, talent and expert networks, contract roles, rate benchmarks), **skill-demand-analysis**, **job-search-strategy**. `scope: user`; personal data goes to a local data folder, never the repo.

## sdlc 0.2.9 - 2026-11-29

- Fix (#24): **build** refuses a Standard or Full issue that has not reached `status/ready`; Fast-track ACs come from the issue; **review** records its verdict as a comment on your own PR. Projects set up earlier keep their copy of `definition-of-ready-done.md`.

## sdlc 0.2.8 - 2026-11-29

- #28: **mockup** requires the design system only when a mockup is needed; only the template's own `{{…}}` strings count as unfilled; **init** keeps questions and confirmations in the main session.

## sdlc 0.2.7 - 2026-11-29

- #22: **init** asks where the design system comes from (code, provided, library); **mockup** and **build** read the file. A partly filled `design-system.md` now counts as unfilled: write `not defined` where there is no value.

## sdlc 0.2.6 - 2026-11-28

- Breaking (#18): `sdlc` is a `scope: project` bundle; the installers no longer install or connect it unless asked.

## Toolkit: bundle scope - 2026-11-28

- Installers take only `scope: user` bundles unless told (`--bundle`, `--project`); the `evals` workflow takes a bundle name.

## sdlc 0.2.5 - 2026-11-28

- Fix (#14): clearer descriptions for **idea**, **assess**, **intake** and **route**, so they load on everyday wording.

## Toolkit: evals - 2026-11-28

- Six eval cases for `sdlc` and a manually run `evals` workflow. Eval-only changes need no bundle version bump.

## Toolkit: docs - 2026-11-28

- README: how to organise domain bundles.

## sdlc 0.2.4 - 2026-11-28

- Fix (#9): the Bash guard no longer treats quoted text that ends in the protected branch name as a ref.

## sdlc 0.2.3 - 2026-11-28

- Fix (#7): the Bash guard also blocks pushes that name the protected branch in quotes or as `refs/heads/...`.

## sdlc 0.2.2 - 2026-11-28

- Fix (#5): the Bash guard checks only a push's own arguments for the protected branch, so commands such as a push followed by a PR command are allowed, and a protected-branch push followed by `;` is now blocked.

## Toolkit: SDLC setup - 2026-11-28

- This repo now uses the `sdlc` workflow: standards in `docs/sdlc/`, git hooks, issue and PR templates, PR checks, and a quick check that runs the validator.

## sdlc 0.2.1 - 2026-11-28

- Project settings written by **init** follow the toolkit's `stable` branch.

## Toolkit: release process - 2026-11-28

- Added a `stable` branch for released versions, `scripts/promote.py` to move it and tag bundle versions, and a CI check for version bumps.
- Installers now read `stable` (Claude: from GitHub; Hermes: from a separate checkout), not the working folder.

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
