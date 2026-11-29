# career bundle

A personal job and freelance search assistant. The **job-scout** skill (`/career`) runs the flow:

1. **candidate-profile** - one-question-at-a-time interview (or a resume) to a saved profile: skills, experience, target roles, locations, rates, constraints.
2. **job-market-scan** - job portals (LinkedIn, Naukri, Shine, foundit, Indeed and others), job-alert emails and company career pages (Greenhouse, Lever, Ashby, SmartRecruiters, Workday); deduped and scored for fit.
3. **freelance-scan** - Upwork, Fiverr (competitor gig research), Freelancer, vetted talent networks (Toptal, Braintrust, A.Team, ...), expert networks and contract roles; rate benchmarks.
4. **skill-demand-analysis** - hot skills, allied skills to the user's stack and the gaps worth closing, from posting counts.
5. **job-search-strategy** - positioning, target companies, channels, profile and resume drafts, upskilling and a weekly routine.

The assistant never applies, bids, messages, buys platform credits or edits a profile without explicit approval for that action.

**Personal data stays out of this repository.** The profile, trackers, reports and research logs (`logs/`: queries, result snippets and why each was kept or skipped) are written to a local data folder (default `~/job-search/`), never into the toolkit.

Targets: Claude Code (plugin `career@vimal-ai`, `scope: user`) and Hermes Agent (`/career` bundle). Needs a capable model with web access; a browser tool helps for signed-in sites. See the repository README for install steps.
