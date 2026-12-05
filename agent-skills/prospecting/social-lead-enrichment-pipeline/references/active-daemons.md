# Active Discovery Daemons (June 13, 2026 — End of Session)

## Social Discovery Daemons — Running 24/7 on Both Machines

### Alpha (K11-Alpha, Comcast IP) — EVEN IDs (p.id % 2 = 0)

| Daemon | Cursor | Rate | Status |
|--------|--------|------|--------|
| holehe_discovery.py | /tmp/holehe_cursor.txt | ~5/min | Running, person ~17K |
| maigret_discovery.py | /tmp/maigret_cursor.txt | ~3/min | Running, 50+ people, 420+ profiles |

### Zero (VPS, 100.118.196.66, Hostinger) — ODD IDs (p.id % 2 = 1)

| Daemon | Cursor | Rate | Status |
|--------|--------|------|--------|
| holehe_discovery_zero.py | /tmp/holehe_cursor_zero.txt | ~5/min | ⚠️ Glitchy — process keeps dying on the first nq() query. Script connects via Tailscale (100.118.53.47) and the LIKE '%holehe_checked%' pattern may cause issues over the SSH tunnel. Restart to unstick. |
| maigret_discovery_zero.py | /tmp/maigret_cursor_zero.txt | ~3/min | ✅ Running, cursor ~49 |

**Cursor strategy — modulo split:** Alpha processes even IDs (`p.id % 2 = 0`), Zero processes odd IDs (`p.id % 2 = 1`). Each person belongs to exactly one machine forever — no overlap, no wasted work. Halves the time to clear the 45K backlog (~22.5K per machine).

**Combined throughput:** ~16,500 people checked/day (holehe + maigret combined across both machines). 45K backlog: ~2.7 days.

**Zero setup:** Python venv at /opt/venv/, scripts at /root/holehe_discovery_zero.py and /root/maigret_discovery_zero.py. DB via Tailscale at 100.118.53.47 (psql -h 100.118.53.47 -U successbrian -d people_unified).

### Daemon Pitfalls

- **nohup stdout not flushing:** Python buffers stdout even with `>> logfile`. Add `-u` flag: `python3 -u script.py >> log 2>&1 &` for unbuffered output.
- **Cursor file race:** Deleting the cursor file and starting a new process can cause the old dying process to re-write the cursor before exit. Kill the process first (`pkill -f holehe_discovery`) then delete the cursor file, then restart.
- **Zero's holehe glitch:** On VPS, the holehe process dies silently after the startup banner. No error output. Suspect the `NOT LIKE '%holehe_checked%'` SQL is being mangled when passed via Tailscale psql subprocess. Restart: kill process, delete cursor file, restart. If it keeps dying, try running directly (ssh into Zero and run the script interactively) to see stderr.
- **Maigret JSON output:** Must use `--json simple -fo /tmp/maigret_out` flags. Output goes to `/tmp/maigret_out/report_USERNAME_simple.json`. Without -fo, the JSON goes to stdout mixed with progress text.

## Migration Daemons

Both completed during afternoon session of June 13. ecosystem_central's enriched records (~88K) and pipeline.leads (~14.6K) migrated to people_unified. Old database ready for retirement.

## Vera Zero Monitor Cron (Hourly)

- Profile: vera
- Schedule: `0 * * * *` (hourly)
- First fire: 18:00 CDT
- Script: `python3 /home/successbrian/.hermes/profiles/altair/scripts/zero_monitor.py`
- Checks: bandwidth (monthly), CPU load, memory, disk, temperature, scraper process count
- Reports directly to Brian via cron delivery
- Alerts if: disk > 80%, memory > 80%, CPU load > 6 (on 4 cores), temp > 80°C

## Scout Cron Jobs (system crontab, rewired to people_unified June 13)

| Script | Frequency | Now writes to |
|--------|-----------|---------------|
| scout_shared.py (3 cities: chicago, nashville, atlanta) | Hourly (:00/:20/:40) | people.people directly |
| scout_niche.py (9 niches: foodie, biohacker, crossfit, etc.) | Hourly (10-50 min) | people.people directly |
| scout_city.py (4 cities: edina, chicago, atlanta, nashville) | 4x/day | pipeline.altair_inbox |

**Key change (June 13):** All scouts switched from pipeline.leads staging to direct people.people inserts. Matches by first_name+last_name. No more two-hop staging. Auto-drain cron removed.

## Hermes AI Scout Agents — 14 Active, Staggered Every 2 Hours Across 24/7

Old */30 crons (never fired, all scheduled at 4am) deleted. New staggered crons use `*/2 * * *` schedule with minute offsets:

:00 ai, :04 blood-sugar, :08 blog, :12 business-credit, :16 crypto, :20 forex, :24 general, :28 gig-worker, :32 options-trading, :36 real-estate, :40 seo, :44 social-media, :48 systemeio, :52 webinar

Each finds 5-10 people with names+emails per cycle, writes directly to people_unified via explicit psql INSERT commands in the prompt. Combined: ~840-1,680 leads/day.

**Critical design:** Each prompt includes the exact `psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO ..."` commands. Without this, agents would only describe what they found — no DB writes. See `references/scout-cron-prompt-pattern.md` for the template.

## MSV Scraper Fleet (32 total)

- Alpha: 6x Chromium + 10x Firefox (menstoppingviolence.org)
- Zero: 10x Firefox + 6x Chromium (same target, different IPs)
- That's Them slow: 1 req/min on both machines
- Vera enriched scrapers (Spokeo, NPI, PT): rewired to people_unified Jun 13

## Disk

| Resource | Size | Status |
|----------|------|--------|
| ecosystem_central | ~1.1GB | Being drained, ready for DROP |
| people_unified | ~1.77M people | Active, canonical |
