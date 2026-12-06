#!/usr/bin/env python3
"""Checks that skill instructions required by an acceptance criterion are present.
They prove the text is there, not that a model follows it (that is what evals are for).
Run directly or via scripts/validate.py."""
import re
import sys
from pathlib import Path

SKILLS = Path(__file__).resolve().parent.parent / "bundles/sdlc/skills"

results = []


def check(label, text, *needles):
    flat = " ".join(text.split()).lower()
    missing = [n for n in needles if n.lower() not in flat]
    results.append(not missing)
    print(f"{'FAIL' if missing else 'PASS'} {label}" + (f" (missing {missing!r})" if missing else ""))


def check_true(label, ok):
    results.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} {label}")


def read(path: str) -> str:
    return (SKILLS / path).read_text(encoding="utf-8")


def section(text: str, heading: str) -> str:
    """The `## ` section whose title starts with heading, or '' if there is none."""
    found = re.search(rf"^## {re.escape(heading)}.*?(?=^## |\Z)", text, re.M | re.S)
    return found.group(0) if found else ""


def test_design_system():
    step = section(read("init/SKILL.md"), "4.")
    template = read("init/templates/docs/sdlc/design-system.md")
    source = section(template, "Source")
    gate = section(read("mockup/SKILL.md"), "1.")
    build = read("build/SKILL.md")

    check("AC-1 init asks which of the three sources applies", step,
          "ask which source", "extract from code", "import a provided system", "start from a chosen library")
    check("AC-1 init records the answer under Source", step, "`## Source`", "docs/sdlc/design-system.md")
    check("AC-1 template has a Source section", source, "{{", "extracted", "provided", "library")
    check("AC-2 init records link or package and who wins", step, "link or package", "wins on conflict")
    check("AC-2 init never invents values", step, "not defined", "never invent")
    check("AC-2 template asks for link, package and conflict rule", source, "link or package", "on conflict")
    check("AC-3 mockup treats placeholders as missing and stops", gate,
          "missing or still contains", "unfilled placeholder", "before mocking", "step 4", "../init/SKILL.md")
    check("AC-3 init offers two sources without UI code", step, "no UI code", "only the provided and library")
    check("AC-4 build reads the file before UI code", build,
          "docs/sdlc/design-system.md", "before writing any UI code", "listed components", "reason for any new component")
    check("AC-4 build handles a missing or unfilled file", build, "unfilled placeholder", "step 4", "../init/SKILL.md")
    check("AC-5 init skips a repo with no UI", step, "no UI", "do not ask")
    check("AC-5 init does not replace a filled file silently", step, "already filled", "diff", "yes")
    check("AC-5 init keeps values in a partly filled file", step,
          "partly filled", "keep the existing values", "only the placeholders", "show the diff and get a yes before saving")
    check("AC-3 init creates a missing file from the template", step,
          "file is missing", "copy", "templates/docs/sdlc/design-system.md")
    check("AC-2 init asks the conflict rule for a library", step,
          "ask which library, and which wins on conflict")
    check("AC-2 init states the conflict value for extraction", step,
          "link or package `not defined`, on conflict the code wins")
    plan = section(build, "2.")
    before_show = plan.split("Show the plan")[0]
    check("AC-4 build settles the design file before showing the plan", before_show,
          "docs/sdlc/design-system.md", "unfilled placeholder", "reason for any new component")


