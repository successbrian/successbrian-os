---
name: lead-pipeline-health
description: "Detect pipeline saturation and source skew for event leads."
version: 1.0.0
author: Oliabo Atlanta Scout
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Prospecting, Pipeline-Health, Source-Diversification]
    related_skills: [lead-finding-free-sources, people-unified]
---

# Lead Pipeline Health

## Why This Exists

A pipeline can look healthy by count while being useless for outreach. The `oliabo_atlanta` Fresno metro pipeline hit 8,035 leads in early cycles, and has grown to **21,453 leads** as of Aug 11, 2026 — dominated by NPI Registry healthcare providers, with severe occupation skew and only **16% email coverage** (3,428/21,453). Count alone is a vanity metric.

This skill teaches you to **audit pipeline composition**, **detect saturation**, and **diversify sources** before the pipeline becomes a dead end.

---

## The Saturation Detection Pattern

When a discovery source stops yielding new leads, it may be because the source is exhausted OR because every result already exists in your database. Distinguish the two with this query pattern:

```sql
-- Quick saturation check by source
SELECT 
  source,
  COUNT(*) FILTER (WHERE status = 'new') as new_leads,
  COUNT(*) FILTER (WHERE status = 'pending') as pending_enrichment,
  COUNT(*) FILTER (WHERE status = 'enriched') as enriched,
  COUNT(*) as total
FROM lead_scraper.oliabo_leads
WHERE LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
GROUP BY source
ORDER BY total DESC;
```

**Saturation signal:** One source accounts for >80% of a metro pipeline AND new-discovery inserts drop to 0 while skipped-duplicates remain high.

---

## Demographic Skew Detection

A healthy event pipeline has MIX. Check occupation diversity:

```sql
-- Top 10 occupations in a metro pipeline
SELECT occupation, COUNT(*) as cnt
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_atlanta'
  AND LOWER(p.city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
GROUP BY occupation
ORDER BY cnt DESC
LIMIT 10;
```

**Skew signal:** Top 3 occupations account for >60% of leads, and those occupations are NOT your target demographic.

---

## The NPI Trap

NPI Registry is high-yield for **healthcare provider names and phones**, but:

- **Zero emails** returned
- **Demographic skew**: physicians, nurses, dentists — not MLM consultants or fitness coaches
- **Saturation speed**: A metro area of 6 cities × 15 taxonomies yields ~7,300+ providers. Inserted once, subsequent cycles find 0 new records (verified Aug 11, 2026: 7,302 existing names deduped, 0 new inserts)
- **Phone-only outreach required**: These leads need phone-based campaigns, not email

**When to use NPI:** As a BASE layer for local provider awareness, not as your primary event-targeting source.

**When to STOP using NPI:** When a single cycle produces `new_inserts = 0` and `skipped_duplicates > 1,000`. At that point the source is fully exhausted for that geography. Pivot to enrichment of existing leads rather than hunting new ones.

---

## Source Diversification Matrix

For a health/wellness event, balance your pipeline across these source types:

| Source Type | Target Demographic | Email Yield | Phone Yield | Saturation Speed |
|-------------|-------------------|-------------|-------------|------------------|
| NPI Registry | Healthcare providers | 0% | 100% | Fast (1-2 cycles) |
| Church staff dirs | Community leaders, wellness-minded | 80%+ | Low | Slow |
| Local business dirs | Gym/yoga studio owners | 40% | 60% | Medium |
| Meetup organizers | Event hosts, active networkers | 60% | Low | Slow |
| Craigslist resumes | Job seekers, side-hustle curious | 20% | Low | Medium |
| Obituary survivors | Names only (needs enrichment) | 0% | 0% | Slow |
| MLM consultant blogs | Active network marketers | 70% | Medium | Slow |

**Rule of thumb:** No single source should exceed 50% of your active pipeline. If NPI is 90%, you have a saturation problem.

---

## The Pivot Decision Tree

```
Discovery cycle completes:
  ├─ new_inserts > 0 AND skipped < 100
  │   └─ Continue same source next cycle
  │
  ├─ new_inserts > 0 AND skipped > 500
  │   └─ Source saturating. Reduce weight, add 1-2 new source types
  │
  ├─ new_inserts = 0 AND skipped > 1,000
  │   └─ Source EXHAUSTED for this geography. Full pivot required.
  │
  └─ new_inserts = 0 AND skipped = 0
      └─ Source broken or blocked. Debug before retrying.
```

---

## Enrichment-First Recovery

When discovery stalls, pivot to **enriching existing leads** rather than hunting new ones:

