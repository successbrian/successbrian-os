# Forex Podcast RSS Prospecting — Sep 5 2026 Session

## Search Terms and Yields

| Term | Personal-Owner Prospects | DNS-Resolved | Notes |
|------|-------------------------|--------------|-------|
| `forex trading` | 10 | 9 | Primary term; includes co-host duplicates |
| `fx trading` | 1 | 1 | Kimi — Japan FX Bot Lab |
| `currency trading` | 3 | 2 | Alfonso Peccatiello & Brent Donnelly; Market Makers |
| `forex strategy` | 12 | 12 | Highest-yield term; includes Cam Hawkins, Erik Williamson, Shane Satterfield, etc. |
| `forex analysis` | 1 | 1 | Hugh Meghrazi |

**Total unique prospects across all terms: 17** (with 10 newly inserted in this session after dedup against existing 2,978 forex-scout records).

## Inserted Prospects (10 new)

| First Name | Last Name | Email | Search Term |
|------------|-----------|-------|-------------|
| Kimi | Japan | hachilockiog@gmail.com | fx trading |
| Hugh | Meghrazi | hugh.meghrazi@gmail.com | forex analysis |
| Shane | Satterfield | shane@siftd.net | forex strategy |
| Cam | Hawkins | cam@52traders.com | forex strategy |
| Erik | Williamson | erik@erikrwilliamson.com | forex strategy |
| Brent | Donnelly | themacrotradingfloor@gmail.com | forex strategy |
| Alfonso | Peccatiello | themacrotradingfloor@gmail.com | currency trading |
| Enho | Kuo | enhokuo@gmail.com | forex trading |
| Vic | Noble | darko@forexmentor.com | forex trading |
| Darko | Ali | darko@forexmentor.com | forex trading |

> Note: Vic Noble and Darko Ali share `darko@forexmentor.com` as co-hosts of the same podcast. The `ON CONFLICT DO NOTHING` email insert handled this correctly (different person_id, no conflict).

## Source Status

- **Reddit r/Forex**: ❌ BLOCKED (Cloudflare JS challenge / 403 network policy) — confirmed unchanged
- **Twitter/X**: ❌ BLOCKED (401 login wall) — confirmed unchanged  
- **YouTube (web)**: ❌ BLOCKED (HTML structure changed Aug 28) — confirmed unchanged
- **YouTube Data API v3**: ❌ QUOTA EXHAUSTED — confirmed unchanged
- **Apple Podcasts RSS `<itunes:owner>`**: ✅ PRODUCTIVE — 5 search terms → 17 unique personal-owner emails, 10 net-new after DB dedup

## Working Directory Compliance

All `podcast_email_scout.py` invocations executed from:
`/home/successbrian/.hermes/profiles/altair/skills/ai-prospecting/scripts/`
per the critical working directory requirement documented in `ai-prospecting` SKILL.md.

## DB Totals After This Run

- `people.people` with `source='forex-scout'`: 2,988 rows (was 2,978 before: +10)
- `people.emails` with `source='forex-scout'`: 3,072 rows (was 3,062 before: +10 new emails; 0 duplicate-email conflicts due to ON CONFLICT DO NOTHING)

## Workflow Verified

The exact 3-call insertion pattern requested by the user executed successfully:

```bash
# 1. Insert person
psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES ('Fn','Ln','forex-scout',ARRAY['forex'],'new');"

# 2. Read back person_id
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' AND source='forex-scout' ORDER BY id DESC LIMIT 1;"

# 3. Insert email with conflict handling
psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.emails (person_id,email,source) VALUES (ID,'e','forex-scout') ON CONFLICT DO NOTHING;"
```

All 10 prospects inserted with zero errors, zero duplicate-email conflicts, and zero sequence races.