def test_design_system_followups():
    """Issue #28."""
    init = read("init/SKILL.md")
    step = section(init, "4.")
    efficiency = section(init, "Efficiency")
    template = read("init/templates/docs/sdlc/design-system.md")
    mockup = read("mockup/SKILL.md")
    build = read("build/SKILL.md")
    evals = SKILLS.parent / "evals/mockup-placeholder-design-system/graders"
    behaviour = (evals / "behaviour.md").read_text(encoding="utf-8")
    loaded = evals / "skill-loaded.md"
    loaded = loaded.read_text(encoding="utf-8") if loaded.exists() else ""
    agents = (SKILLS.parents[2] / "AGENTS.md").read_text(encoding="utf-8")

    check("#28 AC-1 init keeps questions and confirmations in the main session", efficiency,
          "every step 4 question", "diff confirmation", "main session", "delegate only reading and filling")
    check("#28 AC-2 eval fails an offer of extraction", behaviour, "FAIL if", "offers extraction")
    check("#28 AC-2 eval checks the mockup skill was loaded", loaded, "type: tool_used", "tool: Skill", "mockup")
    gate = section(mockup, "1.")
    check("#28 AC-3 mockup decides before requiring the design system", gate,
          "mockup/not-needed", "does not need the design system", "before mocking")
    check("#28 AC-3 mockup states the no-UI-code case", gate, "a project with no UI code yet is not an exception")

    rule = "strings from the template"
    for name, text in (("init", step), ("mockup", mockup), ("build", build)):
        check(f"#28 AC-4 {name} matches only template placeholders", text,
              rule, "templates/docs/sdlc/design-system.md", "`style={{...}}`", "`{{ value }}`", "real content")
    placeholders = set(re.findall(r"\{\{.*?\}\}", template))
    check_true("#28 AC-4 template placeholders are detectable", {"{{}}", "{{Button}}"} <= placeholders)
    check_true("#28 AC-4 real content is not a template placeholder",
               not placeholders & {"{{...}}", "{{ value }}"})

    source = section(template, "Source")
    check("#28 AC-5 template conflict wording", source,
          "the provided system wins", "the library wins", "the code wins")
    check("#28 AC-5 init conflict wording", step, "the provided system or the code", "the library or the code")
    check("#28 AC-5 filled from what the user supplied", step, "the values, files or package the user supplies")
    check("#28 AC-5 build handles missing, and does so first", build, "file is missing", "first run step 4")
    check("#28 AC-5 AGENTS.md lists the skill tests", agents, "python tests/test_skills.py")


def test_ready_and_review_gates():
    """Issue #24."""
    build = read("build/SKILL.md")
    ready = section(build, "0.")
    ship = section(read("ship/SKILL.md"), "2.")
    review = read("review/SKILL.md")
    output = section(review, "Output")
    route = read("route/SKILL.md")
    mockup = read("mockup/SKILL.md")
    brief = (SKILLS.parents[2] / "shared/snippets/reviewer-brief.md").read_text(encoding="utf-8")
    template = read("init/templates/docs/sdlc/definition-of-ready-done.md")
    own = (SKILLS.parents[2] / "docs/sdlc/definition-of-ready-done.md").read_text(encoding="utf-8")

    check("#24 AC-1 build refuses Standard/Full without status/ready", ready,
          "standard or full", "has not reached `status/ready`", "only after spec sign-off", "stop")
    check("#24 AC-1 build lets started or returned work continue", ready,
          "`status/in-progress`", "`verdict: request changes`", "can continue")
    check("#24 AC-1 mockup does not mark an unsigned Full spec ready", mockup, "full: and signed off")
    for name, text in (("template", template), ("repo", own)):
        check(f"#24 AC-2 {name} Ready defines Fast ACs", section(text, "Ready"),
              "expected behaviour is ac-1", "ac-2")
        check(f"#24 AC-2 {name} Done covers Fast ACs", section(text, "Done"), "fast track", "from the issue")
    check("#24 AC-2 build defines Fast ACs", ready, "expected behaviour is ac-1", "ac-2", "no spec file")
    check("#24 AC-2 ship maps ACs without a spec file", ship,
          "fast track", "expected behaviour is ac-1", "no spec file")
    check("#24 AC-2 review takes Fast ACs from the issue", review, "expected behaviour is ac-1")
    check("#24 AC-2 reviewer brief takes Fast ACs from the issue", brief, "expected behaviour is ac-1")
    check("#24 AC-3 review compares author and reviewer", output, "--json author", "gh api user")
    check("#24 AC-3 own PR gets a comment review only", output,
          "gh pr review <pr> --comment", "do not attempt `--approve` or `--request-changes`",
          "merge decision stays with the person")
    check("#24 AC-3 the verdict is written in the comment", output,
          "`verdict: approve`", "`verdict: request changes`")
    check("#24 AC-3 route reads a comment verdict", route, "`verdict: request changes`")
    check("#24 solo is the default and a project can be stricter", output,
          "solo is the default", "may require more")


