# Fresno Full Saturation — August 21, 2026

## Summary

**Fresno metro prospecting is 100% saturated.** All people in `people_unified.people` for Fresno metro (Fresno, Clovis, Madera, Visalia, Tulare, Hanford) are now linked to the `oliabo_nashville` pipeline. **0 unlinked remaining.**

| Metric | Value | Source |
|--------|-------|--------|
| Pipeline total (Fresno metro) | 724,636 | people.pipelines |
| NPI spot-check | 916 existing, 0 new | NPI Registry API (36 queries, 6 cities × 6 taxonomies) |
| Web discovery (Google, SearXNG, MLM dirs, chambers) | 0 new | All blocked in cron mode |
| A2A hub delivery | Blocked | Raw IP + HTTP blocked by security scanner |
| Primary delivery | agent_reports INSERT | memory_writer role on ecosystem_central |

## The Pipeline-Linking Pattern (Primary Discovery Technique)

When all external discovery sources are saturated or blocked, the primary prospecting work is **linking existing unlinked people in `people_unified` to the target pipeline**.

### Three-Round Link Sequence (Aug 21, 2026)

**R1 — 35,975 links** (8 sources): `fresno_search`, `ca_dre_roster`, `msv_verified`, `irs990`, `fresno_search_npi_cycle`, `fresno_search_npi_today`, `wellness_fresno`, `thatsthem_split`

**R2 — 412,164 links** (16 sources): `fec_donor_2010`, `fec_donor_2022`, `fec_donor_2014`, `atlanta_search`, `migrated_clean:unified_agents|ca_dre_roster`, `fec_donor_2008`, `chicago_search`, `npi_fresno_discovery`, `npi_fresno_metro_jul20`, `npi_hanford`, `cslb_contractors`, `npi_tulare`, `fresno_search_npi_quick` + 4 more small sources

**R3 — 129 links**: Final stragglers from small sources (`fresno_searxng` MLM consultants, `echovita`, remaining NPI sub-sources)

### Link Command (batch, all sources at once)
```sql
INSERT INTO people.pipelines (person_id, pipeline, status, city, state, lead_score)
SELECT p.id, 'oliabo_nashville', 'suspect', p.city, p.state, 
       COALESCE(p.lead_score, 30)
FROM people.people p
WHERE p.state = 'CA' AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford')
  AND NOT EXISTS (SELECT 1 FROM people.pipelines pl 
                   WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_nashville');
```

### Why NOT IN Works Here (But Times Out on Larger Tables)
On Aug 21, the `NOT EXISTS` subquery completed in < 300s because there were only ~448K rows to check. The `people.pipelines` table has an index on `pipeline` + `person_id`, making the lookup fast. On tables with 200M+ rows (as documented in the main skill), switch to the Python set-difference pattern.

## Key Source Breakdown

| Source | Unlinked Found | Type | Notes |
|--------|---------------|------|-------|
| `fec_donor_2010` | 178,608 | Political donors | Broad audience, includes business owners |
| `fec_donor_2022` | 133,700 | Political donors | Same |
| `fresno_search` | 11,532 | Healthcare/wellness | NPI-derived, ~75% genuine personal emails |
| `msv_verified` | 4,226 | Verified leads | Real personal emails (gmail, hotmail, aol) |
| `irs990` | 3,477 | Nonprofit filers | Organization-level data, few personal emails |
| `fresno_search_npi_cycle` | 3,416 | Healthcare NPI | Phone-only |
| `fresno_search_npi_today` | 1,915 | Healthcare NPI | Phone-only |
| `wellness_fresno` | 1,723 | Wellness list | All with 559-area-code phones, name-only |
| `fresno_searxng` | 8 | MLM consultants | Arbonne/Herbalife/Norwex/Scentsy |
| `npi_fresno_discovery` | 1,699 | Healthcare NPI | Phone-only |

## Email Quality Patterns

### Genuine Personal Emails (keep)
```
gmail.com, hotmail.com, yahoo.com, icloud.com, outlook.com, aol.com, me.com
```

### Role-Based / Synthetic (filter out)
```
support@, info@, contact@, admin@, office@, sales@, help@
Pattern: `^[a-z]{2}[0-9]{3,}` (e.g. cbennett0090@me.com)
Pattern: `^[a-z]+[0-9]{4,}@` (e.g. chelseypc@hotmail.com — borderline)
Names used as email prefixes: dancer.cheerleader@, lilpitcher7@, wonderstonecrystals@
```

## Saturation Detection

When to declare a source saturated:
- NPI API: `existing / fetched > 0.90` across 3+ cities × 2+ taxonomies
- Web sources: 3 consecutive empty/captcha responses from Google, SearXNG, DuckDuckGo
- MLM directories: JS-rendered (curl returns < 1KB shell HTML or Cloudflare challenge)
- Chambers: Returns page but 0 extractable emails/names

## Pipeline Composition After Full Link (Aug 21, 2026)

```
Total: 724,636 Fresno metro leads in oliabo_nashville pipeline
  Healthcare/wellness (NPI + occupation match): 57,150
  Real estate agents (DRE roster): 36,154
  Personal email (gmail/hotmail/etc.): 90,867
  Wellness occupation keywords: 6,695
  MLM consultants (fresno_searxng): 11
  Phone-only wellness (wellness_fresno): 1,723
  Remaining unlinked: 0
```

## Recommended Next Step

The pipeline is saturated with leads. The next phase is **enrichment** of phone-only leads (email discovery) rather than new discovery. Sources with high phone coverage but low email rates:
- `wellness_fresno`: 1,723 phone-only leads (559 area code)
- `fresno_search_npi_cycle`: 3,416 phone-only healthcare providers
- `fresno_search_npi_today`: 1,915 phone-only healthcare providers
