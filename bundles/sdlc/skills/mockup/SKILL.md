---
name: mockup
description: Decide whether a UI change needs a mockup, then build one that matches the project's own design system and components, capture before/after screenshots and get approval before any UI code. Use for issues labelled mockup/required or mockup/light, or whenever a UI change is unclear.
metadata:
  hermes:
    category: sdlc
    tags: [sdlc, development]
---

# mockup - decide, then mock consistently

Phase: BA. Deliverable: the approved mockup (when the UI changes).

Inputs: the issue, `docs/discovery/<n>.md` if present, `docs/sdlc/design-system.md` (required unless the decision is `mockup/not-needed`).

## 1. Decide (confirm the label)

| Decision | When | Output |
|---|---|---|
| `mockup/required` | New screen or flow; layout change; several roles; customer-facing; requirement unclear; someone else signs off | Low-fi first; hi-fi (real components) if customer-facing |
| `mockup/light` | New field, button, wording change | Annotated before/after screenshot |
| `mockup/not-needed` | Backend/API only, refactor, bug restoring intended behaviour | One-line reason on the issue; stop |

Rule of thumb: if two developers could build it differently from the same text, it needs a mockup.

**Design system gate** (after deciding). A `mockup/not-needed` change does not need the design system: stop as above. For the other two decisions, if `docs/sdlc/design-system.md` is missing or still contains any unfilled placeholder, treat it as missing: stop before mocking and run step 4 of **init** first (if that skill cannot be invoked, read `../init/SKILL.md` and follow the step). A project with no UI code yet is not an exception: step 4 then offers only the provided and library sources.
Unfilled placeholders are the `{{…}}` strings from the template `../init/templates/docs/sdlc/design-system.md`, still unchanged in the file. Any other `{{` text, such as `style={{...}}` or `{{ value }}`, is real content.

## 2. Reference screenshots

Start the dev server and capture the current screens that will change (Playwright: `npx playwright screenshot <url> docs/mockups/<n>/before-<name>.png`, desktop 1440 wide and mobile 390 wide). Ask the user for login steps or a seeded test account if pages need auth.

## 3. Build the mockup

- **Next.js / React**: a dev-only page at `app/(mockups)/mockups/<n>/page.tsx` (or `pages/mockups/<n>.tsx`), or a Storybook story if the repo uses Storybook. Use the real shared components and realistic fake data. Guard the route so it never ships: return `notFound()` unless `process.env.NODE_ENV !== 'production'`.
- **Other stacks / backend-rendered UI**: a single static HTML file in `docs/mockups/<n>/` that copies the project's CSS tokens.
- Low-fi: greyscale layout and real wording. Hi-fi: final components, tokens and states.
- Every mockup shows:
  - empty, loading and error states
  - mobile and desktop layouts
  - each role that sees something different
  - real wording, no lorem ipsum
  - accessibility basics: labels, focus order, contrast
- No new component unless the design system lacks one; if you add one, say why.

## Efficiency

- Screenshots are images and cost far more than text: capture only the screens that change, at 2 viewports, and do not open them again unless checking a specific fix.
- Read `design-system.md` and the 2-4 components you will use, not the whole component folder.
- Low-fi first. Build hi-fi only after the low-fi layout is agreed, so revisions are cheap.
- Change the mockup with small edits, not full rewrites.

## 4. Present for approval (gate G2)

Capture `after-*.png` screenshots of the mockup, post before/after on the issue (`gh issue comment <n> --body-file`, images committed under `docs/mockups/<n>/` and linked), list open questions, and ask the user to approve.
Changes go back into the mockup, never straight into code. On approval: `gh issue edit <n> --add-label mockup/approved` and set `status/ready` if the spec is done (Full: and signed off), else point to **spec** for `<n>`.

## Agent notes

<!-- shared:agent-notes - generated from shared/snippets/agent-notes.md; edit the snippet, not this block -->
- **Skill names in bold** (e.g. **build**) are sibling skills in the `sdlc` bundle. Claude Code: `/sdlc:<name>` (the `/sdlc` shortcut runs **route**). Hermes: `/<name>`, or `/sdlc` (bundle) to start from **route**.
- **Fresh session**: Claude Code `/clear` (or `/compact` to continue); Hermes `/new` (or `/compress`).
- **Sub-agents**: Claude Code uses the plugin's agents (`code-reviewer`, `issue-analyst`) or the Explore agent for searches; Hermes delegates a task with the brief from this skill's `references/` folder. Without sub-agents, do the work in-session following the same brief.
- **Model**: steps marked strong in `bundle.yaml` need a capable model; on a small local model, prefer the Fast track.
<!-- /shared:agent-notes -->
