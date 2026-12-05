# Aug 20, 2026 — Cron #3 — GitHub Bank #19 (OCA business-finance verticals)

## Summary
- **240 leads inserted** (all with emails attached). Target 5-10 → exceeded ~24x.
- DB total credit-scout/github-repo: 6947 → 7187.
- 19/19 repos cloned OK (full-history `--filter=blob:none --no-checkout`).

## Bank #19 theme & repos (19, all cloned OK)
Pivot from l10n-* (mostly exhausted per bank #18) to OCA **business-finance
verticals** — accounting, banking, stock, purchase, sale, crm, hr. Committers are
Odoo ERP integrators / SMB business-software owners (the business-owner profile
the scout targets), and these are large established community repos:

- Finance/accounting: `account-financial-tools` (513 authors),
  `account-invoicing` (577), `account-payment` (337),
  `account-financial-reporting` (381), `account-reconcile` (266),
  `account-closing` (150), `account-budgeting` (70), `account-analytic` (341),
  `bank-payment` (378), `bank-statement-import` (240), `account-fiscal-rule` (149).
- Ops/SMB: `stock-logistics-workflow` (557), `purchase-workflow` (652),
  `sale-workflow` (854), `crm` (259), `hr-expense` (90).
- Remaining l10n (thin, as warned): `l10n-united-kingdom` (12), `l10n-poland` (14),
  `l10n-india` (8).

The three l10n repos contributed almost nothing (8-14 authors each, mostly already
in DB) — confirmed the bank #18 note that the l10n reservoir is drained. The bulk
of the 240 leads came from the finance/accounting and sale/purchase verticals.

## Founder / owner-grade leads surfaced (high value)
Odoo ERP integrator owners/principals across the finance verticals:
- `Tony Gu` (tony@openerp.cn) — OpenERP China principal.
- `Andrius Preimantas` (andrius@preimantas.lt) — Preimantas LT (personal-domain
  owner, likely principal of own firm).
- `Damien Crier` (damien@crier.me) — personal-domain, French Odoo integrator.
- `Gerhard Koenighofer` (swing-system.com), `Mathias Markl` (mukit.at),
  `Stephan Keller` (saskia.de), `Peter Langenberg` (bubbles-it.be) — integrator
  principals on their own corporate domains.
- `Florent Labarre` (florent@iguanayachts.com) — non-IT business owner (yachts),
  distinct from the Odoo-integrator pool.

## Notes / next-bank guidance
1. **Finance/accounting verticals are the new high-yield theme.** The accounting
   + sale/purchase/stock repos produced ~235 of 240 leads. Remaining untapped OCA
   verticals for bank #20+: `sale-financial`, `purchase-reporting`,
   `stock-logistics-barcode`, `stock-logistics-warehouse`, `stock-logistics-transport`,
   `hr` (full), `hr-attendance`, `hr-timesheet`, `project` (full),
   `partner-contact`, `account-invoice-reporting`, `account-payment-order`,
   `connector-*`, `server-tools`, `web`. Prioritize the finance-adjacent ones first.
2. **l10n repos are dead ends now** — the 3 attempted this bank contributed ~0 net.
   Do not include further l10n repos in future banks.
3. **Concurrent pipeline contention confirmed** — during this run, `msv_relative`
   (174 rows) and `people_discovery_swarm` (15 rows) inserted interleaved ids in the
   same sequence range. The `insert()` function's email-dedup handled it cleanly; no
   cross-source duplicate was introduced this cycle.
4. **`created_date` is NULL on scout inserts** — the `insert()` helper in
   `credit_scout_v3.py` does not set `created_date`, so time-window queries
   (`created_date > NOW() - INTERVAL ...`) return 0. Use `id` thresholds against the
   pre-run `MAX(id)` to count a cycle's inserts.
