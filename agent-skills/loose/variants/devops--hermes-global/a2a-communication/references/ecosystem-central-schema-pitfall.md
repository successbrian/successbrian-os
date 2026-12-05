# Pitfall #23 — ecosystem_central schema uses location_city/location_state, NOT city/state

**Observed**: Jul 20, 2026 cycle execution

When querying the `lead_scraper.oliabo_leads` table in `ecosystem_central` database, the geographic columns are named `location_city` and `location_state`, NOT `city` and `state` as might be expected.

```python
# WRONG - returns 0 rows
query_db("ecosystem_central", "SELECT * FROM lead_scraper.oliabo_leads WHERE city = 'Fresno'")

# CORRECT - uses location_city column
query_db("ecosystem_central", "SELECT * FROM lead_scraper.oliabo_leads WHERE location_city = 'Fresno'")
```

This pitfall is particularly dangerous because it silently succeeds (returns empty result) rather than throwing an error, leading agents to believe there are no Fresno metro leads when the count should be 13,384+.

**Detection pattern**: When your Fresno metro query returns 0 but `npi_fresno_metro` exists as a source, check the actual table schema with `\\d lead_scraper.oliabo_leads` and verify column names.

**Impact**: Without this fix, ecosystem_central metrics will be severely underreported, hiding opportunities for phone-based outreach on 13,384+ NPI providers who currently have no email addresses collected.