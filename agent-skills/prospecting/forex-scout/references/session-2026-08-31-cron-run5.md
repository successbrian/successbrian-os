# Aug 31 Run 5 — DEC-2022 + NOV-2022 windows (42 net-new)

## Result

- **Windows:** DEC-2022 (2022-12-01..2022-12-31) + NOV-2022 (2022-11-01..2022-11-30)
- **49 raw → 42 net-new** after cleanup (151 repos after pre-filter, processed sorted by stars).
- **DB IDs:** 282005313–282005414 (minus 7 junk deleted, plus 1 name fix).
- 2022 windows are **still productive** — no binary-exhaustion signal yet. Advance to OCT-2022 + SEP-2022 next.

## New pitfall discovered: backslash git-author names → company-name-as-first-name

Git author name `ACCESA\iurii.armas` (Windows `DOMAIN\username` format) produced
`Accesa Armas` — the company/domain name became the first name. `infer_name()`
splits on `[A-Za-z]+`, so `ACCESA` and `iurii` and `armas` all become tokens.

**Fix applied manually:** `UPDATE people.people SET first_name='Iurii', last_name='Armas' WHERE id=282005384;`

**Not yet coded into `forex_scout_v4.py`.** Future hardening: if the git author name
contains a backslash (`\`), split on `\` and use the RIGHT side (username) for name
inference, never the left side (company/domain). Alternatively, reject authors whose
name contains `\` unless the right side yields a clean first.last.

## New filter additions (Run 5, in `forex_scout_v4.py`)

**SKIP_FIRST_NAMES** added: `mail`, `herklos`, `amysoj`, `lucem`, `lazy`, `lamdt`, `dmt`
(handle/common-word first names — "Mail Leliel", "Herklos Dev", "Amysoj Jithisha",
"Lucem Anb", "Lazy Geek", "Lamdt Dev", "Dmt Roz").

**SKIP_LAST_NAMES** added: `dev`, `me`, `geek`, `leliel`, `anb`, `jithisha`, `lhs`
(common-word/handle surnames — "Herklos Dev", "John Me", "Lazy Geek", "Mail Leliel",
"Lucem Anb", "Amysoj Jithisha", "Lisanna Lhs").

All 15 verification checks passed (ad-hoc): junk rejected, legit names still pass,
junk-email regex intact, `WINDOWS=['OCT-2022','SEP-2022']`.

## FK cleanup reminder (re-confirmed)

`DELETE FROM people.people` first fails on `tasks_person_id_fkey` (table `people.tasks`).
Order that worked: `people.tasks` → `people.emails` → `people.people` in one transaction.
