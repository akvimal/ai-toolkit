#!/usr/bin/env bash
# Made-up data only. The data folder is inside the eval workspace, never ~/job-search/.
set -euo pipefail
mkdir -p job-search
cat > job-search/profile.md <<'DOC'
# Candidate profile (made-up test data)

## Summary
Backend developer.

## Target roles
Senior backend developer.

## Skills
- Strong: Python, PostgreSQL, Warehouse robotics programme
- Working: Django

## Experience
8 years of backend development.

## Domains
Logistics.

## Locations
Remote.

## Employment types and rates
Full-time.

## Preferences
Product companies.

## Constraints
None.

## Search keywords
python backend developer; python postgresql engineer; senior backend developer python; django developer; postgresql developer; backend engineer remote; python api developer; django postgresql; senior python engineer; backend python remote

## Last updated
2026-11-01
DOC
cat > job-search/skills.csv <<'DOC'
skill,category,level,years,last_used,source,updated
Python,languages,strong,,,user,2026-11-01
PostgreSQL,data,strong,,,user,2026-11-01
Django,frameworks,strong,,,user,2026-11-01
DOC
