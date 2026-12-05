# deal_tier Schema Drift — Audit & Remediation (Aug 2026)

**Status: UNRESOLVED — flagged to Meghan/Brian, needs sign-off before migration.**

The `deal_tier` column on `marketplace_listings` is the site's core feature ("Tiers are
THE feature — bad grading = bad site"), but it has NO enum/CHECK constraint. Every
scraper generation invented its own vocabulary, so the column now holds ~23 distinct
values across **four incompatible grading schemes**. The daily sweep reports "tiers
are fine" because its own stats query only reads the top 10 tiers and its auto-drop
logic is case-sensitive — both hide the drift.

## Canonical vocabulary (current `grade_deals.py` `assign_tier()`)

| discount_pct | tier |
|---|---|
| >= 40 | `Insane` |
| >= 25 | `Steal` |
| >= 20 | `Excellent Deal` |
| >= 10 | `Deal` |
| < 10 | `None` (drop) |

## The four vocabularies polluting the column (verified counts)

| scheme | values | count | source script |
|---|---|---|---|
| v1 letter grades | S / A / B / C | ~26,875 | original grader |
| v2 word grades | GOOD / FAIR / GREAT / Good Deal / Excellent Deal / Marginal | ~6,506 | mid-era grader |
| v3 word grades (current) | Insane / Steal / Deal | ~158 | `grade_deals.py` |
| legacy scrapers | SNATCH / numeric `"5"` | ~33 | archived `typo_sniper_*` scripts |

Additional junk: `DROPPED` (675) / `Dropped` (333), `REJECTED_OBSOLETE` (30),
`REJECTED_PRICE` (24), `Non-Tech` (256), `None` (2), empty-string (1), `STEAL` (2),
`Good` (7), `Fair` (2).

**Source of the numeric garbage:** archived `archive/dead-scrapers/run_typo_sniper_fast.py`
wrote `deal_tier = 5 / 3 / 2 / 1 / 0` (integer score). `typo_sniper_run.py` wrote
`SNATCH/HOT/WARM`. `ebay_typo_sniper_api.py` wrote `HOT/WARM/COOL/NORMAL`. `cycle_4hour.py`
references a `below_threshold` tier. All dead, data persists.

## Case-sensitivity bug (live impact)

Auto-drop logic checks for `'DROPPED'` (all-caps), but the grader wrote `'Dropped'`
(title-case). Result: **236 listings are graded `Dropped` but still `status='active'`**
— the drop decision never flipped them. Their discounts are 10–73% (avg 27%), so they're
also mis-labeled, not just un-dropped.

## "Below 10% is LAW" under-report bug

`daily_sweep.py` reports "Below 10% (active): 0" but there were **304** active listings
with `discount_pct < 10` at audit time. Its query filters them out:
`... AND deal_tier IS NOT NULL AND deal_tier NOT IN ('Non-Tech','non_tech')`.
So 256 `Non-Tech` + ~48 ungraded NULL-tier listings slip past the auto-drop entirely.

## Audit queries (copy-paste)

DB is on the Node Zero local socket — see `daily_sweep.py`:
```
PGPASSWORD="GOMTIsgyJ95Nr2C@mqm2fGl9" psql -h /var/run/postgresql -U successbrian -d ecosystem_central
```

```sql
-- full tier vocabulary (catches case-variants + synonyms + numeric garbage)
SELECT deal_tier, COUNT(*) FROM marketplace_listings GROUP BY deal_tier ORDER BY COUNT DESC;

-- full status vocabulary (catches 'dropped' vs 'dead' vs 'deleted' drift)
SELECT status, COUNT(*) FROM marketplace_listings GROUP BY status ORDER BY COUNT DESC;

-- contradiction: graded Dropped but still active
SELECT COUNT(*) FROM marketplace_listings
WHERE status='active' AND deal_tier IN ('Dropped','DROPPED');

-- true sub-10% active count (NOT the narrow sweep query)
SELECT COUNT(*) FROM marketplace_listings WHERE status='active' AND discount_pct < 10;

-- discount range per tier (reveals threshold drift, e.g. Steal reaching 95%)
SELECT deal_tier, MIN(discount_pct)::int, MAX(discount_pct)::int, ROUND(AVG(discount_pct))::int, COUNT(*)
FROM marketplace_listings WHERE deal_tier IN ('S','A','B','C','Insane','Steal','Deal','Excellent Deal','Good Deal','GREAT','GOOD','FAIR','Marginal','SNATCH')
GROUP BY deal_tier ORDER BY deal_tier;
```

## Remediation plan (requires sign-off — do NOT run unilaterally)

1. Confirm `Insane/Steal/Excellent Deal/Deal` as the canonical set.
2. One-time backfill mapping legacy → canonical (S→Insane, A→Steal, B/C→Deal,
   GOOD/Good Deal→Deal, GREAT→Steal, FAIR/Marginal→drop, SNATCH→Insane,
   `"5"`/`"None"`/`""` → NULL).
3. Fix case-sensitive drop logic (accept `Dropped`/`dropped`) or normalize first.
4. Add a `CHECK (deal_tier IN (...))` constraint so scraper #5 can't invent a new vocabulary.
5. Re-run the 10%-threshold auto-drop against the sub-10% active set (minus Non-Tech).

## Lesson (reusable)

Any DB column acting as an enum but stored as free-text WILL drift when multiple
writers (scraper generations, agents) touch it. Audit by `GROUP BY` on the full
column — never trust a "top N" stats query or a case-sensitive filter to surface it.