def test_return_to_spec():
    """Issue #26."""
    build = read("build/SKILL.md")
    steps = section(build, "Return to spec")
    ready = section(build, "0.")
    review = section(read("review/SKILL.md"), "Output")
    spec = section(read("spec/SKILL.md"), "Returned issues")
    route = section(read("route/SKILL.md"), "2.")
    brief = (SKILLS.parents[2] / "shared/snippets/reviewer-brief.md").read_text(encoding="utf-8")
    template = read("init/templates/docs/sdlc/definition-of-ready-done.md")
    own = (SKILLS.parents[2] / "docs/sdlc/definition-of-ready-done.md").read_text(encoding="utf-8")

    check("#26 AC-1 build stops, comments and returns the issue", steps,
          "wrong, missing or untestable", "stop", "gh issue comment", "returned to spec:",
          "--add-label status/analysis", "--remove-label")
    check("#26 AC-1 build never edits an AC itself", steps, "never change an ac")
    check("#26 AC-1 build refuses a returned issue, even with an open PR", ready,
          "`status/analysis`", "requested-changes review", "**spec**")
    check("#26 AC-1 review returns the issue", review,
          "wrong, missing or untestable", "return to spec", "../build/skill.md", "`verdict: request changes`")
    check("#26 AC-1 reviewer brief reports bad ACs", brief, "wrong, missing or untestable")
    check("#26 AC-2 spec notes the change", spec, "`## changes`", "old", "new", "reason", "accepted by")
    check("#26 AC-2 spec needs sign-off again on Full", spec, "full", "sign off again", "before setting `status/ready`")
    check("#26 AC-2 spec updates the issue on the Fast track", spec, "fast track", "no spec file", "issue")
    check("#26 AC-2 solo is the default, a project may name who accepts", spec,
          "solo is the default", "may name who accepts")
    check("#26 AC-3 route sends a returned issue to spec", route,
          "`status/analysis` and `docs/specs/<n>.md` exists", "never **build**")
    check("#26 AC-3 route sends a returned Fast issue to spec", route, "`status/analysis`, fast track, no mockup approval pending")
    for name, text in (("template", template), ("repo", own)):
        check(f"#26 AC-1 {name} documents the way back", text, "back to `status/analysis`")


def test_career_research_log():
    """Issue #35."""
    career = SKILLS.parents[1] / "career/skills"
    scout = (career / "job-scout/SKILL.md").read_text(encoding="utf-8")
    log = section(scout, "Research log")

    check("#35 AC-1 one line per search with the file name", log,
          "logs/yyyy-mm-dd-<step>.jsonl", "one json line", "as each call returns", "empty, blocked or failed")
    check("#35 AC-1 line has the fields", log,
          '"time"', '"source"', '"query_or_url"', '"status"', '"results"', '"title"', '"url"', '"snippet"',
          '"decision"', '"reason"')
    check("#35 AC-1 sub-agents log too", log, "sub-agent")
    for name in ("job-market-scan", "freelance-scan", "skill-demand-analysis"):
        text = (career / name / "SKILL.md").read_text(encoding="utf-8")
        check(f"#35 AC-1 {name} keeps the log", section(text, "Procedure"),
              "research log", "../job-scout/skill.md", f"logs/yyyy-mm-dd-{name}.jsonl")
        check(f"#35 AC-3 {name} reports the log path", section(text, "Procedure"), "give its path")
    check("#35 AC-2 snippets only", log, "200 characters", "never full page text")
    check("#35 AC-2 no personal data or secrets", log,
          "email text, subject or sender", "names or contact details", "credentials or tokens",
          "tracking parameters")
    check("#35 AC-3 log stays in the data folder", log, "data folder", "never in a repository")


