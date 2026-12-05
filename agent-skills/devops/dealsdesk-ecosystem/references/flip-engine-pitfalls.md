# Flip Engine & Bus Report — Pitfalls & Patterns

## 1. `status = 'active'` Excludes All Insane/Steal Deals

**Symptom:** The flip engine or bus report returns zero listings even though `SELECT COUNT(*) FROM marketplace_listings WHERE deal_tier = 'Insane'` shows 721 records.

**Root cause:** The grading engine marks graded listings `status = 'dead'` or `status = 'dropped'` after processing. Only ungraded or recently-scraped listings retain `status = 'active'`. There are ZERO Insane/Steal listings with `status = 'active'` at any given time.

**Fix:** Use `status NOT IN ('scam', 'acquired')` instead of `WHERE status = 'active'`:

```sql
-- WRONG — returns zero Insane/Steal
WHERE status = 'active' AND deal_tier IN ('Insane','Steal')

-- CORRECT — includes graded deals
WHERE deal_tier IN ('Insane','Steal') AND status NOT IN ('scam', 'acquired')
```

**All three flip-related queries must use this pattern:**
- `bus_report.py` — done (July 11 fix)
- `flip_engine.py` (main + goal tracking queries) — done (July 11 fix)

**Key insight:** The grading engine grades every listing it can match. After grading, it sets `status = 'dead'`. The listing's `deal_tier` (Insane/Steal/etc.) is set DURING grading. So the best deals are always in `dead` status. Filtering by `active` misses everything useful.

---

## 2. Pipe-Delimited Parsing of Marketplace Listings

**Symptom:** The bus report shows garbled titles, timestamps bleeding into wrong fields, wrong prices displayed.

**Root cause:** `marketplace_listings.title`, `url`, and `deal_notes` contain `|` (pipe) characters. The psql `-A -t` output uses `|` as field separator, so pipe characters in data shatter the column alignment.

**Fix — sanitize EVERY text column in SQL before returning:**
```sql
SELECT 
    REPLACE(title, '|', '-') as title,
    REPLACE(url, '|', '') as url,
    COALESCE(REPLACE(deal_notes, '|', ';'), '') as notes,
    COALESCE(high_value_parts::text, '') as parts,
    COALESCE(deal_flags::text, '') as flags
```

**Diagnostic for off-by-one field shifts:**
```python
first = deduped[0]
print(f"title_raw = {repr(first['title'][:80])}")
print(f"location  = {repr(first['location'])}")
print(f"age       = {repr(first['age'])}")
```

**Better alternative (not yet implemented):** Use `json_agg(row_to_json(t))` with a subquery. This eliminates pipe-parsing entirely.

---

## 3. `$` Sign Rendered as Empty in Knowledge Bridge Messages

**Symptom:** KB messages show `"Buy 300→825"` instead of `"Buy $300→$825"`.

**Root cause:** The `E'...'` SQL string literal prefix treats `$` as a potential dollar-quoting delimiter.

**Fix:** Remove the `E` prefix from the SQL INSERT statement:
```python
# WRONG — $ signs are consumed by E'' dollar-quoting
detail_esc = detail.replace("'", "''")
sql(f"INSERT ... VALUES ('title', E'{detail_esc}', ...)")

# CORRECT — $ signs pass through
sql(f"INSERT ... VALUES ('title', '{detail_esc}', ...)")
```

Not yet applied to flip_engine.py or bus_report.py as of July 11 — outputs are correct on stdout but lose `$` in KB delivery.

---

## 4. `last_seen` Timestamp Bleeds Into Printed Title Line

**Symptom:** The report shows on the title line: "Dell Precision 5530... 2026-07-11 08:00:02.910007-05" even though the title field doesn't contain that text.

**Root cause:** An off-by-one index error in the pipe-delimited field parser — when `condition` is empty, the parser reads `last_seen` data into the wrong variable.

**Quick fix:** Strip timestamp-like patterns from the title before display:
```python
import re
clean_title = re.sub(r'\s+\d{4}-\d{2}-\d{2}.*', '', r['title'])
```

**Permanent fix:** Switch to JSON output format from psql (see pitfall #2).

---

## 5. Bus Report Field Index Mapping (for bus_report.py parser)

```python
# SQL column order (0-indexed pipe-split positions):
#  0: id
#  1: title (REPLACE'd)
#  2: price
#  3: market_value
#  4: deal_tier
#  5: url (REPLACE'd)
#  6: location
#  7: condition
#  8: last_seen
#  9: profit (ROUND)
# 10: disc (ROUND)
# 11: notes (COALESCE + REPLACE)
# 12: parts (COALESCE high_value_parts::text)
# 13: flags (COALESCE deal_flags::text)
```

When building a new query, verify field count with:
```python
parts = line.split('|')
print(f"Field count: {len(parts)}")
for i, p in enumerate(parts):
    print(f"  [{i}] {repr(p[:60])}")
```

---

## 6. `market_value` Column Is Inflated vs Grader Notes

**Symptom:** The bus report shows huge profits but the grader analysis in `deal_notes` says a different number. Discounts are wrong too.

**Root cause:** `market_value` is computed by a separate algorithm from `deal_notes`. The notes do real component-level analysis. The column overestimates, especially for old hardware.

Confirmed examples:
| Item | Price | `market_value` | `deal_notes` valuation |
|------|:-:|:-:|:-:|
| Alienware R7 + GTX 1070 | $549 | $1,300 | ~$350 |
| Dell Precision 7510 | $275 | $960 | ~$180 |
| 2017 iMac dual-core | $200 | $440 | ~$250 |

**Fix:** Parse valuation from notes:
```python
m = re.search(r'(?:worth|valued at|market value|value)[^$]*?[$](\d+)', notes, re.IGNORECASE)
if m:
    real_profit = price - float(m.group(1))
```
Verified items show `✓` in bus report. Unverified show inflated numbers without checkmark.

**Impact:** Real avg profit ~$150-180, not $257. Need ~14 flips/week, not 10.

**Long-term:** Wire eBay sold API (Meghan's dollar_reconciliation.py has the hook). See `references/ebay-sold-api.md` for the complete OAuth flow, API endpoints, and integration pattern — tested and working as of July 11, 2026.

**UPDATE July 11 — eBay lookup is now LIVE in both bus report and flip engine.** The `ebay_lookup.py` module queries real eBay listing prices with SQLite caching. Both scripts show `DB: $X | eBay: $Y-$Z (avg $W)` side by side. The search extraction still needs tuning for some item types (Dell laptops sometimes return $6 charger prices) but the infrastructure works.

When the eBay API is connected, the bus report/ flip engine should:
1. For each listing in top 8/5, extract the model name from the title
2. Search eBay Browse API for comparable current listings
3. Show real price range: `"eBay: $120-290 (5 listings)"` next to the DB's ``market_value`
4. Flag listings where Craigslist price is BELOW eBay range as true buys
5. Flag listings where Craigslist price is ABOVE or AT eBay range as "not a deal, skip"
