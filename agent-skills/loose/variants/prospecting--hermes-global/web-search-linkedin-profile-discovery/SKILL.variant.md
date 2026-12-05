---
name: web-search-linkedin-profile-discovery
description: "Find pros via public LinkedIn snippets using web_search."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [prospecting, linkedin, web-search, public-profiles, lead-discovery]
    related_skills: [fresno-web-disc-search-cycle, fresno-web-scout-patterns, lead-finding-free-sources]
---

# Web Search LinkedIn Public Profile Discovery

## Trigger
When you need to find real, named professionals (coaches, consultants, distributors, trainers, etc.) in a specific geography using only public web search. Works in cron mode where browser automation and authenticated LinkedIn APIs are unavailable.

## Core Technique: `site:linkedin.com/in` + Role + City Queries

The Hermes `web_search` tool (DuckDuckGo backend) returns public LinkedIn profile snippets when queried with:

```
site:linkedin.com/in "City, CA" "Role Keyword"
```

### Proven Query Patterns (Sep 2026, Fresno Metro)

| Target Role | Example Query | Yield |
|-------------|---------------|-------|
| MLM / Network Marketing Consultants | `site:linkedin.com/in "Fresno, CA" "Independent Consultant" OR "Brand Partner" OR "Wellness Advocate"` | Arbonne, Rodan+Fields, doTERRA consultants |
| Health / Wellness Coaches | `site:linkedin.com/in "Fresno, CA" "Health Coach" OR "Wellness Coach" OR "Integrative Health"` | Functional health coaches, corporate wellness leads |
| Fitness Professionals | `site:linkedin.com/in "Fresno, CA" "Fitness Coach" OR "Personal Trainer" OR "Strength Coach"` | Gym trainers, studio owners, independent coaches |
| doTERRA / Young Living / Arbonne / Rodan+Fields / Plexus | `site:linkedin.com/in "Clovis, CA" "doTERRA" OR "Young Living" OR "Arbonne" OR "Rodan" OR "Plexus"` | Brand-specific distributors |

### Why This Works
- Public LinkedIn profile pages (`/in/username`) are static HTML served without JS challenge.
- DuckDuckGo indexes these pages and returns snippets containing: **Name**, **Headline**, **Location**, **Connection count**.
- Snippets are sufficient to extract `first_name`, `last_name`, `occupation`, `city`, and a `source_url` (the profile link).
- No authentication, cookies, or browser automation required.

## Extraction Rules (Post-Search)

1. **Keep only results where the snippet explicitly names the target city** (Fresno, Clovis, Madera, Visalia, Tulare, Hanford). Discard "Greater Fresno Area" or "California" only.
2. **Require a clear professional title** in the headline (e.g., "Independent Consultant at Arbonne", "Health Coach at Nutrition Dynamic", "Fitness Coach at Retro Fitness"). Discard generic "Student at X" or "Owner at [vague business]".
3. **Filter out non-person entities**: company pages, job postings, event pages, "People also viewed" aggregates.
4. **Deduplicate by profile URL** — same person may appear for multiple queries.
5. **Record only public contact**: the LinkedIn profile URL itself. Do not infer or scrape emails/phones from snippets.

## Example Output Structure (JSON)

```json
[
  {
    "first_name": "Laurel",
    "last_name": "Montoya",
    "occupation": "Independent Consultant (Arbonne)",
    "city": "Fresno",
    "source_url": "https://www.linkedin.com/in/laurel-montoya-88784330",
    "evidence_snippet": "Independent Consultant at Arbonne International · Location: Fresno",
    "public_contact": "LinkedIn profile"
  }
]
```

## Hard cap and delivery rule
Treat the `web_search` per-turn limit (normally 50 calls) as a hard ceiling, not a target. Allocate a small discovery matrix (normally 5–10 calls), dedupe URLs, and stop before a second wave. If the cap fires, preserve already-discovered URLs and return the partial evidence-backed candidate set; do not spend the turn explaining the blocker instead of delivering candidates. Put the blocker in a short issues note after the list.

For LinkedIn, direct profile fetching is optional. If direct fetch returns an auth wall, HTTP 999, a challenge, or a timeout, do not retry repeatedly. Use the indexed public snippet only when it independently contains the exact full name, explicit professional role, and exact target city. Label such records `search-snippet only`, keep contact fields null, and do not call them direct-page verified.

## Known Limitations & Pitfalls

| Issue | Mitigation |
|-------|------------|
| DuckDuckGo timeout (~10% of calls) | Retry once; batch independent queries in parallel. |
| Wikipedia / tourism noise for broad queries | Always use `site:linkedin.com/in` + quoted city + quoted role. Never search bare "Fresno health coach". |
| Snippet truncation (headline cut off) | Accept partial headline; occupation field may be incomplete. Flag for enrichment later. |
| Same person under multiple roles | Dedupe by `source_url` (profile URL is stable). |
| Profile may be stale (person moved) | Treat `city` as "last known location from public snippet". Verify before outreach. |
| `web_search` per-turn limit (50 calls) | Treat as a hard ceiling; use a bounded discovery matrix and deliver partial results at the cap. |
| Direct LinkedIn fetch returns an auth wall or challenge | Do not retry repeatedly; use a qualifying indexed snippet as `search-snippet only` evidence with null contact fields. |

## Comparison with Prior Fresno Skills

- `fresno-web-disc-search-cycle` (Aug 2026) marked **LinkedIn as "JS-rendered / blocked"** and `web_search` as "Limited Utility — Wikipedia/tourism noise".
- **This skill supersedes that assessment for public profile discovery**: `site:linkedin.com/in` queries via `web_search` DO return usable person-level snippets in cron mode.
- `fresno-web-scout-patterns` lists "LinkedIn (JS-rendered)" under Blocked Sources — same correction applies.
- Use this skill **instead of** direct cURL to LinkedIn (which triggers auth walls) and **instead of** generic `web_search` without `site:` operator.

## Integration with Fresno Prospecting Pipeline

1. Run this skill's query patterns for each target city × role combination.
2. Collect candidate JSON records.
3. Cross-reference against `people_unified.people` (name + city fuzzy match) to filter known leads.
4. Insert novel records with `source='web_search_linkedin'`, `lead_score=40`, `status='suspect'`.
5. Link to `oliabo_atlanta` / `oliabo_nashville` pipelines as appropriate.

## References

- `references/sep09-2026-fresno-linkedin-discovery.md` — Session log: 14 verified profiles discovered across 6 cities using this pattern.