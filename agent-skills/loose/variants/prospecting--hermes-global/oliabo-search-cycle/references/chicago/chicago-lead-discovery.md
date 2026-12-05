## Script Inventory (oliabo-chicago profile)

### Deployed Scripts

| Script | Purpose | Status | Run Order |
|--------|---------|--------|-----------|
| `chicago-scout-cycle-run.py` | A2A hub cycle (register, heartbeat, poll, report) | ✅ **EXISTS** — skill's `scripts/` dir and `$HOME` | 1st |
| `chicago-npi-suburb-crawl.py` | NPI Registry crawl for Chicago metro suburbs not yet in pipeline | ✅ **EXISTS** — skill's `scripts/` directory (added Jul 7, 2026) | 2nd |

### Planned but Not Deployed

The following scripts have been described in earlier documentation but do NOT exist on disk:
- `chicago-voyage-prospecting.py` — Voyage Chicago interviews scraper (❌ NOT ON DISK)
- `chicago-bms-extract.py` — Body Mind Spirit directory (❌ NOT ON DISK)
- `chicago-normalize.py` — City normalization (run SQL manually)
- `chicago-status-fix.py` — Status cleanup (run SQL manually)
- `chicago-final-audit.py` — Pipeline inventory (run SQL manually)
- `chicago-report.py` — Save cycle report (run SQL manually — see chicago-scout-cycle-run.py which does this)
- `chicago-wellness-scrape.py` — Wellness center staff directories (❌ NOT ON DISK)

### Full Cycle Workflow

```bash
# 1. A2A hub (deployed)
python3 /home/successbrian/.hermes/profiles/oliabo-chicago/skills/prospecting/chicago-scout-cycle/scripts/chicago-scout-cycle-run.py

# 2. NPI suburb crawl — PRE-CHECK FIRST before running (takes 300-600s)
#    Check: PGPASSFILE=/tmp/pgpass_cycle psql -h 127.0.0.1 -U memory_writer -d ecosystem_central -t -A \
#      -c "SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE source LIKE 'npi_chicago_%' AND city='chicago';"
#    If >4,000 NPI records already in pipeline, skip the crawl (coverage ceiling reached)
#    Only run when coverage is thin (<2,000 NPI records) or new suburbs are added:
python3 /home/successbrian/.hermes/profiles/oliabo-chicago/skills/prospecting/chicago-scout-cycle/scripts/chicago-npi-suburb-crawl.py

# 3. Pipeline audit (no script — run SQL directly)
PGPASSFILE=/tmp/my_pgpass psql -h 127.0.0.1 -U memory_writer -d ecosystem_central \
  -c "SELECT COUNT(*) as total, COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '') as with_email, COUNT(*) FILTER (WHERE phone IS NOT NULL AND phone != '') as with_phone FROM lead_scraper.oliabo_leads WHERE city='chicago';"

# 4. Source breakdown
PGPASSFILE=/tmp/my_pgpass psql -h 127.0.0.1 -U memory_writer -d ecosystem_central \
  -c "SELECT source, COUNT(*) as total, COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '') as with_email FROM lead_scraper.oliabo_leads WHERE city='chicago' GROUP BY source ORDER BY with_email DESC;"

# 5. City normalization
PGPASSFILE=/tmp/my_pgpass psql -h 127.0.0.1 -U memory_writer -d ecosystem_central \
  -c "UPDATE lead_scraper.oliabo_leads SET city = 'chicago' WHERE city ILIKE 'chicago%' AND city != 'chicago';"
```

## Lead Supply Chain — Chicago (Updated Jul 11, 2026, Cycle 80)

### Current Inventory (Updated Jul 11, 2026 — Cycle 80 — Plateau 12th Cycle)\n- **4,743 total** Chicago city leads (ecosystem_central.lead_scraper.oliabo_leads WHERE city='chicago')\n- **126 with email** (all status='new', ready for outreach — **plateau 12th consecutive cycle**)\n- 4,617 phone-only (NPI Registry sources — need MSV enrichment)\n- **Cycle 80 discovery:** ecosystem_central plateau at 4,743/126/4,617 — 12th consecutive unchanged cycle. But **people_unified** grew to 4,198 total (+123) with **123 emails from `church_staff_directory`** — external arrival via separate upstream pipeline. people_unified is no longer "phone-only NPI subset".\n- City normalization: 0 rows changed in both DBs (18th consecutive clean for ecosystem_central)\n- NPI crawl: skipped — coverage still extensive (36+ suburbs, ~16,000+ providers)

### NPI Suburb Expansion (Jul 7, 2026 — Cycle 57)
After 12 consecutive zero-new-email cycles, the NPI suburb crawl added 5,692 new phone-only leads from 9 Chicago metro suburbs NOT previously in the pipeline:

| Suburb | New Phone Leads | Crawl Date |
|--------|:--------------:|------------|
| Naperville | 1,727 | Jul 7, 2026 |
| Evanston | 827 | Jul 7, 2026 |
| Glenview | 845 | Jul 7, 2026 |
| Skokie | 809 | Jul 7, 2026 |
| Schaumburg | 802 | Jul 7, 2026 |
| Berwyn | 281 | Jul 7, 2026 |
| Niles | 175 | Jul 7, 2026 |
| Cicero | 162 | Jul 7, 2026 |
| Norridge | 64 | Jul 7, 2026 |

