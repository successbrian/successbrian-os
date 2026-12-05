# Forex Scout — Aug 31 Cron Run 2 (JUN/MAY-2023 windows)

**Result: 42 raw prospects inserted → 8 junk cleaned → 34 net-new clean prospects**
Total forex-scout count: 1281 (was 1247 before run).

## Windows: JUN-2023 + MAY-2023 (targeted terms)
- 14 targeted terms x 2 windows → 180 repos processed (sorted by stars desc)
- Script exit code 41 (prospect count) — but 42 actually inserted (see bug below)

## Bug Found & Fixed: insert_prospect duplicate-person bug
When a name already existed but the email was new, `insert_prospect()` inserted a
**duplicate person** (new id, same first+last) instead of attaching the new email to
the existing person. This produced the "41 counted / 42 inserted" discrepancy and a
duplicate "Jason Nguyen" (ids 281633144 + 281633146, different corporate emails).

**Fix:** name-exists path now reuses the existing `pid` and only inserts the email:
```python
if s and o.strip():
    pid = o.strip()
    eins = f"INSERT INTO people.emails (person_id, email, ...) VALUES ({pid}, ...) ON CONFLICT DO NOTHING;"
    return False  # no new person
```

## New Junk Filters Added (Aug 31 Run 2)

**Handle-derived first names** added to `SKIP_FIRST_NAMES`:
`everyone`, `brilight`, `neko`, `kme`, `ormraat`

**Handle/company-suffix last names** added to `SKIP_LAST_NAMES`:
`algo`, `prog`, `bc`, `nh`, `pte`, `logically`, `shiner`, `algodev`

**Non-ASCII email rejection** in `is_junk_email()`:
```python
if any(ord(c) > 127 for c in email):
    return True  # smart quotes, CJK = malformed commit email
```
Caught `"kai.algodev@gmail.com"` (curly smart quotes around email in a commit).

## Junk cleaned this run (8 records)
- `Everyone Logically` (edyatl@yandex.ru) — handle
- `Kai Algo` ("kai.algodev@gmail.com" with smart quotes) — handle + malformed email
- `Neko Prog` (nekoprog@gmail.com) — "prog" handle
- `Christen Bc` (christen.bc@gmail.com) — "bc" not surname
- `Nguy Nh` (dat.nguyen@gensei.io) — "nh" not surname
- `Ormraat Pte` (ormraat.pte@gmail.com) — "pte" = company suffix
- `Brilight Shiner` (brilight.shiner@gmail.com) — handle
- `Kme Hasan` (mugdha71@gmail.com) — "kme" handle + name/email mismatch

## Corporate emails flagged (kept, lower confidence — not rejected by filters)
- `jrwj@novonordisk.com` (Jarek Jaskulowski) — Novo Nordisk pharma employee
- `sonny@graciebradenton.com` (Sonny Parlin) — Gracie Bradenton (gym/business)
- `dat.nguyen@bitbytelab.io`, `jason.nguyen@tekcent.com` (Jason Nguyen) — agency
- `rayana@tealstreet.io` (Rayana Shiba) — TealStreet trading platform
- `peng.jin@bhex.io` (Peng Jin) — BHEX crypto exchange
- `imoss@gwmail.gwu.edu` (Ian Moss) — GWU student email

These are commit-email-authoritative (real committers on forex repos), so kept per the
skill's stance (only @tradingview/@binance/@alibaba are hard-rejected). Flag for review.

## Next Windows
JUN-2023 + MAY-2023 are now mined. Advance WINDOWS in `forex_scout_v4.py` to:
```python
WINDOWS = [
    ("2023-04-01..2023-04-30", "APR-2023"),
    ("2023-03-01..2023-03-31", "MAR-2023"),
]
```
