# Vera Scraper Rewiring — ecosystem_central → people_unified

Three Vera-era enrichment scrapers were rewired on Jun 13, 2026 to read/write people_unified directly.

## Overview

| Scraper | Source | Old Target | New Target | Key Data |
|---|---|---|---|---|
| spokeo_scraper.py | Spokeo.com (curl, JSON-LD) | oliabo_leads.msv_data | people.people.extra_data, people.personal_connections | Addresses, relatives |
| npi_scraper.py | CMS NPI Registry (gov API) | oliabo_leads.msv_data + phone | people.people.extra_data, people.phones | Phones, NPI numbers |
| pt_scraper.py | Psychology Today (curl, JSON-LD) | oliabo_leads.msv_data + phone | people.people.extra_data, people.phones | Phone numbers |

## Rewiring Pattern

### 1. DB Connection
Before: DB_HOST/DB_USER/DB_PASS to ecosystem_central as memory_writer
After: DB_DSN = "host=/var/run/postgresql dbname=people_unified user=successbrian"

### 2. psql Helper
Remove PGPASSWORD env, switch to Unix socket. Remove db parameter.

### 3. Claim Query Changes
- lead_scraper.oliabo_leads → people.people
- status = 'new' → msv_date IS NULL
- full_name regex → split into first_name + last_name regex
- location_city/location_state → city/state
- UPDATE SET status = 'processing' → SET msv_date = NOW()

### 4. Write Query Changes
- msv_status/msv_error/msv_data → extra_data (jsonb) with source prefix
- phone column → people.phones table
- msv_relatives → people.personal_connections with connected_name
- Set msv_result for summary status

### 5. F-string Curly Braces
When embedding JSON in f-strings for postgres jsonb:
- '{}'::jsonb gives SyntaxError
- Use '{{}}'::jsonb (python renders as '{}')
- JSON content: {{"key": "value"}} renders as {"key": "value"}
