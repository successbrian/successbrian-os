# Web Discovery Techniques for Wellness Leads
## Learned During Autonomous Session (Aug 27, 2026)

When primary discovery sources (NPI API, directories) are saturated, these web discovery techniques can yield fresh leads:

### Meetup.com Wellness Groups
**URL:** `https://www.meetup.com/find/?location=us--ca--fresno&source=EVENTS&keywords=wellness`
**Headers Required:** Full Chrome UA string + Accept/Language
**Data Source:** `__NEXT_DATA__` → `__APOLLO_STATE__` → `Member:*` objects
**Filtering:** Exclude business names, single words, placeholders
**Yield:** 10-15 leads/search (e.g., Joy Lang, Dawn Everhart RN)

### Blue Moon Yoga Studio
**URL:** `https://bluemoonyogastudios.com/meet-the-team/`
**Headers Required:** Same as Meetup.com
**Data Sources:** 
1. `data-bg` attributes: `firstname_lastname.jpg`
2. `<h2>` tags in bio sections
3. Introductory paragraphs
**Yield:** 10-15 leads/page (e.g., Cami Gioffre, Har Dev Singh Khalsa)

### Insertion Protocol for people_unified
**Table:** `people.people`
- Use `first_name` + `last_name` (not `full_name`)
- Use `lead_score` (not `quality_score`)
- Status: `suspect` (awaiting enrichment)
- Store source in `extra_data` JSONB

**Linking:** `people.pipelines`
- `pipeline`: target pipeline (e.g., 'oliabo_atlanta')
- `entry_method`: 'web_search_discovery'
- Match by `person_id`

This technique is particularly useful when NPI API and traditional sources are exhausted but web discovery from specific sites remains productive.