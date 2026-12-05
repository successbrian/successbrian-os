# grade_infra_local.py — hw_indicators Substring Matching Gap

## Problem

`grade_infra_local.py` uses substring matching to decide if an item is hardware:

```python
if not any(x in tl for x in hw_indicators):
    cur.execute("UPDATE grading_queue SET status = 'skipped' WHERE id = %s", (qid,))
    continue
```

When a GPU/component listing inserts a PCB code, board revision, or OEM SKU between the brand name and model number, the combined indicator fails:

| Title | Indicator | Match? | Why |
|-------|-----------|--------|-----|
| "Nvidia Tesla **PG600** M40 24GB" | `'tesla m40'` | ❌ | "PG600" sits between "tesla" and "m40" |
| "Nvidia Tesla M40 24GB" | `'tesla m40'` | ✅ | contiguous substring |

## Impact

- Items silently transition to `grading_queue.status = 'skipped'` with no deal tier assigned
- The grader reports "Graded 0 items" even when valid hardware is pending
- No error or alert — the skip is silent

## Detection

```sql
-- Find items that were skipped but might be hardware
SELECT gq.id, gq.listing_id, ml.title, ml.price
FROM grading_queue gq
JOIN marketplace_listings ml ON gq.listing_id = ml.id
WHERE gq.status = 'skipped'
  AND ml.scraped_via IN ('infra_sourcing', 'manual_infra_sourcing')
  AND ml.title ~* '(tesla|nvidia|radeon|geforce|rtx|quadro|firepro)';
```

## Fix Applied (Aug 6, 2026)

Added two entries to `hw_indicators`:

```python
# BEFORE
hw_indicators = ['xeon', 'epyc', ..., 'tesla m40', ...]

# AFTER
hw_indicators = ['xeon', 'epyc', ..., 'tesla m40', 'pg600', 'tesla ', ...]
```

- `'pg600'` — catches the specific PCB code in "Tesla PG600 M40"
- `'tesla '` — catches any Tesla GPU regardless of interstitial text between brand and model

## Recovery

When items were already skipped before the fix was applied:

```sql
-- Reset skipped items to pending
UPDATE grading_queue SET status = 'pending'
WHERE status = 'skipped'
  AND listing_id IN (
    SELECT id FROM marketplace_listings
    WHERE scraped_via IN ('infra_sourcing', 'manual_infra_sourcing')
  );

-- Re-run the grader
python3 /home/successbrian/.hermes/profiles/dealsdesk/scripts/grade_infra_local.py
```

## General Lesson

When building substring matchers for hardware identification, always layer indicators:
1. **Full model strings** — `'tesla m40'`, `'rtx 4070'`
2. **Standalone brand tokens** — `'tesla '`, `'nvidia '`
3. **Known PCB/board codes** — `'pg600'`, `'gp104'`
4. **Variant/revision markers** — `'ti '`, `'super '`

One of them will catch the item regardless of how the seller formatted the title.
