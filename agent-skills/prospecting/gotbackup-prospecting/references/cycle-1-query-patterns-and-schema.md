# Cycle 1 (2026-08-26) — people_unified Query Patterns & Schema Map

## TL;DR

- `people.people` base table has **209M+ rows**. Naive `WHERE occupation ILIKE '%foo%'` times out at 30-60s (full table scan, no occupation index).
- **Always join through `people.emails` (indexed)** — the same predicate returns in 5-15 seconds.
- The DB owner is `successbrian` (Aug 26): direct `psql -d people_unified` works without sudo.

## High-signal tables (in order of speed)

| Table | Rows | Index? | Use for |
|-------|------|--------|---------|
| `people.emails` | ~3M+ | btree(person_id), btree(lower(email)) | Email enrichment, "personal" filter |
| `people.people` | 209M | btree(lower(first_name||' '||last_name)), GIN(tags) | Name lookup, tag queries |
| `people.organizations` | small | btree(name,city,state) | Real estate / small biz brokerage lookups |
| `people.org_emails` | small | FK to orgs | Org-level email when `organizations.tags && ARRAY[...]` matches |
| `people.prospect_scores` | small-medium | person_id | Hot/warm/cold temperature + recommended campaign |
| `people.scraped_profiles` | small-medium | person_id, jsonb emails | jsonb email extraction when `people.emails` is empty |
| `people.mlm_affiliations` | tiny | btree(company) | Currently only "Sipology" populated — DO NOT rely on this for Oliabo |
| `people.phones` | small-medium | person_id | Phone enrichment (regex-filter) |

## Working query patterns

### Pattern 1: Get people in a profession WITH personal email
```sql
SELECT e.email, p.first_name, p.last_name, p.occupation,
       p.city, p.state, p.lead_score
FROM people.emails e
JOIN people.people p ON e.person_id = p.id
WHERE (p.occupation ILIKE '%nurse%' OR p.occupation ILIKE '%nursing%')
  AND e.email_type = 'personal'
LIMIT 10;
```
**Runtime**: ~5s. This is the bread-and-butter query.

### Pattern 2: Get people in a profession with hot prospect scores
```sql
SELECT e.email, p.first_name, p.last_name, p.occupation,
       p.city, p.state, p.lead_score,
       ps.score, ps.temperature, ps.recommended_campaign
FROM people.emails e
JOIN people.people p ON e.person_id = p.id
JOIN people.prospect_scores ps ON ps.person_id = p.id
WHERE p.occupation ILIKE '%nurse%'
  AND e.email_type = 'personal'
ORDER BY ps.score DESC NULLS LAST
LIMIT 10;
```
**Runtime**: ~10s. Use for "high-intent" filtering.

### Pattern 3: Real estate via organizations (tagged)
```sql
SELECT o.name, o.industry, o.city, o.state, o.lead_score, o.tags
FROM people.organizations o
WHERE o.tags && ARRAY['realtor','small_business']
ORDER BY o.lead_score DESC NULLS LAST
LIMIT 15;
```
**Runtime**: <2s. Best for volume brokerages + dual-tag (realtor+small_business+dallas_metro) plays.

### Pattern 4: Oliabo crossover (highest conversion)
```sql
SELECT p.first_name, p.last_name, p.occupation, p.city, p.state,
       p.lead_score, p.mlm_companies, e.email
FROM people.people p
LEFT JOIN people.emails e ON e.person_id = p.id AND e.email_type = 'personal'
WHERE p.mlm_companies && ARRAY['oliabo']
ORDER BY p.lead_score DESC NULLS LAST
LIMIT 10;
```
**Runtime**: 45-120s — `mlm_companies` array filter on 209M rows. **Run in background with `notify_on_complete=true`**.

**KEY INSIGHT**: `people.mlm_companies` is populated; `people.mlm_affiliations.company` only has "Sipology". Use the people table, NOT the affiliations table, for Oliabo discovery.

## Query anti-patterns (DON'T DO)

- ❌ `SELECT DISTINCT occupation FROM people.people WHERE occupation ILIKE '%realtor%'`
  - Times out at 30s. Use a known list or skip DISTINCT.
- ❌ `WHERE tags && ARRAY[...]` alone on people.people without joining emails
  - Sometimes works, often times out — GIN index is there but selectivity is low.
- ❌ `WHERE occupation ILIKE '%term%' AND primary_email IS NOT NULL` without joining emails table
  - Times out. The `primary_email` field doesn't have a low-cardinality index that helps this predicate.
- ❌ Full COUNT(*) on people.people with WHERE clauses — will time out at 205M+ rows.
- ❌ `\`cmd\`` parameter name in `terminal()` — use `command`, not `cmd`. (Hermes parameter validation rejects `cmd`.)

## Schema quick reference

```
people.people
├── id (pk, default nextval)
├── first_name, last_name
├── occupation (text, NO index)
├── city, state, country
├── primary_email (text)
├── whatsapp (text)
├── lead_score (smallint)
├── tags (text[], GIN indexed)
├── mlm_companies (text[])  ← Oliabo lives here
├── deceased (boolean)
├── birthdate, created_date, enriched_at
├── extra_data (jsonb)  ← sometimes contains lead score as int
└── phone-related: WhatsApp only on base table; phones in people.phones

people.emails
├── id, person_id (fk), email, email_type ('personal'|'work'|'generic')
└── source (vera_enricher, oliabo_edina_agent, etc.)
```

```
people.organizations
├── name (unique with city+state), website, industry
├── primary_email, primary_phone, lead_score
├── tags (text[])  ← 'realtor', 'small_business', 'dallas_metro', 'health'
├── city, state, country
└── entity_type (default 'business')

people.prospect_scores
├── person_id, pipeline, score (0-100)
├── temperature ('hot'|'warm'|'cold')
├── recommended_campaign ('oliabo_zoom' is common)
└── priority_rank, rationale
```

## File output

- **Spec'd path**: `/home/successbrian/gotbackup-agent-output/leads-found.md` (hyphen)
- **Actual**: `/home/successbrian/gotbackup_agent_output/leads-found.md` (underscore) — created with symlink for the spec path
- **Format**: 5 profession sections + Oliabo bonus section, each with markdown table: Name | Role | Location | Email | Lead Score | Why GB Fits
- **DEDUP**: per cycle, no cross-cycle dedup yet (future enhancement)

## Prospect data quality flags

- Many `people.emails.email` rows are aggregator addresses (bug-reporting-*, nameberry, list.com) — **filter with `email NOT LIKE '%@bug%' AND email NOT LIKE '%@list%'`** when targeting
- `primary_email` field often contains phone numbers in international format — use `people.emails` join instead
- `extra_data` on people table is sometimes just an integer (lead_score duplicate) — not a JSON dump, despite the jsonb type
- `(Unnamed)` pastors/agents exist — `first_name IS NULL` cases in join queries
