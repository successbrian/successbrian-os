# Forex Scout — Aug 31 Cron Run 3 (APR/MAR-2023 windows)

**Result: 39 raw prospects inserted → 4 junk cleaned → 35 net-new clean prospects**
Total forex-scout count: 1316 (was 1281 before run).

## Windows: APR-2023 + MAR-2023 (targeted terms)
- 14 targeted terms x 2 windows → 111 repos after pre-filter (fewer than 180 cap — earlier 2023 windows are thinning)
- Sorted by stars desc. 39 net-new written to DB.

## Junk cleaned this run (4 records)
- `Softech Series` (softech.series@gmail.com) — "series" = handle suffix, not surname
- `Tradingview Evgeniy` (tradingview.evgeniy@gmail.com) — "tradingview" = brand as first name
- `Fx Financegroup` (li.sha@fx168group.com) — "financegroup" = company name; also fx168group.com is a forex media co
- `Ch Army` (ch_army@hotmail.com) — "army" not a surname

## New Filters Added (Aug 31 Run 3)
- `SKIP_FIRST_NAMES`: `tradingview`, `softech`, `fx` (brand/company first names)
- `SKIP_LAST_NAMES`: `series`, `financegroup`, `army` (handle/company suffixes)

## Window thinning signal
APR-2023 + MAR-2023 produced only 111 repos after pre-filter (vs 180 cap hit in earlier
windows). 2023 windows are getting sparse. If FEB/JAN-2023 fall below ~50 repos, consider
switching to a different term set or a different source — the GitHub 2023 window is
approaching exhaustion.

## Next Windows
APR-2023 + MAR-2023 are now mined. Advance WINDOWS in `forex_scout_v4.py` (already done):
```python
WINDOWS = [
    ("2023-02-01..2023-02-28", "FEB-2023"),
    ("2023-01-01..2023-01-31", "JAN-2023"),
]
```
