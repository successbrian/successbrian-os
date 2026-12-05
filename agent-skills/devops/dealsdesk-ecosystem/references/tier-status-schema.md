# DealsDesk Tier & Status Schema — Ground Truth

Captured 2026-08-19 during the daily sweep. Applies until the canonical-tier + status
migration is actually run (recommended one-afternoon task). "Tiers are THE feature"
(AGENTS.md rule #2) — and right now they are fragmented across three vocabularies.

## DB access recipe

- DB: `ecosystem_central`, host `/var/run/postgresql`, user `successbrian`.
- Password is hardcoded in `/home/dealsdesk/daily_sweep.py` as `PGPASS` (that file is
  also the daily-sweep source of truth).
- Query:
  ```bash
  PGPASSWORD=your-password-here psql -h /var/run/postgresql -U successbrian -d ecosystem_central -A -t -c "..."
  ```
- Main table: `marketplace_listings` (~36K rows). Key columns: `deal_tier` (text),
  `status` (text), `discount_pct` (numeric), `market_value`, `price`, `deal_flags`
  (jsonb), `source`. There is NO dedicated `flagged` boolean — Brian flags live in
  `deal_flags->>'flagged_by'` (currently 0 rows carry a flag).

## Tier vocabulary is FRAGMENTED (three systems + case-dup strays)

Two grading scripts disagree, and legacy letter grades persist:

| Source | Ranges | Produces |
|---|---|---|
| `grading_engine.py` `compute_tier()` | >=40 Insane, >=25 Steal, >=20 Excellent Deal, >=10 Good Deal, else Marginal (<0 → None) | current word system |
| `scripts/4hr_sweep.py` `grade_deal()` | >=50 SNATCH, >=30 Excellent Deal, >=20 Good Deal, >=10 Deal, >=0 Marginal, <0 F; 0–10% → tier `Dropped` | conflicting word system |
| legacy | n/a | `A`/`B`/`C`/`S` (~1,854 active as of Aug 2026) |

Case-dup / stray values still present: `Dropped`/`DROPPED`, `Steal`/`STEAL`,
`Good`/`GOOD`, `Fair`/`FAIR`, `Hot`, `GREAT`, `REJECTED_OEM`, `Non-Tech` (legit for
pallets/TVs/airpods — do NOT treat `Non-Tech` as "ungraded").

Consequence: the same discount band gets a different tier depending on which script
touched it last. `grading_engine` keeps 0–10% as `Marginal`; `4hr_sweep` drops 0–10%
as `Dropped`. Needs ONE canonical enum + one-shot backfill migration (map letters +
old word tiers → canonical).

## Status vocabulary is FRAGMENTED

Four statuses all mean "not active": `dead` (14,389), `dropped` (14,679), `deleted`
(2,780), `dropped_low_value` (6). The daily sweep only counts `status='dead'`, so its
"dead" figure understates the real inactive pool (~31,850). Same consolidation needed.

## Auto-drop status-sync bug (fixed 2026-08-19, root cause persists)

`4hr_sweep` sets `deal_tier='Dropped'` and writes `dropped_at`/`dropped_by` into
`deal_flags`, but a code path skips flipping `status` → listings stay `active` and get
re-processed every cycle. Fix pattern (re-run periodically):

```sql
UPDATE marketplace_listings
SET status = 'dropped'
WHERE status = 'active' AND deal_tier IN ('Dropped','DROPPED');
```

Related but do NOT blind-drop:
- `discount_pct = 0` (9 active) → usually "no market data", not a real 0% deal.
- `discount_pct < 0` (219 active) → price > market_value; either overpriced or
  `market_value` computed too low. Route through the price-sanity check, not a mass drop.

## `4hr_sweep.py` pagination bug

`get_api_deals()` curls `http://localhost:5050/api/deals` with no pagination → only the
default 20-deal page per run. Against 36K listings it can never keep up, which is why
below-threshold items sat "active" for weeks. Fix: add a `?limit=`/page loop.

## Daily sweep entry points

- `/home/dealsdesk/daily_sweep.py` — 6am cron: counts + A2A report to meghan-alpha.
  Read-only; sets a `_db_error` flag and refuses to report if any query fails.
- `/home/dealsdesk/scripts/4hr_sweep.py` — grading + auto-drop + X99 logging + alerts
  (has the two bugs above).
- `/home/dealsdesk/grading_engine.py` — canonical grading (`compute_tier`).