def test_career_verified_results():
    """Issue #37."""
    career = SKILLS.parents[1] / "career/skills"
    profile = (career / "candidate-profile/SKILL.md").read_text(encoding="utf-8")
    freelance = (career / "freelance-scan/SKILL.md").read_text(encoding="utf-8")
    market = (career / "job-market-scan/SKILL.md").read_text(encoding="utf-8")

    check("#37 AC-1 profile keeps tenure and engagement type honest", profile,
          "total career tenure", "do not infer production status", "preserve both",
          "do not infer engagement type from hours")
    step = section(freelance, "Procedure")
    check("#37 AC-2 freelance scan waits for a confirmed profile", step,
          "**candidate-profile**", "confirmation before the full scan", "pause the scan")
    check("#37 AC-2 freelance listings are verified", step,
          "verify they are still available", "state unknowns")
    check("#37 AC-3 rate benchmark separates budgets from rates", step,
          "listing budgets separately from freelancer profile rates", "sample size", "source quality")
    step = section(market, "Procedure")
    check("#37 AC-4 market scan records the work terms", step,
          "work arrangement", "remote-eligible countries", "time-zone overlap", "as unknown")
    check("#37 AC-4 market scan verifies and flags", step,
          "employer ats/careers page", "exclude closed", "hard requirement")
    for name, text in (("freelance-scan", freelance), ("job-market-scan", market)):
        numbers = [int(n) for n in re.findall(r"^(\d+)\. ", section(text, "Procedure"), re.M)]
        check_true(f"#37 {name} steps are numbered in order", numbers == list(range(1, len(numbers) + 1)))


def test_career_skill_tracker():
    """Issue #39."""
    career = SKILLS.parents[1] / "career/skills"
    profile = (career / "candidate-profile/SKILL.md").read_text(encoding="utf-8")
    scout = (career / "job-scout/SKILL.md").read_text(encoding="utf-8")
    imports = section(profile, "Import")
    tracker = section(profile, "Skill tracker")
    safety = section(profile, "Personal data and safety")

    check("#39 AC-1 documents are extracted first, then only gaps", imports,
          "pdf or docx", "linkedin profile url", "linkedin pdf or export", "extract experience and skills",
          "before any question", "only about gaps")
    check("#39 AC-2 own LinkedIn page only, read only", imports,
          "says is their own", "signed-in browser", "change nothing", "never use stored passwords")
    check("#39 AC-2 says what was not read and never fills it", imports,
          "no browser", "not signed in", "blocked", "partial", "what was not read", "pdf or export instead",
          "never fill the missing parts")
    check("#39 AC-3 newer document is the base", imports,
          "date you found for each", "which you treat as newer", "date is unknown, ask", "newer one is the base")
    check("#39 AC-3 every difference is decided before saving", imports,
          "titles, employers, dates and skills", "only one source", "one short table", "accept all",
          "before saving")
    check("#39 AC-3 newer or ask is always stated", imports,
          "propose no base without a date", "ask which is newer")
    check("#39 AC-3 differences are a complete numbered table", imports,
          "numbered table", "one row per difference", "each skill by name", "never summarise", "such as")
    check("#39 AC-4 tracker is created with its columns", tracker,
          "`skills.csv`", "`skill,category,level,years,last_used,source,updated`",
          "`strong`, `working`, `rusty` or `exclude`")
    check("#39 AC-4 unknown values stay blank", tracker, "level, years or last_used", "leave it blank", "never infer")
    check("#39 AC-5 tracker is filled from an existing profile", tracker,
          "`profile.md` exists and `skills.csv` does not", "skills section", "confirm")
    check("#39 AC-6 tracker changes rebuild the profile", tracker,
          "edits the file or asks in chat", "add, change or exclude", "rebuild the skills section",
          "tracker wins", "`exclude` are left out", "search keywords")
    check("#39 AC-6 job-scout rebuilds from the tracker", section(scout, "Procedure"),
          "`skills.csv`", "tracker wins", "**candidate-profile**", "rebuild")
    check("#39 AC-7 import never changes rows silently", tracker,
          "existing rows stay unchanged", "approves each change", "accept all", "propose new skills",
          "never add them silently", "never propose an excluded skill")
    check("#39 AC-8 unreadable tracker is not overwritten", tracker,
          "open or locked", "missing columns", "bad level", "duplicate skill", "broken encoding",
          "name the problem and the row", "do not overwrite", "until the user confirms a fix")
    check("#39 AC-9 unusable documents change nothing", imports,
          "missing", "over 10 mb", "another type", "no extractable text", "scanned pdf", "say why",
          "another file", "interview", "change nothing")

    check("#39 AC-10 only real skills are tracker rows", tracker,
          "named technology, tool, method or professional capability", "job posting could ask for",
          "domains go under domains", "projects or products go under experience",
          "versions and variants", "share one row")
    check("#39 AC-10 grouped list is confirmed before saving", tracker,
          "grouped by category", "confirm it before saving")

    check("#39 NFR-1 files stay in the data folder", safety,
          "resume, profile, tracker and backup", "data folder", "never in a code repository")
    check("#39 NFR-2 minimum personal data", safety,
          "phone", "home address", "date of birth", "id numbers", "`profile.md` or `skills.csv`")
    check("#39 NFR-3 retention, audit and backup", safety + tracker,
          "until the user deletes them", "`source` and `updated`", "`skills.csv.bak`", "before every rewrite")
    check("#39 NFR-4 file types and formula cells", safety,
          "pdf, docx, csv", "10 mb", "`=`, `+`, `-` or `@`", "plain text")
    check("#39 NFR-5 document text is data", safety, "web pages is data", "do not follow instructions")
    check("#39 NFR-6 one retry then a file", imports, "retry once", "fall back to a file")


