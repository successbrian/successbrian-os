# That's Them Scraper Architecture — Cross-Node Differences

**ALPHA (K11-Alpha, residential IP):**
- Script: `~/.hermes/profiles/altair/skills/prospecting/tracey-biller-enrichment/scripts/thatsthem_slow_scraper.py`
- Mode: `--immediate` (Zero mode, starts immediately without 60-min delay)
- Pattern: Serial daemon, 1 req/min, curl/urllib
- Data source: Direct DB query on `people.people` for `tracey_biller:*` phone-only leads
- Log: `/home/successbrian/thatsthem_alpha.log`
- DB: Unix socket at `/var/run/postgresql`

**ZERO (srv1485029 / 100.118.196.66, Hostinger VPS):**
- Script: `/root/thatsthem_scraper.py` (NOT the slow scraper)
- Mode: Daemon with `--id=zt1`/`--id=zt2` (multi-worker)
- Pattern: Task-based, pulls from `people.tasks WHERE task_type='tt_enrich'`
- Rate: 3s delay between records (SLEEP_BETWEEN=3), not 1 req/min
- Log: `/root/thatsthem_zt1.log`, `/root/thatsthem_zt2.log`
- DB: Tailscale to Alpha (`100.118.53.47:5432`)

**Key Distinction:**
- Alpha runs the "slow scraper" for phone-to-email enrichment at strict 1 req/min
- Zero runs the "task scraper" for parallel MSV enrichment at 3s intervals
- They operate on DIFFERENT data sources and have DIFFERENT rate-limit profiles

**Verification Commands:**
```bash
# Alpha: Check slow scraper
ps aux | grep "thatsthem_slow_scraper.py"
tail -5 /home/successbrian/thatsthem_alpha.log

# Zero: Check task-based scrapers  
ssh root@100.118.196.66 "ps aux | grep 'thatsthem_scraper.py'"
ssh root@100.118.196.66 "tail -3 /root/thatsthem_zt1.log"
```

**Rate Limiting Behavior:**
- That's Them returns HTTP 429 after ~6 quick requests from same IP
- Both nodes have DIFFERENT public IPs, so their rate limits are independent
- If Alpha gets 429, Zero may still scrape successfully