1. **Phone-to-email enrichment**: Take phone-only NPI leads, search `"First Last" city email` via available search
2. **Social profile discovery**: Check Instagram/LinkedIn for existing leads using name + occupation
3. **Cross-reference with other DBs**: Check `leads_db`, `ecosystem_central`, `event_intel` for the same people with richer data
4. **Duplicate merging**: Same person across sources? Merge into one record with the best contact info

---

## Cron-Mode Reliability Ranking

In autonomous/cron mode (no browser, no user interaction), source reliability varies:

| Source | Reliability | Why |
|--------|-------------|-----|
| NPI Registry API | HIGH | JSON API, no auth, stable |
| Meetup `__NEXT_DATA__` | MEDIUM | JSON embedded in HTML, parsing fragile |
| Church staff dirs | HIGH | Static HTML, simple regex |
| Bing RSS | MEDIUM | Works but returns generic/non-local results |
| DuckDuckGo | LOW | Timeouts common in cron mode |
| Craigslist | MEDIUM | HTML available but noisy |
| YellowPages/Cloudflare | LOW | JS challenge / bot protection |
| Chamber directories | LOW | Mostly JS-rendered |

**Rule:** If a source requires browser interaction or consistently times out in cron mode, deprioritize it in favor of API-based or static-HTML sources.

---

## Pipeline Health Checklist

Before declaring a cycle "complete," verify:

- [ ] **Source diversity**: No single source >50% of pipeline
- [ ] **Email coverage**: At least 10-15% of leads have usable personal emails
- [ ] **Demographic match**: Top occupations align with event audience
- [ ] **Geographic accuracy**: All leads in target metro/radius
- [ ] **No duplicates**: `ON CONFLICT DO NOTHING` or pre-check dedup active
- [ ] **Freshness**: `created_date` or `discovered_at` shows recent activity

If any check fails, the pipeline is not ready for outreach.

---

## Pitfalls

### Pitfall 1: Count Without Composition
8,000 leads sounds great until you realize they're all physicians with no emails. Always query occupation and source breakdown, not just COUNT(*).

### Pitfall 2: The NPI Black Hole
NPI yields names fast, then stops. If you run NPI 5 cycles in a row without diversifying, you've wasted 5 cycles. Detect saturation after cycle 2 at the latest.

### Pitfall 3: Email Column Pollution
In `ecosystem_central.lead_scraper.oliabo_leads`, the `email` field often contains phone numbers, institutional addresses, or scraper artifacts. Filter with:
```sql
WHERE email IS NOT NULL 
  AND email != '' 
  AND email ~ '@[a-zA-Z0-9]' 
  AND email NOT LIKE '%duckduckgo%'
  AND email NOT LIKE '%@2x%'
  AND email NOT LIKE '%chamber%'
  AND email NOT LIKE '%garnethealth%'
```

### Pitfall 4: Cron-Mode Search Engine Unreliability
DuckDuckGo and SearXNG time out frequently in cron mode. Bing RSS works but returns non-local results. Do not rely on search engines as primary discovery in autonomous cycles.

### Pitfall 5: Meetup JSON Parsing Fragility
Meetup's `__NEXT_DATA__` contains `__APOLLO_STATE__` with Event/Group/Member objects, but the structure varies by page type. Always inspect the actual JSON keys before writing extraction code. Event pages, group pages, and search pages have different Apollo schemas.

### Pitfall 6: Business Entity Without Person Name
Local business directories, review sites, and BBB profiles often yield business-level contact data (company name, generic email like `help_center@...`, phone, address) without surfacing the owner's real name. **Do not insert these into `people_unified.people`** — the schema requires a real person (`first_name` + `last_name`). If you cannot extract a named individual, store the business record in a separate business-prospecting table or notes file, not in the people pipeline.

**Verified example (Aug 11, 2026):** The Fitness Lounge LLC (Fresno) yielded `help_center@thefitnesslounge.us`, phone `(559) 290-4979`, and address 700 Van Ness Ave Suite 002, Fresno CA 93721. No owner name was extractable from accessible HTML. Blue Moon Yoga and Perfect Balance Yoga similarly returned business contact shells with no person-level identifier.

---

## References

- `references/npi-saturation-fresno-2026.md` — Full analysis of how the Fresno NPI pipeline saturated
- `references/meetup-apollo-extraction.md` — Working pattern for Meetup organizer/RSVP extraction
- `references/pipeline-diversity-queries.md` — SQL snippets for source and occupation diversity analysis
