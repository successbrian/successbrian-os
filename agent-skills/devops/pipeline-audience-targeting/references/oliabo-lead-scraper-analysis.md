# Oliabo Lead Scraper Analysis (lead_scraper.oliabo_leads)

## Overview

**Table:** `lead_scraper.oliabo_leads` (people_unified)
**Rows:** 324,514
**Size:** ~146 GB (part of 146 GB people schema)

## Coverage

| Field | Count | Coverage | Notes |
|-------|-------|----------|-------|
| Total | 324,514 | 100% | |
| Phone | 323,339 | **99.6%** | Primary contact channel |
| City | 324,514 | 100% | |
| State | 324,509 | 100% | 10 distinct states |
| Email | 1,873 | **0.6%** | Extremely low |
| Source | 66 distinct | | 66 scraping sources |

## Schema

```sql
id                  integer PRIMARY KEY
full_name           text
email               text
phone               text
city                text
state               text
status              text
discovered_at       timestamp with time zone
source              text
source_url          text
notes               text
last_processed_by   text
```

## Key Insights

1. **Phone-first dataset** — 99.6% phone coverage means SMS/voice outreach is primary channel
2. **Email nearly absent** — Only 1,873 emails (0.6%) — email campaigns will miss 99.4%
3. **Geographic concentration** — 10 states, 66 sources — enables geo-targeted campaigns
4. **Not yet in people.pipelines** — These are raw scraped leads, not yet pipeline members
5. **Source diversity** — 66 sources suggests broad web scraping (social, directories, public records)

## Import Strategy for TrafficStreemz

```sql
-- Batched import (don't load all 324K at once)
-- Normalize phones to E.164 format
-- Dedupe by phone (primary key)
-- Score: Oliabo=100, MLM=80, Systems=40, GotBackup=30, Crypto=20
-- Channel: SMS/voice first, email last
```

## Phone Normalization

```python
import phonenumbers

def normalize_phone(phone: str) -> str:
    """Convert to E.164 format: +1XXXXXXXXXX"""
    try:
        parsed = phonenumbers.parse(phone, "US")
        if phonenumbers.is_valid_number(parsed):
            return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
    except:
        pass
    return phone  # Return original if parse fails
```

## Scoring for TrafficStreemz

| Signal | Oliabo | GotBackup | Systems | Crypto | MLM |
|--------|--------|-----------|---------|--------|-----|
| In lead_scraper.oliabo_leads | +100 | +30 | +40 | +20 | +80 |
| Has phone (E.164) | +5 | +5 | +5 | 0 | +5 |
| State in top 3 | +5 | +5 | +5 | +5 | +5 |

## Outreach Sequence

1. **SMS** — Day 1: "Interested in health + income? 90-day free trial..."
2. **Ringless voicemail** — Day 2: Pre-recorded compliant message
3. **SMS follow-up** — Day 4: "Still have questions? Reply YES for info"
3. **Live call** — Day 7: For responses
4. **Email** — Only for the 1,873 with emails