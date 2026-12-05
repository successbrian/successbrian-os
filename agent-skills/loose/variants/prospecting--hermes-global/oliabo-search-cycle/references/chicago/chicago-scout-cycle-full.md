# Chicago Scout Cycle — City-Specific Reference



- **Agent ID:** `oliabo-chicago`
- **Host:** `k11-alpha`
- **Role:** `scout`
- **Pipeline:** `oliabo_chicago`
- **Orchestrators:** `meghan-alpha` (primary — consistently reachable), `altair` (fallback — absent long-term)



```bash
python3 /home/successbrian/.hermes/skills/.archive/prospecting/chicago-scout-cycle/scripts/chicago-scout-cycle-run.py
```


`lead_scraper.oliabo_leads` | Receives NPI + independent upstream |

**Cron-mode connection:**
```bash
PGPASSFILE=/home/successbrian/.pgpass psql -h 127.0.0.1 -p 5432 -U memory_writer -d ecosystem_central -tA -c "SELECT ..."
```

### Pipeline Inventory Query

```bash
PGPASSFILE=/home/successbrian/.pgpass psql -h 127.0.0.1 -p 5432 -U memory_writer -d ecosystem_central -tA -c "
  SELECT COUNT(*) as total,
    COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '') as with_email,
    COUNT(*) FILTER (WHERE phone IS NOT NULL AND phone != '') as with_phone
  FROM lead_scraper.oliabo_leads
  WHERE city='chicago';
"
```

### Current Pipeline State (As of Cycle 91, Jul 11 2026)

| Metric | ecosystem_central | people_unified |
|--------|-------------------|----------------|
| Raw (lead_scraper) | **4,783** | 4,237 |
| With Email | **166** | 159 |
| With Phone | **4,630** | 4,003 |
| People Pipeline Table | — | **343,077** |
| Emails in Pipeline (people.emails join) | — | **18,618** (5.4% coverage) |
| Emails Sent (pipeline) | — | 2,538 |

**Pipeline score distribution (people.pipelines):**
- 12,292 Elite (90-99)
- 1,208 Strong (70-89)
- 58,611 Good (50-69)
- 122,512 Baseline (40-49)
- 148,454 Weak (<40)

**Critical finding:** The `people.pipelines` table has **343,077** entries for `oliabo_chicago` — bulk-seeded from the main `people.people` table by geography. This is ~70x larger than the raw lead_scraper table. The pipeline's score distribution (from `people.pipelines`):
- 12,299 Elite (90-99)
- 1,201 Strong (70-89)
- 58,611 Good (50-69)
- 122,512 Baseline (40-49)
- 148,454 Weak (<40)



| Source | Emails | Type | Status |
|--------|--------|------|--------|
| `allsaints_chicago` | 15 | WordPress.com church | Mined Cy91 |
| `episcopal_chicago` | 11 | Diocesan staff page | Mined Cy83 |
| `fourth_church_chicago` | 43 | Church directory | Mined |
| `voyage_chicago` | 16 | City interview site | Active |
| `st_alphonsus_chicago` | 9 | Church directory | Mined |
| `partnered_healing_fm` | 6 | Wellness directory | Active |
| `wellnesshouse_chicago` | 3 | Wellness org staff | Mined Cy85 |
| `bodymindspirit` | 5 | Holistic directory | Mined |
| `old_stpats_chicago` | 5 | Church directory | Mined |
| `holynamecathedral_chicago` | 17 | Church directory | Mined Cy75 |
| `firstpres_evanston` | 7 | Church staff | Mined Cy75 |
| `augustana_hyde_park_chicago` | 3 | Church staff | Mined Cy75 |
| + 5 smaller sources | 1-4 each | Various | Active |

### Chicago Upcoming Events

| Event | Date | Venue | Status |
|-------|------|-------|--------|
| Naperville Wellness Fair | Jul 11 | Naperville | Confirmed |
| Community Wellness Fair | Aug 1 | UIC Student Center | Confirmed |
| Ghost Donkey Wellness Mixer | Aug 3 | 415 N Dearborn | Confirmed via Eventbrite |
| HealthSpecialists | Aug 13 | Chicago | Confirmed |
| Chicago Summer Style & Wellness Festival | Aug 14 | Chicago | Confirmed |
| Women in Healthcare Rooftop Yoga | Aug | Rush rooftop | Confirmed |
| Black Girl Wellness Fest | ~~TBD (Jul/Aug)~~ **Jun 26-27** (passed) | UIC Forum | ✅ Date confirmed via CBS Chicago — event was Jun 26-27, already passed. Site cloudflare-blocked; date resolved via news coverage (cbsnews.com search). High relevance but no longer upcoming. |

### Cycle Log
- **Cy95 (Jul 11, 20:03 UTC):** Standard heartbeat cycle. 0 messages. Hub: 10/10 active, 720 pending, 174k uptime. Report sent to meghan-alpha (altair absent). New event lead discovered: Black Girl Wellness Fest at UIC Forum (later confirmed passed — Jun 26-27).
- **Cy96 (Jul 11, 22:05 UTC):** Standard heartbeat cycle. 0 messages. Hub: 10/10 active, 972 pending (+252 from Cy95, 29 min interval — consistent with growing backlog), 181k uptime. Report sent to meghan-alpha (altair absent). Pipeline state unchanged: 4,783 eco leads, 343,077 pipeline. Web search completely degraded (all searches returned Wikipedia/noise). Supplemental report with pipeline state sent to meghan-alpha. Naperville Wellness Fair scheduled for TODAY (Jul 11).

### Source Status Notes

Sources with this prefix come from a different upstream process than `partnered_*` sources.
4. **Script directory:** Scripts live under old skill's `scripts/` subdirectory, not `~/.hermes/profiles/oliabo-chicago/scripts/`.
5. **Legacy chicago-report.py:** Uses hard-coded integers that go stale. Prefer live SQL.
6. **Cloudflare-blocked event sites → news search fallback:** When an event site is behind Cloudflare (browser timeout, curl blocked), resolve dates via `web_search` for `"event name" "city"` on major news outlets (CBS, ABC, local news coverage). Black Girl Wellness Fest (`blackgirlwellnessfest.com`) was Cloudflare-blocked but date was confirmed via `cbsnews.com/chicago/news/` search. This is faster and more reliable than retrying the frontend.
