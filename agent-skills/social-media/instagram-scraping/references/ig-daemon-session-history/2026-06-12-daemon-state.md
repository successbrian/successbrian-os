# IG Daemon State — 2026-06-12

## Status: KILLED

The `ig_daemon.py` process was killed (SIGKILL PID 39153, Jun 12 ~12:13 UTC) to stop the constant retry loop from resetting Instagram's cooldown timer.

## Timeline

- **Jun 09 20:13 UTC** — First 403/429 errors on @sipology lookup
- **Jun 09 through Jun 12 12:13 UTC** — Daemon retried every ~60 seconds = 23,900+ log lines of failed attempts
- **Jun 12 12:13 UTC** — Daemon killed. 22 profiles in ig_network, 0 distributors flagged.

## Why Killed, Not Left Running

Instagram's rate limit cooldown is based on continuous elapsed time without violations. Each 403/429 resets the window. The daemon's 60s retries were actively keeping the block alive. A retrying daemon that produces nothing is worse than a dead daemon — it creates the illusion of work while preventing recovery.

## What Happened

Daemon was scraping @sipology (~18K followers). The `nodeameghan` account hit Instagram's API rate limit (too many requests too fast). The daemon's error handler reloaded the same stale session file and retried — infinite loop.

## Path to Recovery

1. Wait 24-72h for the account/IP cooldown to clear
2. When Brian confirms the block is dropped, restart the daemon
3. Restart: `cd ~/.hermes/profiles/instagram-scraper && /usr/bin/python3 -B scripts/ig_daemon.py > logs/daemon.log 2>&1 &`
4. Or use a fresh account from Redroid (different IP/device fingerprint)
5. Fallback: OCR from screenshots (the 6 @sipology follower screenshots in /tmp/for_altair/)

## Stale Credits

| Credential | Password | Notes |
|-----------|----------|-------|
| `memory_writer` (ecosystem_central) | `Mem0ry_Wr1t3!2026` ← DEAD | 26 chars, `!` broke scram-sha-256 auth. pg_hba.conf uses scram-sha-256 for 127.0.0.1 |
| `memory_writer` (ecosystem_central) | `memorywriter2026` ← LIVE | Cleaned password. ALTERed Jun 12. maigret_enricher.py patched. |

## Jun 12 Session Actions (Full Day)

### Phase 1: Daemon Triage
- IG daemon killed (PID 39153) — 23,900+ log lines of 403 retries
- `memory_writer` password reset — original `Mem0ry_Wr1t3!2026` failed scram-sha-256 due to `!` char
- maigret_enricher.py `DB_PASS` updated to `memorywriter2026`
- Maigret enricher restarted with new password

### Phase 2: Screenshot OCR & Maigret
- OCR'd 6 phone screenshots of @sipology follower list → 56 handles extracted
- Maigret on all 56: 29 found cross-platform profiles (52% yield)
- 10 handles had 3+ sites (high-value)
- Twitter bios scraped: found 2 emails (cre8tivestef@gmail.com, milaboon.ugc@gmail.com)

### Phase 3: MSV Manual Lookups
- 18 name lookups on menstoppingviolence.org
- 4 MSV hits with phones/emails: Michelle Alexandra (7 phones, 7 emails), Angela Branchaud (1+1), Patsy Gauthier (7+5), Anna Maalouf (1+1)
- Michelle Hofmann: massive hit (48 phones, 83 emails — common name)
- 3 blocked by Cloudflare, 9 not found

### Phase 4: DB Cleanup
- `leads_db.public.leads` had 108,151,056 rows — 108M from 4 junk scout sources
- Created clean table with 89,038 real rows, dropped old table
- Freed ~15-20GB

### Phase 5: people_unified Import
- All 56 Sipology leads imported into Edina's new CRM database
- Properly normalized across 8 child tables (emails, phones, social_profiles, mlm_affiliations, bios, urls, personal_connections, tasks)
- 138 enrichment tasks created (15 MSV, 38 maigret, 7 holehe, 22 SearXNG, 56 IG bio)
