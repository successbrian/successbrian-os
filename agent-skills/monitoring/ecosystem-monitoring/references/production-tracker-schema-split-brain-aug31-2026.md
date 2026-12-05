# Production Tracker Schema Split-Brain (Aug 31, 2026)

## The Bug

`collect_oliabo_leads()` in `production_tracker.py` queries `lead_scraper.oliabo_leads` (old DB, stale). The production table is `ecosystem_central.lead_scraper.oliabo_leads` (1M+ rows, active).

## Impact

All oliabo_leads alerts fire FALSE ZEROS:
- `leads_produced_hour: 0` (actual: 185/hr)
- `leads_with_email_hour: 0` (unknown actual)

## Verified Production State

```bash
# Canonical oliabo_leads (ecosystem_central) — active
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U postgres -d ecosystem_central \
  -c "SELECT count(*) AS total, max(created_at) AS latest FROM lead_scraper.oliabo_leads;"
# Result: 1,043,837 total | latest: 2026-08-31 13:15:16

# Stale oliabo_leads (lead_scraper) — DO NOT USE for metrics
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U postgres -d lead_scraper \
  -c "SELECT count(*) AS total, max(created_at) AS latest FROM oliabo_leads;"
# Result: 17,755 total | latest: 2026-08-30 08:08:48

# New leads this hour — use ecosystem_central
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U postgres -d ecosystem_central \
  -c "SELECT count(*) FROM lead_scraper.oliabo_leads WHERE created_at >= '2026-08-31 13:00:00';"
# Result: 34 (one partial hour)
```

## The Fix

In `production_tracker.py`, `collect_oliabo_leads()` line ~103:

```python
# WRONG (current):
ch.execute("""
    SELECT count(*) FROM oliabo_leads
    WHERE created_at > NOW() - INTERVAL '1 hour'
""")

# RIGHT (fix needed):
ch.execute("""
    SELECT count(*) FROM lead_scraper.oliabo_leads
    WHERE created_at > NOW() - INTERVAL '1 hour'
""")
# Or switch conn_lead → conn_ecosystem and use 3-part name:
# ecosystem_central.lead_scraper.oliabo_leads
```

The function already accepts `conn_ecosystem` as an argument — it just doesn't use it for this query.

## Other Schema Split-Brains to Watch

| Old/Wrong | New/Correct |
|-----------|-------------|
| `lead_scraper.oliabo_leads` (17K) | `ecosystem_central.lead_scraper.oliabo_leads` (1M) |
| `public.deal_pipeline` (different schema) | `ecosystem_central.public.deal_pipeline` |
| Query from `conn_lead` (lead_scraper DB) | Query from `conn_ecosystem` for cross-DB tables |

## Alert Triage Pattern

When an alert fires, verify against live DB before escalating:
1. Check which DB the script actually queries (lead_scraper vs ecosystem_central)
2. Run the same query against ecosystem_central to get the real number
3. If real value >> script value → false positive, log the schema mismatch
4. Only escalate if real value also breaches threshold
