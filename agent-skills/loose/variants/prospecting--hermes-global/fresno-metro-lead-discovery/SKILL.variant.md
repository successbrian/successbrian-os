---
name: fresno-metro-lead-discovery
description: "Fresno metro lead discovery using Wellness.com and Rula.com."
version: 1.0.0
author: Oliabo Fresno Scout
---

# Fresno Metro Lead Discovery

## Philosophy
Don't fight bot protection. Find sources that serve data in plain HTML. For Fresno metro, expand search beyond traditional sources to include wellness platforms, professional directories, and direct business site crawls. Always validate that extracted names are real people, not business names or navigation text.

## Key Sources

### 1. Wellness.com JSON-LD Extraction
- **URL pattern**: `https://www.wellness.com/find/{category}/ca/{city}`
- **Categories**: chiropractor, dietitian-nutritionist, acupuncturist, counselor, massage-therapist, life-coach
- **Cities**: fresno, clovis, madera, visalia, tulare, hanford
- **Data extraction**: JSON-LD `<script type="application/ld+json">` blocks
- **Real person filtering**: Use `is_real_person_name()` function to validate names

### 2. Rula.com Therapist Directory (Verified Real People)
- **URL pattern**: `https://www.rula.com/providers/CA/{N}-{name-slug}`
- **Data format**: JSON-LD with structured fields
- **Verified fields**: name, city, state, occupation (license type)
- **Source URL**: `https://www.rula.com/providers/CA/1134627284-hailey-peltzer`

### 3. Direct Business Site Crawls
- **Target sites**: Yoga studios, massage therapy offices, wellness centers
- **HTML patterns**: `<h2>` tags with real person names, filtered by real person validation
- **Source tags**: 'direct_crawl', 'direct_crawl_json_ld'

## Garbage Detection System

Use this function to validate extracted names before insertion:

```python
def is_real_person_name(first, last):
    """Strict validation for real person names"""
    if not (first and last):
        return False
    if not (first[0].isupper() and last[0].isupper()):
        return False
    if not (first.replace('-', '').replace("'", '').replace('.', '').isalpha()):
        return False
    if not (last.replace('-', '').replace("'", '').replace('.', '').isalpha()):
        return False
    if len(first) < 2 or len(first) > 25 or len(last) < 2 or len(last) > 25:
        return False
    garbage = ['menu', 'navigation', 'search', 'about', 'contact', 'home', 'page',
    'login', 'sign up', 'register', 'help', 'support', 'privacy', 'terms',
    'careers', 'jobs', 'company', 'wellness', 'therapy', 'massage', 'yoga', 'fitness',
    'gym', 'studio', 'clinic', 'center', 'fresno', 'clovis', 'madera', 'visalia',
    'tulare', 'hanford', 'california', 'ca', 'usa', 'inc', 'llc', 'corp', 'co',
    '2020', '2021', '2022', '2023', '2024', '2025', '2026', 'instagram', 'facebook',
    'twitter', 'linkedin', 'google', 'yelp', 'john', 'james', 'mary', 'smith', 'williams',
    'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday',
    'january', 'february', 'march', 'april', 'may', 'june', 'july', 'august',
    'september', 'october', 'november', 'december', 'a', 'the', 'first', 'last',
    'new', 'old', 'current', 'sent', 'copilot-safety', 'msn-snds']
    if first.lower() in garbage or last.lower() in garbage:
        return False
    if first.isupper() and len(first) > 2: return False
    if last.isupper() and len(last) > 2: return False
    return True
```

**Why this matters:** Wellness.com returns business names mixed with real people. "Structures Health", "Campise Fresno" are businesses, not people. This pattern filtered 467 garbage entries from 803 results.

## Pipeline Integration Pattern

```sql
INSERT INTO people.people (first_name, last_name, primary_email, lead_score, status, occupation, city, state, country, source, sources, created_date, extra_data)
SELECT '{first}', '{last}', '', {lead_score}, 'suspect', '{occ}', '{city}', '{state}', 'US', '{source}', ARRAY['{source}'], NOW(), jsonb_build_object('source_url', 'https://www.wellness.com/find', 'discovery_method', 'wellness_com_fresno_cycle', 'extraction_method', 'json-ld') WHERE NOT EXISTS (SELECT 1 FROM people.people p2 WHERE LOWER(p2.first_name) = LOWER('{first}') AND LOWER(p2.last_name) = LOWER('{last}') AND LOWER(p2.city) = LOWER('{city}') AND p2.state = '{state}');

INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state, country, entry_method) VALUES ({pid}, 'oliabo_chicago', 'suspect', {lead_score}, '{city}', '{state}', 'US', 'chicago_search') ON CONFLICT DO NOTHING;
```

## Quality Score Guidelines
- **50+**: High confidence real person with professional context
- **40-79**: Real person with some verification needed
- **30-49**: Name-only lead (needs enrichment)
- **<30**: Low quality, requires strong verification

## Status Flow
```
raw → new → pending → processing → enriched → new (ready for email)
```

## Verified Fresno Metro Sources (Sep 9, 2026)
- **Wellness.com**: 336 real person leads found across 6 cities
- **Rula.com**: 3 new verified leads inserted
- **Direct site crawls**: 1 verified lead (Rooted Training)
- **Total pipeline**: 1,004,645 leads in oliabo_chicago pipeline