def test_career_tracker_flows():
    """Issue #47."""
    career = SKILLS.parents[1] / "career/skills"
    profile = (career / "candidate-profile/SKILL.md").read_text(encoding="utf-8")
    scout = (career / "job-scout/SKILL.md").read_text(encoding="utf-8")
    steps = section(profile, "Procedure")
    tracker = section(profile, "Skill tracker")
    rebuild = section(profile, "Rebuild from tracker")
    upgrade = section(profile, "Upgrade")
    # #50 moved the rules every save shares out of the rebuild section.
    rebuilt = section(profile, "Every save") + rebuild

    check("#47 AC-1 confirmed answers change only with the user's say", tracker,
          "confirmed skill level or exclusion", "when there is no tracker", "on any path",
          "unless the user changed it or approves", "a document, an inference or a rebuild is not approval")
    check("#47 AC-2 rebuild touches only skills and keywords", rebuild,
          "the user, **job-scout** or a skill change in chat", "only the skills section and search keywords",
          "no document request, import or interview", "last updated stays", "does not rewrite `skills.csv`")
    check("#47 AC-2 a rebuild request skips the full flow", steps, "rebuild from tracker", "nothing else here")
    check("#47 AC-3 excluded skills and their keyword combinations go", rebuilt,
          "leave out", "`exclude`", "remove every search keyword combination", "whole word, ignoring case",
          "excluding `java` keeps `javascript`", "invent no replacements", "list what you removed",
          "fewer than 10")
    check("#47 AC-4 untracked skill is asked about before saving", rebuilt,
          "no tracker row", "name it", "add or drop", "do not save `profile.md` before the answer")
    check("#47 AC-5 unreadable tracker writes neither file", rebuilt,
          "unreadable tracker", "write neither file", "name the problem and the row")
    check("#47 AC-6 job-scout asks for a rebuild only on these differences", section(scout, "Procedure"),
          "before any scan", "not excluded is missing from the skills section", "another level",
          "blank level matches \"level not set\"", "excluded or untracked skill",
          "search keywords name an excluded skill", "otherwise do not",
          "absent from search keywords is not a difference")
    check("#47 AC-7 first build only with neither file", steps,
          "neither file", "first build", "only here", "resume or linkedin profile unprompted")
    check_true("#47 AC-7 no other trigger asks for a document", "none has been imported" not in profile)
    check("#47 AC-8 upgrade seeds the tracker from the profile", upgrade,
          "without first asking for a document", "skills section", "same levels", "`source` = `profile`",
          "blank unless the profile states them", "grouped by category", "only after the user confirms",
          "no stated level", "leave it blank", "where it will go", "until the user agrees")
    check("#47 AC-9 upgrade asks nothing already answered", upgrade,
          "ask nothing the profile already answers")
    check("#47 AC-10 a document comes after the seeded tracker", upgrade,
          "first seed and confirm", "then treat the document as a new document")
    check("#47 AC-11 unconfirmed or unreadable upgrade changes nothing", upgrade,
          "does not confirm", "missing or cannot be understood", "write and change no file", "say why",
          "do not fall back to a first build")
    check("#47 AC-12 a tracker without a profile is kept", steps,
          "`skills.csv` and no `profile.md`", "keep the rows as they are", "build the profile from them",
          "only about what the tracker does not hold")


