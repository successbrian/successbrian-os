---
name: pipeline-maturity-signals
description: "Detect mature pipelines and filter noise for scout cycles."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [prospecting, scout-cycle, pipeline-maturity, noise-filtering, discovery-pivot]
    related_skills: [cross-city-event-promo-strategy, postgres-oliabo-inserts, lead-finding-free-sources]
triggers:
  - "pipeline mature"
  - "NPI exhausted"
  - "discovery blocked"
  - "supplementary sources failed"
  - "pivot to enrichment"
---

# Pipeline Maturity Signals

Use when a scout cycle runs against a mature pipeline and needs to detect exhaustion, avoid inserting garbage, and decide when to pivot from discovery to enrichment.

## Maturity Detection Signals

### Signal 1: NPI High Duplicate Rate

When the NPI Registry API returns results but **most providers are already in the pipeline**, the wellness/healthcare taxonomy set for that city is mature.

**Check pattern:**
```python
npi_results = npi_query(city, taxonomy)
duplicates = [p for p in npi_results if is_duplicate(p.first, p.last, city)]
dup_rate = len(duplicates) / len(npi_results) if npi_results else 0
if dup_rate >= 0.90:
    print(f"NPI mature for {city}/{taxonomy} ({dup_rate:.0%} duplicate)")
```

**Thresholds:**
- `dup_rate >= 95%` → Exhausted. Stop NPI for this city+taxonomy.
- `dup_rate 70-94%` → Mature but not exhausted. Continue with reduced frequency.
- `dup_rate < 70%` → Fresh territory. Full discovery recommended.

**Action:** Do not keep retrying with different skip values — if skip=0 returns 95% duplicates, skip=200 will too.

### Signal 2: Supplementary Source Noise Spike

When web search (SearXNG, Bing RSS, directory scraping) starts returning **business headings instead of person names**, the easy-discovery phase is over.

**Noise indicators:**
- Title = business name ("Best Therapy", "Fresno State", "Shop All")
- Name parts = role words ("Therapy", "Studio", "Center", "Catalogs", "Trainer")
- ALL CAPS single-word first names or nonsense combinations

**Action:** Switch from discovery to enrichment. The pipeline has enough names — find emails/phones for existing leads instead of finding new names.

### Signal 3: Source Yield Collapse

When your highest-yield source drops below a threshold across multiple queries:

| Source | Healthy Yield | Mature Signal |
|--------|--------------|---------------|
| NPI Registry | 5-20% new per query | <2% new for 3+ consecutive queries |
| SearXNG → site visit | 1-5 new per 10 queries | 0 new for 5+ consecutive queries |
| Bing RSS | 1-3 new per query | 0 new for 3+ consecutive queries |

**Action:** When 2+ sources show mature signals simultaneously, pivot to enrichment.

## Pivot Decision Matrix

| Condition | Action |
|-----------|--------|
| NPI returns ≥95% duplicates for all 6 cities × all taxonomies | Stop NPI discovery for that metro |
| SearXNG/Bing returns >50% non-person names | Stop web discovery |
| Pipeline CA total > 20,000 with stable counts | Mature — pivot to enrichment |
| 2+ sources show mature signals simultaneously | Pivot to enrichment |
| Same-day competitor in target city | Block cross-promo, focus on local pipeline only |
| NPI returns 70-94% duplicates but web still yields new leads | Continue hybrid NPI + web; do not pivot yet |

## Verified Session Result (Aug 12, 2026)

Atlanta scout running Fresno metro discovery:
- NPI: 18 taxonomies × 6 cities → high duplicate rate, but 66 new inserts still flowed
- SearXNG: 10 queries → 14 new leads from blog/business pages
- Bing RSS: 0 new leads
- **Verdict**: Pipeline mature but NOT exhausted. Continue hybrid NPI + SearXNG.

## Garbage Prevention During Mature Pipeline Phase

When the pipeline is mature, the remaining "new" leads from web search are more likely to be noise. Apply stricter validation:

```python
NOISE_LAST_NAMES = {
    "tips", "services", "studio", "center", "clinic", "wellness", "fitness",
    "health", "nutrition", "massage", "chiropractic", "yoga", "gym", "store",
    "shop", "products", "reviews", "contact", "about", "home", "catalogs",
    "trainer", "therapy", "state", "logo", "thread", "salvatrucha"
}
NOISE_FIRST_NAMES = {
    "helpful", "welcome", "contact", "about", "home", "find", "shop",
    "best", "fresno", "metropolitan"
}

def is_person_name(first_name, last_name):
    fn = first_name.lower()
    ln = last_name.lower()
    if fn in NOISE_FIRST_NAMES or ln in NOISE_LAST_NAMES:
        return False
    if len(first_name) < 2 or len(last_name) < 2:
        return False
    return True
```

## Enrichment Pivot

When discovery is exhausted across all sources:

1. **Batch extract names** from existing pipeline: `SELECT first_name, last_name, city FROM people.people WHERE source = 'atlanta_search' AND email IS NULL LIMIT 100`
2. **Search each name + city** on Bing: `"First Last" city email`
3. **Cross-reference phone numbers** — many people list the same phone/email on multiple sites
4. **Update the table** when you find contact info
5. **Run social vetting** (holehe/maigret) on discovered emails

See `lead-finding-free-sources` skill for phone-to-email enrichment techniques.
