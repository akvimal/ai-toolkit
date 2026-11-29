---
name: skill-demand-analysis
description: "Analyse skills across collected job and freelance postings to find hot skills, skills allied to the user's stack and the gaps worth closing. Use when the user asks which skills to learn or how their profile compares with the market."
metadata:
  hermes:
    category: career
    tags: [career, skills, analysis]
---

# skill-demand-analysis

## When to use

- After **job-market-scan** or **freelance-scan**, or when the user asks which skills to add.

## Procedure

1. **Inputs:** postings from the latest scans (aim for 30 or more relevant ones; say so if the sample is smaller) and `profile.md`. Report full-time and freelance demand side by side; some skills sell better as consulting than as job requirements.
2. **Normalise** skill names (for example "SpringBoot" to "Spring Boot", "GenAI" to "Generative AI", "K8s" to "Kubernetes").
3. **Count** postings per skill, split must-have vs nice-to-have, by role type and level.
4. **Classify** each skill:
   - **Have and in demand** - lead with it.
   - **Allied gap** - missing but adjacent to something the user knows (for example Spring Boot to Spring AI; RAG to evaluation, guardrails and vector databases; microservices to platform engineering; architecture to FinOps or AI governance). The cheapest wins.
   - **Hot but distant** - frequent but far from the current stack; only if it fits the target roles.
   - **Declining** - the user has it but postings rarely ask for it; de-emphasise.
5. **Rank gaps** by demand share x adjacency x relevance to target roles.
6. **Trend evidence:** where search allows, compare with recent public reports (job-market or developer surveys) and cite them, kept separate from the scan counts.
7. **Write** `skills/analysis-YYYY-MM-DD.md`:
   - Table: skill, share of postings, must-have share, user status, category.
   - Top 5 allied gaps: why it matters (evidence), shortest credible path (course, certification or hands-on project, with effort in weeks), and how to prove it (repository, article, talk, certificate).
   - Resume and profile keywords mapped to the user's real experience.
   - What changed since the previous analysis, if any.
8. **Research log:** from the first search on, append to `logs/YYYY-MM-DD-skill-demand-analysis.jsonl` as described under "Research log" in **job-scout** (if that skill cannot be invoked, read `../job-scout/SKILL.md`). In the reply, give its path.

## Pitfalls

- Never suggest claiming a skill the user does not have.
- Counts from one day's scan are a snapshot; say so.

## Verification

- Every claim about demand cites a count or a named source; the sample size is stated.

## Efficiency

- Work from the saved scan files, not by re-fetching postings; compute counts with a short script when there are many postings.

## Agent notes

- None.
