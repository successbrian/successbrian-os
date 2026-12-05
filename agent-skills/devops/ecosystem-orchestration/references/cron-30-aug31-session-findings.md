# :30 Analysis Session Findings — Aug 31 2026 (02:31 run)

Direct follow-up to `cron-30-aug30-session-findings.md`. New findings, corrections to stale claims, and one new systemic gap to monitor.

## 1. Meghan process topology changed (Aug 31 2026)

The Aug 30 finding ("`meghan-alpha-kilocode` is live, `meghan-alpha` is broken-Ollama") is **stale as of Aug 31 02:31**:
- `meghan-alpha` is now the active writer (8,640 outbox rows/24h, ~6/min).
- No separate `meghan-alpha-kilocode` process is present in `ps aux`.
- The kilocode path was apparently internalized into `meghan-alpha.service` between Aug 30 and Aug 31.

**Don't apply the Aug 28/30 kilocode-vs-Ollama diagnosis on Aug 31+ sessions without re-verifying.** Quick check:
```bash
ps aux | grep -E "meghan-alpha" | grep -v grep | head -3
journalctl -u meghan-alpha --since "5 minutes ago" --no-pager | tail -5
```

## 2. flip_deals schema (verified Aug 31 2026)

```sql
\d ecosystem_central.flip_deals
```

| Column | Type | Notes |
|--------|------|-------|
| `id` | integer | PK |
| `title` | text | NOT NULL |
| `purchase_price` | numeric(10,2) | NOT NULL |
| `market_value` | numeric(10,2) | |
| `profit` | numeric(10,2) | |
| `margin_pct` | numeric(5,2) | |
| `deal_tier` | character(1) | **single char, NOT text** |
| `source`, `url` | text | |
| `date_found` | timestamptz | **NOT `created_at`** |
| `date_flipped` | timestamptz | NULL until flipped |
| `flipped` | bool | default false |
| `deal_flags` | text[] | |

Total: 3 rows, last entry Aug 6, 2026. Zero flips in 25 days. **This is a real systemic finding for Brian** (see §7).

## 3. marketplace_listings schema (verified Aug 31 2026)

Confirmed columns and pitfalls:
- `status` is `text`, default `'active'`. Filter active listings: `WHERE status='active'` (NOT `WHERE is_active=true` — that column does not exist).
- `deal_tier` is `text` (NOT character(1) like `flip_deals`).
- `created_at` IS the right column (timestamp with time zone).
- Trigger `trg_normalize_deal_tier` reclassifies tier on UPDATE of `deal_tier`. This is why Aug 30 saw "0 STEAL active" right after a run that previously showed "59 STEAL active" — the trigger normalized them, not a regression.
- Aug 31 numbers: 299 new in 24h, 865 active total. Tier mix: STEAL=68, SNATCH=36, EXCELLENT=127, GREAT=133, GOOD_DEAL=481, MARGINAL=1, REJECTED=5, DROPPED=4, DEAL=10.

## 4. deal_evaluations schema (verified Aug 31 2026)

```sql
\d ecosystem_central.deal_evaluations
```

| Column | Type |
|--------|------|
| `listing_id` | integer (PK, references marketplace_listings.id) |
| `price`, `gpu_vram`, `gpu_value`, `component_sum`, `discount_pct` | numeric/integer |
| `proprietary` | bool |
| `decision` | text ('BUY' / 'DROP' / etc.) |
| `notes` | text |
| `evaluated_at` | timestamp **without time zone** (NOT `created_at`) |

Last entries are from Aug 5, 2026 — the deal_evaluations writer has been quiet for 26 days. Either it's a different cron from the marketplace scraper, or it was retired. Not investigated this session.

## 5. real_estate_leads does NOT exist; real_estate_deals does (Aug 31 2026)

The `:30` cron prompt's "real estate leads in 24h" question maps to `real_estate_deals`, NOT `real_estate_leads`. The `real_estate_deals` table has a real `created_at` column (unlike `flip_deals`). Aug 31 02:31: 0 new real_estate_deals in 24h. Pipeline quiet.

## 6. people_unified schema split (Aug 31 2026)

The Aug 30 finding "people.people" is the right schema/table is **confirmed**:
- `people_unified.people.people` exists, ~214M rows.
- Email column is `primary_email` (NOT `email`). 525,343 rows with non-empty primary_email.
- Date columns: `created_date` (NOT `created_at`), `msv_date`, `maigret_date`, `searxng_date`, `last_contact` — all `timestamp without time zone`.
- MSV throughput: 7,118 enriched in 24h, 200,391 in 7d. Healthy.
- 116,683 new people in 24h. Healthy.

## 7. The find→flip gap — new systemic finding (Aug 31 2026)

**Data:**
- `marketplace_listings`: 299 new in 24h, 865 active.
- Tier mix active: 68 STEAL, 36 SNATCH, 127 EXCELLENT.
- `flip_deals`: 3 total, all from Aug 6. Zero flips in 25 days.

**Interpretation:** The intake pipeline (scrape → tier → store) is producing 299/24h of high-quality deals. The action pipeline (tier → buy → list → sell → flip_deals) is producing zero. This is NOT a data problem — it's a process problem. The downstream actor (whoever should be writing to `flip_deals`) is either missing, broken, or intentionally not running.

**Don't try to fix it from the :30 cron.** The fix requires either: (a) finding and un-stalling the action agent, (b) confirming with Brian that the gap is intentional and removing the cron, or (c) writing a new action cron. Pushed to Brian as a P3 question on Aug 31 02:31.

