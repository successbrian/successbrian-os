# Cycle #372 — Atlanta Wellness/Yoga Directory Opens + AOL Full-Name Phase

## Deployment (2026-08-13)

10 leads (#3520-#3529), total now 1,902. SIXTEEN straight full-capacity cycles (#357→#372).

## NEW VEIN: `holistic-directory` Atlanta cohort

The `lead_scraper.oliabo_leads` table has an 18-row `holistic-directory` source (Atlanta GA wellness/yoga practitioners). ALL confirmed fresh (0 cross-reference hits). Higher quality than AOL filler — real professions + branded/personal emails.

Harvested this cycle (6):
| # | Name | Profession | Email | DB id |
|---|------|-----------|-------|-------|
| 3520 | Dr. Joel Dinoff | Chiropractor | drjoel@dinoffchiro.com | #1105 |
| 3521 | Mark Schwartz | Acupuncturist | mschwartz@atlanta-acupuncture.net | #1109 |
| 3522 | Dr. Gellman | Wellness Doctor | drgellman@peachtreewellness.com | #1104 |
| 3524 | Lisa Morgan | Yoga | morgan30040@gmail.com | #1108 |
| 3525 | Zora Farrow | Yoga | zmfa29@gmail.com | #1115 |

Plus `wellness-directory` Atlanta (1): Danielle Calhoun (Executive Wellness Coach, #1619, danielle@daniellecalhounofficial.com).

Remaining 12 holistic-directory studios/practitioners for #373 (mostly business names, Grade B/C):
All Life is Yoga, Atlanta Hot Yoga, Atlanta Yoga, Balance Yoga, Bhakti Messenger, Charles/Open Studio, Hawks Above, JD SEO, Neda Tough Love Yoga, Nirvana Yoga, Still Yoga, Yoga Hive, Yoga Samadhi.

## AOL Clean-Name Subset Status

12/72 harvested (#371: 8, #372: 4). Full-name matches are the strongest tier (local-part = full legal name).

Deployed #372 (4): Bette Jones (betteannejones@aol.com #6939087), Carissa Holland (carissaholland@aol.com #3259761), Aaliyah Gordon (aaliyahgordon11@aol.com #3979619), Dewey Hansen (deweyhansen@aol.com #4026093).

Reserves for #373: Ellyn Hill, Dennis Jung, Stanley Gordon, Marni Hernandez, Hume Jung, Assunta Jackson, Gayla Kessler, Christina Perez (c.perez), Bernadine Dillon (bdillon-reed), Andrew Harder (aharder), Cordon Hunt (cdhunt), Caitlin Foley (cafoley1), Kirk Jung (jungk1), Gina Orlando (GOrlandoMA).

## NPI Registry = CONFIRMED DEAD END

`npi_registry_fresh` (10 rows in lead_scraper) has ZERO emails. `people_unified` npi sources (npi_atlanta 43K, npi_chicago 49K, npi_drjerryzoom 399K) all lack `primary_email`. Enrichment required before any NPI lead is deployable.

## 7-Pipe Hygiene Pitfall (NEW)

The `grep -c '^||||||| '` hygiene check found 30 lines, but a single Python `replace(b'||||||| ', b'|||||| ')` only fixed 13 — because 17 lines had **8 pipes** (not 7). The single replace matched the LAST 7 of 8 pipes, converting 8→7 pipes (not 6).

**FIX:** Use line-anchored regex normalization, not a single replace:
```python
import re
d = re.sub(rb'(?m)^\|{7,} ', b'|||||| ', data)
```
This collapses any 7+ leading-pipe run to exactly 6 pipes in one pass. Result: 47 lines normalized (30 seven-pipe + 17 eight-pipe), 0 remaining.

## DB Query Notes

- `lead_scraper` is a DATABASE (not schema). Table `oliabo_leads` is in `public` schema. Connect: `psql -h /var/run/postgresql -U successbrian -d lead_scraper`.
- GA leads: `WHERE location_state = 'GA' AND email IS NOT NULL` (20 rows).
- AOL clean-name: `WHERE email ILIKE '%@aol.com'` (359 rows), filter by local-part matching name.
- `ecosystem_central.lead_scraper.oliabo_leads` (113K rows) is a SEPARATE larger table from `lead_scraper.oliabo_leads` (4,911 rows) — don't confuse the two.
