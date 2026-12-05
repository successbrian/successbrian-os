# DB Connection & Cycle #274 Notes

## Database Connection (Verified 2026-08-10)

The `ecosystem_central` database lives on **localhost** (127.0.0.1), port 5432.

**Working credentials:**
- User: `memory_writer` — password in `~/.pgpass`
- User: `successbrian` — password in `~/.pgpass`

**Connection string:** `PGPASSWORD='<pw>' psql -h 127.0.0.1 -U memory_writer -d ecosystem_central`

**DO NOT use** `100.118.196.66` — connection refused as of Aug 2026. The DB is local.

## Schema: lead_scraper.oliabo_leads

Column list (verified #274):
- `id` (integer, PK)
- `full_name` (varchar) — **NOT `name`**
- `email` (varchar)
- `phone` (varchar)
- `city` (varchar)
- `location_city` (varchar)
- `location_state` (varchar)
- `search_keywords` (text)
- `notes` (text)
- `source` (varchar)
- `source_url` (text)
- `status` (varchar, default 'new')
- `quality_score` (integer)
- `metadata` (jsonb)
- `created_at` (timestamp)
- `last_processed_by` (text)

**ALWAYS run `\d lead_scraper.oliabo_leads` before writing queries.** Schema may have evolved.

## Heredoc Pitfall

Cycle deployment content often contains `&` characters ("RN & Wellness Coach", "Youth & Arts Academy"). The `cat >> file << 'EOF'` heredoc pattern FAILS because Hermes terminal() interprets `&` as backgrounding even inside single-quoted heredoc delimiters.

**WORKAROUND (always use this for cycle deployments):**
```
write_file(path="/tmp/gb-cycleNNN.md", content="...full deployment...")
terminal(command="cat /tmp/gb-cycleNNN.md >> /home/successbrian/gotbackup-agent-output/leads-found.md")
terminal(command="rm /tmp/gb-cycleNNN.md")
```

## Cycle #274 Summary (2026-08-10)

- **10 deployed** (#2605-#2614), total now 977
- **Church:** 5 staff — Chapel Hills Edina (Non-Denom FIRST), Good Samaritan Edina (Community/Lutheran), Peachtree Christian Atlanta (Disciples of Christ)
- **Nurse:** 3 NPs/RNs — Nashville TN, Atlanta GA x2
- **Wellness Coaches:** 2 — Chicago IL, Nashville TN
- **All 10 VERIFIED EMAILS** — 4th consecutive cycle at 100%
- **Church pipeline:** 18 total across 5 denominations
- **Nurse pipeline:** 6 total
- **23 leads to 1,000 milestone**

## Cycle #275 Strategy

1. Non-denom megachurches: Willow Creek (IL), North Point (GA), Life.Church
2. State nursing board license DB scraping for direct email harvesting
3. FlexiFunnels vs Systeme.io affiliate deep-dive
4. n8n enrichment workflow prototype for 376K lead gap
