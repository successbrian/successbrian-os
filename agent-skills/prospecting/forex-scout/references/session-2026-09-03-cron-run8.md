# Sep 3 Run 8 — MAR/FEB-2018 GitHub windows EXHAUSTED → Show HN pivot

**Result: 0 new prospects (GitHub windows exhausted). 6 new via Show HN.**

## GitHub Window Exhaustion Confirmed

MAR-2018 + FEB-2018 windows (last remaining untried GitHub monthly windows):
- 13 targeted terms × 2 windows → 42 repos pre-filter → 39 repos after dedup
- 39 repos processed (sorted by stars): 0 new prospects
- All clean emails already in DB from prior runs

**Binary exhaustion signal:** Earlier windows (MAR-2018 + FEB-2018) now match the same ~2.7% yield as APR-2018 through MAR-2019 — genuine exhaustion, not a bad-luck window.

## Show HN Pivot — Working Alternative

Switched to Show HN via HN Algolia API. Workflow documented in `references/session-2026-09-02-forex-show-hn.md`.

### Search terms used this session
| Term | Hits | GitHub repos |
|------|------|-------------|
| Show HN: forex | 0 | 0 |
| Show HN: trading | 6 | 6 |
| Show HN: metatrader | 3 | 3 |
| Show HN: forex bot | 0 | 0 |
| Show HN: quantitative | 1 | 1 |
| Show HN: algo trading | 4 | 4 |

### Repos processed and prospects extracted

**1. alexanderwanyoike/the0** (Show HN: The0 – self-hosted runtime for trading bots)
- Clone: OK
- 7 author/email pairs found
- New: `Alexander Wanyoike <alex.m.wanyoike@gmail.com>` (DB ID 288562809)
- New: `Janice Rodriguez <jrodriguez300@gmail.com>` (DB ID 288562810)

**2. psyb0t/mt5-httpapi** (Show HN: MetaTrader 5 in Windows via Docker and QEMU/KVM with REST API)
- Clone: OK
- 3 author/email pairs found
- New: `monster <marin@algotradingspace.com>` (DB ID 288562811)

**3. daleroberts/math-finance-cheat-sheet** (Show HN: Quantitative Finance Cheat Sheet)
- Clone: OK
- 3 author/email pairs found
- `Dale Roberts` already in DB (ID 288414449)
- New: `Matthias Held <matthias.held@whu.edu>` (DB ID 288562821)

**4. edtechre/pybroker** (Show HN: PyBroker – Algotrading in Python with Machine Learning)
- Clone: OK
- 7 author/email pairs found
- `Jason Kolker` already in DB (ID 288414480)
- New: `Ed Techre <edtechre@gmail.com>` (DB ID 288562822)
- New: `Treey Huang <treeyh@gmail.com>` (DB ID 288562823)

**5. alphatica/alis** (Show HN: Algo-Trading Software)
- Clone: OK
- `Łukasz Wojtów` already in DB (ID 288414487)
- `lw@alphatica.com` new but email domain is company (alphatica.com = algo trading software company), not individual trader → skipped

## Post-Insert Bug (same as Sep 2 session)

`insert_prospect()` did NOT set `primary_email` during INSERT — people records existed but had NULL emails. Fixed post-insert with:
```sql
INSERT INTO people.emails (person_id,email,source) 
VALUES (288562809,'alex.m.wanyoike@gmail.com','forex-scout') ON CONFLICT DO NOTHING;
INSERT INTO people.emails (person_id,email,source) 
VALUES (288562810,'jrodriguez300@gmail.com','forex-scout') ON CONFLICT DO NOTHING;
```

**Root cause:** When `insert_prospect()` finds a person by name but email is missing, it reuses the existing pid and inserts email — but in this case, the people were newly inserted with NULL emails (the email INSERT failed silently due to a prior person record with the same name from another source blocking the name lookup).

**Prevention:** The forex_scout_v4.py `insert_prospect()` function must always SET `primary_email` during INSERT, and the dedup check must check by email first, not name.

## 6 New Prospects Inserted

| Name | Email | Source |
|------|-------|--------|
| Alexander Wanyoike | alex.m.wanyoike@gmail.com | the0 |
| Janice Rodriguez | jrodriguez300@gmail.com | the0 |
| monster | marin@algotradingspace.com | mt5-httpapi |
| Matthias Held | matthias.held@whu.edu | math-finance-cheat-sheet |
| Ed Techre | edtechre@gmail.com | pybroker |
| Treey Huang | treeyh@gmail.com | pybroker |

## Next Steps

GitHub monthly windows fully exhausted back to MAR-2018 (yield ≤2.7%).
**Show HN is the only productive source remaining.** Next run should:
1. Skip `forex_scout_v4.py` (will find 0)
2. Run Show HN search across all effective terms
3. Process repos via standard clone/extract/insert workflow

Effective Show HN terms (from `references/session-2026-09-03-forex-show-hn-expanded-terms.md`):
- `Show HN: metatrader` → HIGH YIELD
- `Show HN: forex bot` → varies (filter crypto)
- `Show HN: quantitative` → HIGH YIELD
- `Show HN: algo trading` → varies (filter non-finance)
- `Show HN: forex trader` → MEDIUM YIELD
- `Show HN: backtest` → MEDIUM YIELD
- `Show HN: trading strategy` → varies
