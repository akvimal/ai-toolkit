# Phases and deliverables

Every sdlc step belongs to one phase. Each phase has named deliverables, so you can tell what a step must leave behind.

| Phase | Steps | Deliverables |
|---|---|---|
| **BA** (business analysis) | intake, assess, discover, mockup, spec | The issue (classified, with its Impact section); `docs/discovery/<n>.md`; `docs/specs/<n>.md` (ACs and NFRs); the approved mockup when the UI changes |
| **dev** (development) | build, ship | branch, tests, PR (one or more tests per AC) |
| **QA** (quality assurance) | review | `docs/qa/<n>.md` (AC to test map, NFR evidence, verdict) and `docs/qa/<n>.csv` (one row per AC: id, test, result) |

`<n>` is the issue number. On the Fast track there is no discovery or spec file; the issue's ACs are the source.

## Shared folder

Stakeholders who do not use git can read the BA and QA deliverables from a shared folder, such as a Google Drive mapped folder.

- Set it per person in `.sdlc.local.yml` at the repo root: `shared_folder: <path to your shared folder>`. The file is git-ignored; never commit it.
- The **publish** skill copies `docs/discovery/<n>.md`, `docs/specs/<n>.md` and the two QA files to `<shared folder>/<n>/` (`.md` as `.docx`, `.csv` as is). `docs/` stays the source; the copy is one way.
- With no folder set, or one that is missing or not writable, steps warn in one line and carry on.