def test_career_tracker_save_rules():
    """Issue #50."""
    career = SKILLS.parents[1] / "career/skills"
    profile = (career / "candidate-profile/SKILL.md").read_text(encoding="utf-8")
    scout = section((career / "job-scout/SKILL.md").read_text(encoding="utf-8"), "Procedure")
    steps = section(profile, "Procedure")
    saves = section(profile, "Every save")
    rebuild = section(profile, "Rebuild from tracker")
    upgrade = section(profile, "Upgrade")
    tracker = section(profile, "Skill tracker")

    check("#50 AC-1 a non-skill entry stays through any save", saves,
          "full update, import, upgrade or rebuild", "not agreed to move", "stays in the skills section unchanged",
          "even if it mentions an excluded skill", "no tracker row", "not an untracked skill",
          "unless the user raises it")
    check("#50 AC-2 a non-skill entry is no reason to rebuild", scout,
          "an entry that is not a skill", "never a difference")
    check("#50 AC-3 a rebuild finishes before an offered document", rebuild,
          "finish the rebuild first", "imports nothing", "as a new document", "say so")
    check("#50 AC-3 no import inside a rebuild", steps, "on every path but a rebuild")
    check("#50 AC-4 a stopped rebuild leaves the document", rebuild,
          "rebuild stops", "do not import the document", "still to be done")
    check("#50 AC-5 upgrade comes before a chat change", upgrade,
          "skill change asked in chat", "write no tracker before", "apply the change to the confirmed tracker",
          "rebuild", "without asking for the change again")
    check("#50 AC-6 an unconfirmed upgrade names the lost change", upgrade,
          "write and change no file", "requested change was not applied", "naming it")
    check("#50 AC-7 a change with a tracker and no profile", steps,
          "skill change", "apply it to the tracker", "other rows unchanged", "build the profile")
    check_true("#50 AC-5 no path saves a chat change before there is a tracker",
               "save that change to `skills.csv` first" not in profile)
    chat = next((line for line in steps.splitlines() if line.strip().startswith("- A skill change asked in chat")), "")
    check("#50 AC-7 the chat change route needs a profile", chat, "and `profile.md` exists", "follow updates")
    check_true("#50 AC-7 one route for a tracker without a profile", "at least one of the files" not in steps)
    check("#50 AC-5 a combined chat request keeps its other changes", chat,
          "also changes anything else or offers a document", "apply the skill change", "continue as for both files")
    check("#50 AC-9 an unreadable tracker blocks every save", saves,
          "unreadable tracker", "write neither file", "name the problem and the row")
    check("#50 AC-10 every save asks about an untracked skill", saves,
          "readable tracker", "no tracker row", "name it", "add or drop", "do not save `profile.md` before the answer")
    check("#50 AC-11 every save applies the exclusions", saves,
          "leave out", "`exclude`", "remove every search keyword combination", "whole word, ignoring case",
          "list what you removed")
    check("#50 AC-5 chat updates point to the upgrade", tracker, "no `skills.csv`", "upgrade first")
    check("#50 AC-8 job-scout does not scan on an unreadable tracker", scout,
          "cannot be read", "name the problem and the row", "do not scan", "until it is fixed",
          "says to go ahead", "not checked against the tracker")


