# sdlc bundle

A lean, enforced software delivery process for AI coding agents. One entry point, the **route** skill (`/sdlc`), works out the stage of any request, issue or pull request and runs the right step: idea, intake (classify, prioritise, pick a track), discovery interview, mockup with approval, spec with acceptance criteria and NFRs, test-first build, ship (checks + PR), independent review, and backlog grooming. The **init** skill sets up a project: AGENTS.md, standards in docs/sdlc, git hooks, GitHub templates and CI.

Targets: Claude Code (plugin `sdlc@vimal-ai`, commands `/sdlc:<skill>`) and Hermes Agent (`external_dirs` + `/sdlc` bundle). Needs a capable model. See the repository README for install steps.

## Phases and shared folder

Steps fall into three phases with named deliverables (see `docs/sdlc/phases.md`): BA (intake, assess, discover, mockup, spec), dev (build, ship) and QA (review, which writes `docs/qa/<n>.md` and `.csv`). To give stakeholders the BA and QA files without git, create `.sdlc.local.yml` in the repo root with `shared_folder: <path to your shared folder>` (git-ignored). The **publish** skill then copies them to `<shared folder>/<n>/` as `.docx` and `.csv`. Unset or unreachable folder: a one-line warning, and `docs/` stays the source.