**Monitor this in future :30 runs:**
```sql
SELECT (SELECT count(*) FROM marketplace_listings
        WHERE created_at > now() - interval '24 hours') as new_finds_24h,
       (SELECT count(*) FROM flip_deals WHERE date_flipped IS NOT NULL) as total_flips_all_time,
       (SELECT max(date_flipped) FROM flip_deals) as last_flip;
```

## 8. Load 44.78 = normal, not a crisis (Aug 31 2026)

The Aug 30 15:30 finding "load 47 = Ollama llama-server culprit" was real for that moment. Aug 31 02:31 with load 44.78 is a different baseline:
- 19 active `hermes-gateway-*.service` processes.
- 8+ Playwright/Chromium instances (visible in `ps aux`).
- Multiple `gateway run --replace` workers.
- `postgres: successbrian people_unified [local] INSERT` (PID 1595) — **this is normal cache-warming, not a stuck query**. Will resolve when cache fills.

Don't auto-restart Ollama or kill gateways when load is 40-50 in this state. Check Ollama first; if absent, the load is from gateway/Playwright stack and is expected.

## 9. successbrian-svc delivery pattern (Aug 31 2026)

Confirmed healthy:
- PID 46429, running 2 days.
- 10+ msg/min to Telegram.
- Latest: msg_id=127554 at 21:31:34 (matches "Sent" / "Delivered" log pair).
- Bridge (PID 40617) actively queueing from PG to Redis.

**Don't use `redis-cli LLEN successbrian:outbox` to verify "is delivery working".** As of Aug 31 02:31, LLEN=0 even though 10+ msg/min are flowing — the svc BLPOPs the entries immediately. (This matches the Aug 28 pitfall already documented, just re-confirmed.)

## 10. AnythingLLM port confusion (Aug 31 2026)

`curl http://127.0.0.1:3001/api/health` → returns HTTP 000 (connection refused).
`curl http://127.0.0.1:3000/api/health` → returns 200 + HTML (the React SPA shell).
`curl http://127.0.0.1:3000/` → returns 200 + HTML.

**AnythingLLM is on port 3000, NOT 3001.** The Aug 30 prompt's "port 3001" is wrong — that was the old number. The process is PID 34592 listening on 3000. The Aug 30 finding ("API is broken, returns HTML") is **still true as of Aug 31** — `/api/v1/health` returns the SPA shell, not JSON. So the API is non-functional but the service is up.

**Quick probe (do this FIRST in any session):**
```bash
curl -s -m 5 http://127.0.0.1:3000/api/v1/health 2>/dev/null | head -c 50
# If starts with "<!DOCTYPE" → API broken, don't query further
```

## 11. AnythingLLM-up vs AnythingLLM-API distinction (Aug 31 2026)

The :30 prompt asks "is the API responding?" The honest answer depends on what you mean:
- **Service up** (Node process alive, port 3000 accepting TCP): YES.
- **HTTP 200 to `/`**: YES (returns HTML SPA).
- **JSON API functional** (`/api/v1/*` endpoints): **NO** — returns HTML or 404.
- **Workspace accessible** (the `agent-ecosystem` war room): **NO** — 0 workspaces, 0 API keys (confirmed Aug 30, still true Aug 31).

For Brian, report: "AnythingLLM service is up on port 3000 but the JSON API is non-functional (returns HTML, no workspaces)." Don't say "AnythingLLM is fine" just because the process is running.

## 12. :31 Quick-Check Sequence (proven Aug 31 2026)

Add to / replace the Aug 28 8-step sequence when the cron fires:

```bash
# 1. Outbox 24h by agent (use COUNT(*) not aliases in ORDER BY)
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c \
  "SELECT agent, count(*) as n, max(created_at) as last FROM public.successbrian_outbox \
   WHERE created_at > now() - interval '24 hours' GROUP BY agent ORDER BY count(*) DESC;"

# 2. DealsDesk listings today
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c \
  "SELECT count(*) as new_24h FROM marketplace_listings \
   WHERE created_at > now() - interval '24 hours';"

# 3. flip_deals gap check (zero rows = same as Aug 31 = still broken)
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c \
  "SELECT count(*) as total_flips, max(date_found) as last_flip FROM flip_deals;"

# 4. Active listing tier mix
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c \
  "SELECT deal_tier, count(*) as n FROM marketplace_listings \
   WHERE status='active' GROUP BY deal_tier ORDER BY count(*) DESC;"

# 5. Meghan process (just one now, kilocode internalized)
ps aux | grep meghan-alpha | grep -v grep | head -2

# 6. AnythingLLM port 3000 (NOT 3001)
curl -s -m 5 -o /dev/null -w "AnythingLLM: %{http_code}\n" http://127.0.0.1:3000/api/v1/health

# 7. successbrian-svc last delivery
journalctl -u successbrian-svc --since "5 minutes ago" --no-pager 2>&1 | grep -E "Sent|Delivered" | tail -3

# 8. Disk + load
df -h / | head -2; uptime

# 9. find→flip gap (the systemic question)
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c \
  "SELECT (SELECT count(*) FROM marketplace_listings \
           WHERE created_at > now() - interval '24 hours') as new_finds_24h, \
          (SELECT count(*) FROM flip_deals WHERE date_flipped IS NOT NULL) as total_flips_all_time;"
```

If #1 shows meghan-alpha with thousands, #2 returns 100-500, #3 returns <10 with stale `last_flip`, and #6 returns 200, the system is healthy-but-disconnected on the action side. That's the only P2-worthy content; push to Brian as a "find→flip gap" signal.