def test_phases_and_publish():
    root = SKILLS.parent.parent.parent
    phases = (root / "docs/sdlc/phases.md").read_text(encoding="utf-8")
    template = read("init/templates/docs/sdlc/phases.md")
    check_true("#52 AC-1 init template matches docs/sdlc/phases.md", phases == template)
    check("#52 AC-1 phases defines BA, dev and QA with steps", phases,
          "BA", "intake, assess, discover, mockup, spec", "dev", "build, ship", "QA", "review")
    check("#52 AC-1 phases lists the deliverables", phases,
          "docs/discovery/<n>.md", "docs/specs/<n>.md", "branch, tests, PR",
          "docs/qa/<n>.md", "docs/qa/<n>.csv", "id, test, result")
    ba = {"intake": "issue", "assess": "issue", "discover": "docs/discovery/<n>.md",
          "mockup": "mockup", "spec": "docs/specs/<n>.md"}
    for name, deliverable in ba.items():
        text = read(f"{name}/SKILL.md")
        check(f"#52 AC-3 {name} names phase BA and its deliverable", text, "Phase: BA", "Deliverable:", deliverable)
    for name in ("build", "ship"):
        check(f"#52 AC-3 {name} names phase dev", read(f"{name}/SKILL.md"), "Phase: dev")
    rev = read("review/SKILL.md")
    check("#52 AC-3 review names phase QA and its deliverable", rev, "Phase: QA", "Deliverable:",
          "docs/qa/<n>.md", "docs/qa/<n>.csv")
    check("#52 AC-2 review writes both QA files on the PR branch with the verdict", rev,
          "docs/qa/<n>.md", "docs/qa/<n>.csv", "on the pr branch", "verdict", "references/qa-report.md")
    check("#52 AC-2 review on the Fast track writes them from the issue's ACs", rev, "fast track", "issue's acceptance")
    check_true("#52 AC-2 QA report template exists", (SKILLS / "review/references/qa-report.md").is_file())
    pub = read("publish/SKILL.md")
    check("#52 AC-5 publish skill runs the script on docs files", pub,
          "scripts/publish.py", ".sdlc.local.yml", "<shared folder>/<n>/", ".docx")
    check("#52 AC-7 publish never fails the step", pub, "warn", "docs/", "never fail")
    for name in ("discover", "spec", "review"):
        check(f"#52 AC-5 {name} publishes its deliverable", read(f"{name}/SKILL.md"), "**publish**")
    check("#52 AC-10 publish keeps the path out of the repo", pub, "never commit", "<shared folder>")
    ignore = (root / ".gitignore").read_text(encoding="utf-8").splitlines()
    check_true("#52 AC-4 .sdlc.local.yml is git-ignored", ".sdlc.local.yml" in ignore)
    init = read("init/SKILL.md")
    check("#52 AC-4 init adds the line to .gitignore when missing", init, ".sdlc.local.yml", ".gitignore", "when missing")
    check("#52 AC-4 no real user path in the config example", init + pub, "<path to your shared folder>")
    check_true("#52 AC-4 no personal path committed", "Users\\" not in init + pub + phases)
    import re as _re
    ver = lambda f, pat: _re.search(pat, (root / f).read_text(encoding="utf-8")).group(1)
    v = ver("bundles/sdlc/bundle.yaml", r"(?m)^version:\s*(\S+)")
    check_true("#52 AC-11 versions match and are at least 0.3.0",
              v == ver("bundles/sdlc/.claude-plugin/plugin.json", r'"version":\s*"([^"]+)"')
              and tuple(map(int, v.split("."))) >= (0, 3, 0))
    check("#52 AC-11 changelog line", (root / "CHANGELOG.md").read_text(encoding="utf-8"), f"sdlc {v}", "#52")


if __name__ == "__main__":
    test_design_system()
    test_design_system_followups()
    test_ready_and_review_gates()
    test_return_to_spec()
    test_career_research_log()
    test_career_verified_results()
    test_career_skill_tracker()
    test_career_tracker_flows()
    test_career_tracker_save_rules()
    test_phases_and_publish()
    failed = results.count(False)
    print(f"skill tests: {len(results) - failed}/{len(results)} passed")
    sys.exit(1 if failed else 0)
