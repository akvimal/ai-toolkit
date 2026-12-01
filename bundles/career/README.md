# career bundle

A personal job and freelance search assistant. The **job-scout** skill (`/career`) runs the flow:

1. **candidate-profile** - builds a saved profile (skills, experience, target roles, locations, rates, constraints) from your newest resume or LinkedIn profile, asking only about gaps, or from a one-question-at-a-time interview. It keeps a skill tracker, `skills.csv`, that you can edit; the tracker wins over the profile, and confirmed levels and exclusions change only with your say. After a hand edit it rebuilds just the profile's Skills section and search keywords; a profile without a tracker gets one filled from the profile, with no resume needed. Profile entries that are not skills stay until you agree to move them, and no scan runs while the tracker cannot be read unless you say so.
2. **job-market-scan** - job portals (LinkedIn, Naukri, Shine, foundit, Indeed and others), job-alert emails and company career pages (Greenhouse, Lever, Ashby, SmartRecruiters, Workday); deduped and scored for fit.
3. **freelance-scan** - Upwork, Fiverr (competitor gig research), Freelancer, vetted talent networks (Toptal, Braintrust, A.Team, ...), expert networks and contract roles; rate benchmarks.
4. **skill-demand-analysis** - hot skills, allied skills to the user's stack and the gaps worth closing, from posting counts.
5. **job-search-strategy** - positioning, target companies, channels, profile and resume drafts, upskilling and a weekly routine.

The assistant never applies, bids, messages, buys platform credits or edits a profile without explicit approval for that action.

**Personal data stays out of this repository.** The resume, profile, skill tracker and its backup, other trackers, reports and research logs (`logs/`: queries, result snippets and why each was kept or skipped) are written to a local data folder (default `~/job-search/`), never into the toolkit.

Targets: Claude Code (plugin `career@vimal-ai`, `scope: user`) and Hermes Agent (`/career` bundle). Needs a capable model with web access; a browser tool helps for signed-in sites. See the repository README for install steps.
