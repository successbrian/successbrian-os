---
name: fresno-nashville-search-cycle
description: "Use when NPI core is saturated for Fresno cron cycles."
version: 1.0.0
author: Oliabo Fresno Scout
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [prospecting, fresno, npi, meetup, web-discovery, cron, orphan-reconciliation]
    related_skills: [fresno-cron-execution, fresno-npi-cycle, people-unified-pipeline-patterns]
---

# Fresno Nashville Search Cycle — Verified Pattern

## Trigger
Run when NPI core taxonomies are saturated (>=99% dup) but edge taxonomies
(counselor, health educator, case manager, etc.) still yield >5% new leads.
NPI is NOT exhausted until ALL 13 edge taxonomies return <1% new across ALL 6 cities.

## When to Use
- NPI Registry API spot-checks return 0 new for core taxonomies
- Search engines blocked in cron mode (SearXNG, Google, Bing, DDG)
- Target: Fresno metro (Fresno, Clovis, Madera, Visalia, Tulare, Hanford)

## Working Sources (Ranked by Yield)

| Source | Typical Yield | Method |
|--------|--------------|--------|
| NPI edge taxonomies | ~500/cycle | NPI Registry API, 13 taxonomy descriptions |
| Meetup.com | ~300/cycle | `__NEXT_DATA__` JSON extraction |
| Blue Moon Yoga | ~4/cycle | WordPress `data-bg` filename + h3/h4 tags |
| Orphan reconciliation | Variable | Temp table + NOT EXISTS |

## NPI Edge Taxonomy Catalog (13)
```
counselor, health educator, health coach, case manager,
community health worker, marriage and family therapist,
rehabilitation counselor, athletic trainer, exercise physiologist,
massage therapist, dietitian, nutritionist
```
Query: `https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city=<city>&taxonomy_description=<tax>&limit=200&enumeration_type=NPI-1`
- NPI number: `prov.number` (top-level, NOT `basic.number`)
- Phone: `addresses[].telephone_number` where `address_purpose == 'LOCATION'`
- Name: `basic.first_name` + `basic.last_name` (ALL CAPS — title-case before insert)

## Execution Pattern

### Step 1: A2A Hub Registration
Re-register first (Scenario D guard). Check host/role before heartbeat.
Use `from` param (not `sender`), root path `/` (not `/api/rpc`).

### Step 2: Pipeline State (fast)
Query `people.pipelines` directly (has state/city columns, <1s).
Skip `people.people` COUNT — times out on 200M+ rows.

### Step 3-5: Discovery
NPI: curl + 0.3s delay. Pre-load existing NPIs/names from DB (source-filtered).
Meetup: `__NEXT_DATA__` JSON walk for `^[A-Z][a-z]+ [A-Z][a-z]+` pattern.
Blue Moon: `data-bg` filename + h3/h4 extraction, full Chrome UA.

### Step 6: Insert (critical fix)
Use separate `insert_dedup` set for insert phase — NOT the `existing_names`
set (which is polluted during discovery and causes 0 inserts).

### Step 7: Orphan Reconciliation (temp table pattern)
Do NOT use `NOT IN` against full `people.pipelines` (876K+ IDs times out).
```sql
CREATE TEMP TABLE _pipe_pids (person_id integer PRIMARY KEY);
INSERT INTO _pipe_pids SELECT person_id FROM people.pipelines WHERE pipeline = 'oliabo_nashville';
INSERT INTO people.pipelines (...)
SELECT p.id, 'oliabo_nashville', 'suspect', ...
FROM people.people p
WHERE p.state='CA' AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford')
  AND NOT EXISTS (SELECT 1 FROM _pipe_pids e WHERE e.person_id = p.id)
LIMIT 500;
```

### Step 8: Report
A2A `message/send` to altair + meghan-alpha. `agent_reports` INSERT via `memory_writer` on TCP 127.0.0.1.

## Verified Results (Aug 30, 2026)

| Source | New Leads | Notes |
|--------|-----------|-------|
| NPI edge taxonomies | 534 | 13 taxonomies x 6 cities, 3,122 checked, 79.5% dup |
| Meetup.com | 331 | 786 names checked, all 6 cities |
| Blue Moon Yoga | 4 | data-bg + h3 extraction |
| **Total new** | **869** | All inserted + pipeline linked |
| Orphans | 0 | All Fresno metro people already linked |
| Pipeline delta | 876,412 -> 877,281 (+869) | |

## Blocked Sources (Do NOT Retry)
SearXNG, Google/Bing/DDG curl, Chamber dirs (JS), Instagram API (schema error),
LinkedIn curl (JS), Craigslist (Cloudflare), Psychology Today (403),
web_extract tool (unavailable), execute_code (blocked in cron).