These are all individual healthcare providers (chiropractors, nutritionists, dietitians, acupuncturists, psychologists, physicians) with phone numbers but no emails. Written to both `ecosystem_central.lead_scraper.oliabo_leads` and `people_unified.people`.

### Sources by Email Yield
| Source | Emails | Type | Notes |
|--------|--------|------|-------|
| `fourth_church_chicago` | 43 | Church directory | Fully mined |
| `voyage_chicago` | 16 | City interview site | +1 discovered Cy60 |
| `st_alphonsus_chicago` | 9 | Church directory | Fully mined |
| `partnered_healing_fm` | 6 | Wellness directory | NEW source — discovered Cy60 |
| `bodymindspirit` | 5 | Holistic directory | Fully mined |
| `old_stpats_chicago` | 5 | Church directory | Fully mined |
| `chicago_church_staff` | 4 | Church directory | Fully mined |
| `augustana_hyde_park_chicago` | 3 | Church directory | Fully mined |
| `bodymindspirit_chicago` | 2 | Holistic directory | Fully mined |
| `composed_nutrition` | 1 | Nutrition directory | Discovered Cy60 |
| `fitness_with_sonny` | 1 | Fitness directory | Discovered Cy60 |
| `alt_health_group` | 1 | Alternative health | Discovered Cy60 |
| `prospecting_Fitness_Coach` | 1 | Fitness coach prospecting | Discovered Cy66, `prospecting_*` naming |
| `prospecting_Nutritionist` | 1 | Nutritionist prospecting | Discovered Cy66, `prospecting_*` naming |

16 total email-bearing sources. Email ceiling broken: 102→126 — scout-driven growth after 8-cycle plateau.

### Total Chicago Metro NPI Sources (All Suburbs)
The NPI crawl now covers 36+ IL suburbs. Major sources by volume (updated Cycle 63):
- `npi_chicago_chicago` — 2,632 (+43 organic since Cy61)
- `npi_chicago_micro` — 1,629
- `npi_chicago_naperville` — 1,727
- `npi_chicago_arlington_heights` — 878
- `npi_chicago_glenview` — 845
- `npi_chicago_evanston` — 827
- `npi_chicago_schaumburg` — 802
- `npi_chicago_skokie` — 809
- `npi_chicago_orland_park` — 755
- `npi_chicago_aurora` — 727
- `npi_chicago_park_ridge` — 732
- `npi_chicago_joliet` — 675
- `npi_chicago_oak_park` — 699
- `npi_chicago_wheaton` — 589
- Plus 20+ smaller suburb sources (50-500 each)

Total NPI IL providers across all suburbs: ~16,000+

### Fully Mined Sources (Updated Jul 11, 2026 — Cycle 80)

As of Cy80, 17 email-bearing sources in ecosystem_central (4,743/126/4,617 plateau — 12th consecutive cycle). Additionally, `people_unified` has 123 emails from `church_staff_directory` — an independent source that does NOT appear in ecosystem_central.

**Dual-database divergence pattern (Cycle 80 confirmed):**
- `ecosystem_central`: 17 sources, 126 emails — plateau for 12 cycles. No new sources since Cy75.
- `people_unified`: Independently accumulating records from upstream pipeline(s) — now 123 emails from `church_staff_directory`. Previously documented as "phone-only NPI subset" — this is no longer accurate. The two databases diverge independently and must be queried separately.

**Current signals:**
- `holynamecathedral_chicago`: 17 emails — newly discovered this cycle
- `firstpres_evanston`: 7 emails — newly discovered this cycle
- `voyage_chicago`: 16 emails (+1, not fully mined)
- `partnered_healing_fm`: 6 emails
- `composed_nutrition`, `fitness_with_sonny`, `alt_health_group`: 1 each
- `prospecting_Fitness_Coach` (1), `prospecting_Nutritionist` (1) — `prospecting_*` naming convention
- 10 legacy church/holistic sources: still fully mined (0 new)
- City normalization: 0 rows changed in Cycle 74 — 12th consecutive clean cycle (convergence bedrock)
- Pipeline email count: **126** — broken from 102 plateau after 8 cycles
- Pipeline total: **4,743** — +24 from scout discovery

**What this means:** Email growth continues from new externally-fed sources. The `prospecting_*` naming convention (Cy66) suggests a second upstream pipeline process distinct from the `partnered_*`/`composed_*`/`fitness_with_*` pattern (Cy60). Monitor the source list each cycle for new entries and note the naming pattern — it reveals which upstream process is active.

## City Normalization

**Problem:** The `city` column in `oliabo_leads` has accumulated mixed-case and variant values. Run every cycle:

```sql
UPDATE lead_scraper.oliabo_leads 
SET city = 'chicago' 
WHERE city ILIKE 'chicago%' AND city != 'chicago';
```

Note: This only normalizes 'chicago*' variants. NPI suburb records (Naperville, Evanston, etc.) keep their real suburb city names — they're already correct.

## Database Connection Notes

```python
# ecosystem_central (oliabo_leads table)
conn = psycopg2.connect(
    host='127.0.0.1', port=5432,
    dbname='ecosystem_central',
    user='memory_writer',
    password='Mem0ry_Wr1t3!2026'
)

# people_unified (people table)
conn = psycopg2.connect(
    host='/var/run/postgresql',
    user='successbrian',
    dbname='people_unified'
)
```
