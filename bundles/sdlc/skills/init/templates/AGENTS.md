# {{PROJECT_NAME}}

{{ONE_LINE_PURPOSE}}

Instructions for any AI coding agent (Claude Code, Hermes, Codex, ...) and for people. Agent-specific notes live in that agent's own file (e.g. `CLAUDE.md`), which imports this one.

## Stack

- {{e.g. Next.js 15 (App Router), TypeScript, Tailwind, shadcn/ui}}
- {{e.g. NestJS 11, PostgreSQL via Prisma}}
- {{e.g. Spring Boot 3, Java 21, Maven}}

## Commands

| Task | Command |
|---|---|
| Install | `{{npm ci}}` |
| Dev server | `{{npm run dev}}` |
| Lint | `{{npm run lint}}` |
| Typecheck | `{{npm run typecheck}}` |
| Unit tests | `{{npm test}}` |
| Integration tests | `{{npm run test:int}}` |
| E2E | `{{npx playwright test}}` |
| Build | `{{npm run build}}` |

### Quality checks (run by the ship step in this order)

1. Lint · 2. Typecheck · 3. Unit tests with coverage · 4. Integration tests · 5. Dependency audit · 6. Build

## How we work (lean SDLC)

Every change follows the `sdlc` skills. Standards live in `docs/sdlc/`.

- Any development request: run the **route** skill (the `/sdlc` command) unless the user names a specific sdlc skill. It detects whether this is an idea, new work, an issue at some stage, a PR or backlog work, and runs the right step.
- No code without a GitHub issue. Branch names: `feat|fix|chore/<issue>-<slug>`. Never commit to `main` (git hooks in `.githooks/` enforce it).
- Track decides the path: Fast (intake → build → ship → review), Standard (+ discover lite, mockup if needed, spec), Full (+ full interview, mockup approval, spec sign-off).
- UI changes labelled `mockup/required` need `mockup/approved` before UI code.
- Tests first. Test names include the acceptance criterion id (`AC-2 ...`). Bugs start with a failing test.
- Conventional Commits with the issue number: `feat(scope): summary (#123)`.
- Definition of Ready / Done: `docs/sdlc/definition-of-ready-done.md`.

## Working efficiently (tokens, cost, speed)

- One issue per session. State lives in GitHub labels and `docs/` files, so finish a step, start a fresh session, and resume with the route skill and the issue number.
- Read narrowly: `grep`/`rg` first, then only the needed line ranges. Never read lockfiles, `dist/`, `build/`, `node_modules/`, `target/`, coverage reports or generated code. Don't re-read a file you just edited.
- Fetch narrowly: `gh ... --json <only needed fields>` and `--jq` to trim; add `--comments` only when the discussion matters.
- Run narrowly: targeted tests for the files changed while building; the full suite once at ship. Use quiet flags and `| tail -n 40`; quote only failing lines, never whole logs.
- Broad searches across many files go to a sub-agent if your agent has them, so only the conclusion enters the session.
- Write long output (specs, reports, discovery notes) to files; reply with a few lines and the path.
- Use a strong model for Full-track discovery and specs and for hard bugs; a cheaper model is fine for Fast-track work.

## Conventions

- {{folder structure: where modules, components, tests live}}
- {{error handling pattern}}
- {{logging: structured logger, correlation id; never log PHI/PII or secrets}}
- {{API style: REST, error format, versioning}}
- Reuse components listed in `docs/sdlc/design-system.md`; add new ones only with a reason.

## Do not

- Edit `.env*` or credential files; add placeholders to `.env.example`.
- Use real patient, customer or financial data in tests, fixtures or seed files.
- Lower coverage thresholds or skip git hooks (`--no-verify`).
