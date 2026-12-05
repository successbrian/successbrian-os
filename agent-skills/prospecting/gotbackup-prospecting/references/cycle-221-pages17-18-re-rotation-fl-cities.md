# Cycle #221 — Psychology Today Pages 17-18 Re-Rotation + FL Cities 87-92

**Date:** 2026-08-08 | **Cycle:** #221 | **Deployed:** 9 (#2237-#2245) | **Total leads:** 638 → 647

## Psychology Today Pages 17-18: First Re-Rotation

### Rate-Limit Status: CLEARED
Both pages 17 and 18 loaded cleanly via `browser_navigate` — no HTTP 429. This confirms the rate-limit cooldown pattern: after 2+ cycles without scraping those specific pages, listing pages recover fully. Pages 17-18 were last scraped in Cycle #193 (pages 16-18 rotation) — 28 cycles ago.

### Rotation Rate: 20% (4/20)
- Page 17: 2 fresh (Lindsay Bachman LPCC, Izzy Barr LAMFT) out of 10 above-carousel
- Page 18: 2 fresh (Brittany Clapshaw LMFT, Angela Mensink EdD LPCC ACS IMH-E) out of 10 above-carousel
- 6/20 already deployed from prior first-activation cycles (#140-143 era)
- Below-carousel not attempted (image-only, profile click-through deferred)

### Comparison to Prior Re-Rotations
| Page Group | Cycle | Rotation Rate |
|-----------|-------|---------------|
| Pages 1-3 | #182 | 16% |
| Pages 4-5 | #183 | 25% |
| Pages 6-8 | #184 | 47% (RECORD) |
| Pages 9-12 | #185 | 29% |
| Pages 16-18 | #193 | 40-45% |
| Page 16 | #220 | 36% |
| **Pages 17-18** | **#221** | **20%** |

The 20% rate on pages 17-18 is BELOW the #193 rate (40-45%) — confirming rotation rates decline on repeat re-rotations. Pages 16-18 have now been re-rotated at least twice.

### Deployed Candidates

| # | Name | Credentials | Phone | Page |
|---|------|-------------|-------|------|
| 2237 | Lindsay Bachman | LPCC, 3 Endorsed, EMDR Trained | (952) 295-3907 | 17 |
| 2238 | Izzy Barr | MA, LAMFT | (952) 900-7024 | 17 |
| 2239 | Brittany Clapshaw | MA, LMFT, Child/Adolescent | (855) 977-0896 x722 | 18 |
| 2240 | Angela Mensink | EdD, LPCC, ACS, IMH-E | (804) 391-8869 | 18 |

Notable: Angela Mensink is first IMH-E (Infant Mental Health) endorsed therapist in pipeline. Brittany Clapshaw noted "Not accepting new clients" — still deployed because status changes and the data-protection need remains.

## FL Real Estate: Cities 88-92

### Cities Deployed

| # | City | DB ID | Brokerage |
|---|------|-------|-----------|
| 2241 | Big Pine Key | #511 | LIVE LOCAL REALTY OF THE FLORIDA KEYS LLC |
| 2242 | Bokeelia | #3391 | WALKER, GARY S |
| 2243 | Bonita Springs | #310 | PREMIER PROPERTIES OF SOUTHWEST FLORIDA, LLC |
| 2244 | Brandon | #213 | AVENUE HOMES LLC |
| 2245 | Brooksville | #202 | PEOPLES TRUST REALTY INC |

All 5 agents: `phone` and `email` are NULL in the `lead` table. No contact information available — enrichment pipeline critical.

### FL Coverage: 92/679+ cities (13.5% penetration)
Total FL leads: 102 across 92 cities. Enrichment backlog: 102 leads.

## DB Query Patterns Used

### FL City Discovery
```sql
SELECT city, COUNT(*) as ct FROM lead 
WHERE pipeline='real_estate' AND state='FL' AND city IS NOT NULL AND city != '' 
GROUP BY city ORDER BY city;
```

### FL Agent Selection
```sql
SELECT DISTINCT ON (city) id, full_name, city, source, phone, email 
FROM lead WHERE pipeline='real_estate' AND state='FL' 
AND city IN ('Big Pine Key','Bokeelia','Bonita Springs','Brandon','Brooksville') 
ORDER BY city, id;
```

### City Cross-Reference (Pre-Deployment)
```bash
search_files(pattern='City1|City2|City3|City4|City5', output_mode='count', path='leads-found.md')
```

## Competitive Intel

### n8n Pricing (2026-08-08)
- **Community Edition:** FREE, self-hosted on GitHub — confirmed viable enrichment path
- Starter: $20/mo (billed annually), 2.5k executions
- Pro: $50/mo, 10k executions
- Business: $800/mo (self-hosted), 40k executions
- Enterprise: Contact sales
- Affiliate program: EXISTS (FAQ entry on pricing page)
- Start-up plan: 50% off Business for companies under 20 employees

### SearXNG Limitation
`web_extract` on n8n.io/pricing returned: "SearXNG is a search-only backend and cannot extract URL content." Browser navigation required for all competitive intel.

## Insertion Pattern — Confirmed Working

The `/tmp/gb_insert_cycleNNN.py` pattern with 6-pipe reverse scan worked flawlessly:
- Backup: `cp leads-found.md leads-found.md.bak.cycle221`
- Script: `write_file` → `terminal("python3 /tmp/gb_insert_cycle221.py")`
- Header: `patch` for lines 3-4 (NOT regex in script)
- Verification: `grep -c '^|||||| '` (647), `grep -c '^||||||| '` (0)
- No data loss, no truncation, old cycle summaries preserved
