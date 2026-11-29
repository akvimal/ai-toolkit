---
name: freelance-scan
description: "Find contract, consulting and freelance work on marketplaces (Upwork, Fiverr, Freelancer), vetted talent networks, expert networks and contract roles; benchmark rates and score fit. Use when the user wants gigs, contracts or consulting leads."
metadata:
  hermes:
    category: career
    tags: [career, freelance, consulting]
---

# freelance-scan

## When to use

- The profile's employment types include contract, consulting, fractional or freelance, or the user asks for gigs, projects or consulting leads.

## Sources by type

- **Project marketplaces** (clients post work, freelancers bid): Upwork, Freelancer.com, PeoplePerHour, Guru. Filter by expert level, hourly or fixed price, client spend history and payment verified. Many Upwork details need the user's signed-in browser; read only.
- **Seller marketplaces** (buyers search sellers; there are no posts to answer): Fiverr, including Fiverr Pro. Research competing gigs for the user's services instead: titles, packages, prices, delivery times, reviews and order volume.
- **Vetted talent networks** (apply once, get matched): Toptal, Braintrust, A.Team, Arc.dev, Gun.io, Turing, Lemon.io, Index.dev, Uplers, Contra, Malt. Record acceptance process, typical rates, engagement types and whether briefs are public.
- **Expert networks** (paid one-off consultation calls, suited to senior domain experts): GLG, AlphaSights, Guidepoint, Third Bridge, Coleman. Note sign-up requirements.
- **Contract roles on job portals:** LinkedIn (job type Contract), Naukri / foundit / Indeed contract and part-time filters, Wellfound contract roles, company career pages listing contractor or consultant roles, and consulting or staff-augmentation firms.

## Procedure

1. Search with the profile keywords plus engagement terms: contract, freelance, consultant, fractional, part-time, advisor, architecture review, implementation.
2. Capture: platform, title, client or company, client location and time zone, engagement type (hourly / fixed / retainer / call), budget or rate, duration, hours per week, required skills, posted date, proposals count, client payment-verified / spend / rating, URL, date seen.
3. Score fit 0-100: skills 35, seniority and value 20, budget against target rate 20, client quality 15, time zone and hours 10; one-line reason.
4. Flag red flags: off-platform payment, unpaid test work, vague scope with a tiny budget, requests for personal documents or account access.
5. **Rate benchmark:** from the listings and competing Upwork and Fiverr profiles, report the observed hourly and fixed-project ranges by platform and seniority, with sample size, labelled as today's sample. Recommend a target rate band and an entry offer.
6. **Profile and offer drafts:** Upwork headline, overview, specialised profiles, portfolio items and a first-jobs plan (small scoped reviews or prototypes that earn reviews); 2-3 Fiverr gig ideas with Basic / Standard / Premium packages and prices; which talent networks to apply to first and how to prepare for vetting.
7. Record:
   - Append to `freelance/tracker.csv` (date_seen, platform, title, client, type, budget_rate, duration, fit, url, status=`new`).
   - Write `freelance/scan-YYYY-MM-DD.md`: top opportunities, networks worth joining first, rate benchmarks, profile and gig drafts, blocked or empty sources.
8. **Research log:** from the first search on, append to `logs/YYYY-MM-DD-freelance-scan.jsonl` as described under "Research log" in **job-scout** (if that skill cannot be invoked, read `../job-scout/SKILL.md`). In the reply, give its path.

## Pitfalls

- Never submit proposals or bids, accept contracts, buy credits (such as Upwork Connects), create or edit gigs or profiles, or message clients without explicit approval for that specific action. Draft only.
- Rates from a small sample are indicative; say so.

## Verification

- Every opportunity has a URL and date seen; the benchmark states its sample size.

## Efficiency

- Skim listing pages first and open full posts only above fit 50; reuse the network notes in the data folder instead of re-researching each run.

## Agent notes

- Signed-in marketplace pages need the user's own browser (Claude in Chrome, or the Hermes browser with the user's profile); never use stored passwords.
