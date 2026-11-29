---
name: candidate-profile
description: "Interview the user and save a candidate profile (skills, experience, target roles, locations, rates, constraints) for job and freelance search. Use before any scan when no current profile exists or the user's goals changed."
metadata:
  hermes:
    category: career
    tags: [career, jobs, profile]
---

# candidate-profile

## When to use

- Before a scan, when `profile.md` in the job-search data folder is missing or older than 60 days.
- When the user says their goals, location or availability changed.

## Procedure

1. **Start from documents if offered.** A resume (PDF/DOCX) or a LinkedIn profile export: extract first, then ask only about gaps. Keep total career tenure distinct from years in the target specialty; do not infer production status, measurable outcomes, or skill depth from broad resume claims.
2. **Interview, one question per turn**, choosing the highest-value unknown next:
   1. Target roles and level.
   2. Core skills grouped as languages/frameworks, cloud/platform, data/AI, domain, leadership; which are strong, working or rusty.
   3. Total and relevant years; industries and domains.
   4. Locations: cities, remote, hybrid, relocation, countries (and work authorisation where it matters).
   5. Employment type: full-time, contract, consulting, fractional, freelance. If anything other than full-time is in scope, also ask (one at a time): target hourly or day rate and currency, hours per week, preferred engagement (hourly, fixed project, retainer, advisory calls), client time zones, existing freelance profiles and their status.
   6. Compensation expectation and notice period (optional; the user may skip).
   7. Company preferences: product or services, startup or enterprise, sectors to target or avoid, dream companies.
   8. Deal-breakers.

   Clarify an ambiguous answer with one focused follow-up. Never re-ask an answered item.
3. **Save** `profile.md` with: Summary, Target roles, Skills (strong / working / rusty), Experience, Domains, Locations, Employment types and rates, Preferences, Constraints, Search keywords (10-20 keyword and synonym combinations), Last updated.
4. **Confirm.** Show a short recap and ask the user to confirm or correct it before any scan.

## Pitfalls

- Do not assume skills from a job title; ask.
- Treat the user's explicit current availability and preferences as more current than generic resume boilerplate; preserve both when the resume and user statement differ.
- Do not infer engagement type from hours alone: if “40 hours” could mean full-time employment or a fixed-hour contract, ask whether to search one or both because hours do not define classification.
- Compensation and rates are optional; never press for them.

## Verification

- `profile.md` exists, has every section and a Last updated date, and the user confirmed the recap.

## Efficiency

- Read only the resume sections needed; one short question per turn; write the profile to the file, not the chat.

## Agent notes

- Claude Code: ask each question with the question tool when it is available. Hermes: use the clarify tool for single-choice questions.
