# sdlc bundle

A lean, enforced software delivery process for AI coding agents. One entry point, the **route** skill (`/sdlc`), works out the stage of any request, issue or pull request and runs the right step: idea, intake (classify, prioritise, pick a track), discovery interview, mockup with approval, spec with acceptance criteria and NFRs, test-first build, ship (checks + PR), independent review, and backlog grooming. The **init** skill sets up a project: AGENTS.md, standards in docs/sdlc, git hooks, GitHub templates and CI.

Targets: Claude Code (plugin `sdlc@vimal-ai`, commands `/sdlc:<skill>`) and Hermes Agent (`external_dirs` + `/sdlc` bundle). Needs a capable model. See the repository README for install steps.
