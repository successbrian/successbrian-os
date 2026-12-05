# Infra Grader — Cron Setup (Sep 4, 2026)

## Correction to SKILL.md

The SKILL.md states the grader is "scheduled by profile `cron/jobs.json`". This is
**incorrect** — no `grade_infra_local` entry exists in
`~/.hermes/profiles/dealsdesk/cron/jobs.json` (verified Sep 4, 2026).

**Actual cron location:** user crontab, not the Hermes profile cron system.

```bash
# The entry (added Sep 4, 2026):
0 */6 * * * /usr/bin/python3 /home/successbrian/.hermes/profiles/dealsdesk/scripts/grade_infra_local.py >> /home/successbrian/.hermes/profiles/dealsdesk/logs/grade_infra_local.log 2>&1

# Verify:
crontab -l | grep grade_infra
```

The existing `*/6` pattern in the user crontab is consistent with other standalone
DealsDesk scripts: `dl360_snipe_alerts.py` and `offerup_scout.py` both run at `0 */6 * * *`.

## SearXNG Port Correction

The `infra-grader-race-vs-idle.md` reference previously stated SearXNG runs on port
`8889`. **The actual port is `8891`** — verified Sep 4, 2026 against the running
Docker SearXNG container. The script's own `DB_CONFIG` and hardcoded URL in
`searxng_search()` use `8891`.

```bash
# Actual SearXNG endpoint used by the grader:
http://127.0.0.1:8891/search?q=<query>&format=json&engines=bing

# Health check:
curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8891/health
```

Note: AGENTS.md lists SearXNG at `8888` (Node Zero hub), while Docker SearXNG
runs at `8891`. These are different instances — the local grader uses the Docker
instance at `8891`.

## Sep 4, 2026 Verification Run

Executed manually to validate the cron setup. Results confirm the drain-loop
recovery pattern documented in `infra-grader-race-vs-idle.md`:

1. **First invocation:** "Graded 0 items" — queue momentarily empty (infra_sourcing
   engine had just pushed items but they were consumed by the 24/7 agent).
2. **Seconds later:** 2 new Tesla T4 listings appeared in `grading_queue` as `pending`.
3. **Second invocation:** Graded both items as "Steal" tier (~31.5% discount).

```
$423.00 -> mkt $617.20 = 31.5% Steal | NVIDIA Tesla T4 Graphics Card 16GB GDDR6 PCI-E x16 PG183
$419.99 -> mkt $612.99 = 31.5% Steal | NVIDIA Tesla T4 16GB GDDR6 Tensor Core GPU Accelerator Card
Graded 2 items
```

**DB verification** (after commit):
```sql
SELECT id, title, price, market_value, discount_pct, deal_tier, gq.status
FROM marketplace_listings ml
JOIN grading_queue gq ON gq.listing_id = ml.id
WHERE gq.status = 'graded'
ORDER BY gq.id DESC LIMIT 5;
```

**Drain-loop recovery script** (run after "Graded 0 items"):
```bash
python3 /home/successbrian/.hermes/profiles/dealsdesk/scripts/grade_infra_local.py
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c \
  "SELECT COUNT(*) FROM grading_queue gq JOIN marketplace_listings ml ON gq.listing_id = ml.id \
   WHERE gq.status='pending' AND ml.scraped_via IN ('infra_sourcing','manual_infra_sourcing');"
# > 0 → re-run grader; == 0 → truly drained
```
