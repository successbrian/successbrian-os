# Cycle Report — Aug 14 Cron (GitHub repo mining, fresh bank)

## Result
- **24 net-new leads** inserted (source=credit-scout, tag=business_credit).
- 25 repos cloned, 359 raw author lines, 119 unique valid candidates, 95 already in DB → 24 new.
- Yield: 6.7% of raw author lines.

## Method
Direct `git clone --depth 40 --filter=blob:none` on a fresh bank of business/finance/POS/expense repos
(NOT the cron4 bank — that one is exhausted at depth 40). Extract `git log --all --format='%an <%ae>' | sort -u`,
filter via credit_scout_v3 helpers, dedup with the **indexed** `lower(email)` check (idx_emails_lower_email),
insert with the two-step INSERT + SELECT id pattern.

## Repos mined (25)
frappe/erpnext, invoiceplane/invoiceplane, invoiceninja/invoiceninja, firefly-iii/firefly-iii,
akaunting/akaunting, ledgersmb/LedgerSMB, bigcapitalhq/bigcapital, solidinvoice/solidinvoice,
mintplex-labs/anything-llm, twentyhq/twenty, gitlabhq/gitlabhq, getlago/lago, killbill/killbill,
stripe/stripe-python, authorizenet/sdk-php, crater-invoice/crater, idurar/idurar-erp-crm,
kimai/kimai, dolibarr/dolibarr, ever-co/ever-gauzy, metasfresh/metasfresh, frappe/books,
meteroid-oss/meteroid, beancount/beancount, ledgersmb/LedgerSMB (dup)

## Notable high-signal founders captured
- James Cole (james@firefly-iii.org) — Firefly III author
- Timothy Carambat (rambat1010@gmail.com) — AnythingLLM founder
- Martin Blais (blais@furius.ca) — Beancount author
- Joonas Myhrberg (joonas@myhrberg.email) — independent dev
- Jakob Hellermann (jakob.hellermann@protonmail.com) — indie dev

## Lower-priority (employees at large cos — keep but rank below founders)
Ashish Kankaria (Visa), Gabriel Nongsiej (Visa), David Brownman (Stripe), Jesse Rosalia (Stripe),
Michael Broshi (Stripe), Mike Hirt (Lago), Mike Furlender (Weatherbell), Ian Phillips (Gumstix).

## Pitfall fixed this cycle
- **Accent corruption:** "Cihan Şentürk" → regex `[A-Za-z...]+` dropped the non-ASCII `Ş`/`ü`,
  leaving "Cihan" + junk fallback → inserted as "Cihan Rk". Fixed: `name_from_about` now applies
  `unicodedata.normalize('NFKD')` + `.encode('ascii','ignore')` before word extraction.
  Corrected the 2 affected rows in DB (Cihan Senturk, Cuneyt Senturk) via UPDATE.
- **Full-table email load times out:** `SELECT lower(email) FROM people.emails` (7.3M rows) times out.
  Use per-candidate `SELECT 1 ... WHERE lower(email)='x' LIMIT 1` — idx_emails_lower_email makes it fast.

## Bank status / next
cron4 bank (invoiceninja/dolibarr/kimai/etc) is saturated at depth 40. Next cycle: re-mine THIS bank at
`--depth 200`, or rotate to topic:payroll / topic:point-of-sale / topic:expense-tracking repos.
