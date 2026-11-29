---
name: job-market-scan
description: "Collect current job postings matching the candidate profile from job portals, job-alert emails and company career pages; dedupe, score fit and record them. Use when the user asks what jobs are open for them."
metadata:
  hermes:
    category: career
    tags: [career, jobs, research]
---

# job-market-scan

## When to use

- The user asks for open roles matching their profile, or a scheduled scan runs.

## Sources (use what is reachable; report what was blocked or empty)

- **Indian portals:** Naukri, Shine, foundit, Indeed India, Instahyre, iimjobs (senior roles), Hirist (tech), Cutshort, Wellfound (startups).
- **Global and remote:** LinkedIn Jobs, Indeed, Wellfound, company career pages.
- **LinkedIn:** prefer the user's LinkedIn job-alert emails as the main feed. When browsing linkedin.com in the user's signed-in browser, read only, open a modest number of pages, and stop if a security check appears.
- **Job-alert emails:** alerts from LinkedIn, Naukri, Shine, foundit, Indeed and recruiter mail from the last 7 days.
- **Company career pages:** find the careers page of each target company and its applicant tracking system. Many publish public JSON:
  - Greenhouse: `https://boards-api.greenhouse.io/v1/boards/<company>/jobs?content=true`
  - Lever: `https://api.lever.co/v0/postings/<company>?mode=json`
  - Ashby: `https://api.ashbyhq.com/posting-api/job-board/<company>`
  - SmartRecruiters: `https://api.smartrecruiters.com/v1/companies/<company>/postings`
  - Workday and others: read the careers page search results.

  Keep `companies.md` in the data folder (company, careers URL, tracking system, last checked).

## Procedure

1. Search with the keyword combinations from `profile.md`, emphasizing the target specialty without conflating total career tenure with specialty tenure. Filter by level and remote eligibility from the user's work location; postings from the last 14 days unless the user says otherwise.
2. For each posting capture: title, company, location, exact work arrangement (full-time/contract), stated weekly hours and duration, remote-eligible countries, required time-zone overlap/shift, experience required, salary/rate, required and nice-to-have skills, posted date, source URL, and date seen. Mark unstated fields as unknown.
3. Verify open status, work location/eligibility and posting date on the employer ATS/careers page when possible. A live application page does not establish recency; if no date is shown, record that. If aggregator and employer dates or terms conflict, preserve the conflict and use the employer page as authoritative. Exclude closed/404 roles rather than listing them as new.
4. Dedupe the same role across sources (same company, similar title and location); keep the company's own careers URL when there is one.
5. Score fit 0-100: role/level 30, must-have skills 30, domain 15, location/remote 15, company preference 10; give a one-line reason and flag any hard requirement not evidenced in the profile.
6. Flag suspicious postings (fees, personal email contacts, unrealistic pay, inconsistent employer/compensation details). If benchmarking compensation, state the source, sample size and whether the figure is posted pay or an estimate; keep the recommended ask separate from observed data.
7. Record:
   - Append to `jobs/tracker.csv` (date_seen, company, title, location, experience, salary, fit, url, source, status=`new`). Skip rows already present by URL.
   - Write `jobs/scan-YYYY-MM-DD.md`: top 10 by fit with reasons, then counts by source and which sources were blocked or empty.
   - Keep each posting's required and nice-to-have skills for **skill-demand-analysis**.
8. **Research log:** from the first search on, append to `logs/YYYY-MM-DD-job-market-scan.jsonl` as described under "Research log" in **job-scout** (if that skill cannot be invoked, read `../job-scout/SKILL.md`). In the reply, give its path.

## Pitfalls

- Never apply or contact anyone; ask before opening an application form.
- A posting seen only on an aggregator may be stale; prefer the company's page.

## Verification

- Every tracker row has a URL and date seen; no duplicate URLs.
- The scan report lists blocked or empty sources.

## Efficiency

- Use the public tracking-system endpoints before page scraping; open full postings only for candidates above fit 50.
- Split sources across sub-agents for a full scan if available.

## Agent notes

- Hermes: a scheduled scan can be created with the cron tool once the user approves the schedule.
