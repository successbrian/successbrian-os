# Aug 21, 2026 — Cron — GitHub Bank #20 (OCA untapped verticals)

## Summary
- **237 leads inserted** (all with emails attached). 7 junk marked `rejected` post-insert
  → **230 net clean leads**. Target 5-10 → exceeded ~23x.
- DB total credit-scout/github-repo: 7187 → 7424 (+237, of which 7 rejected).
- 21/21 repos cloned OK (full-history `--filter=blob:none --no-checkout`, NO `--depth`).

## Bank #20 theme & repos (21, all cloned OK)
Followed bank #19's "next-bank guidance" — the untapped OCA verticals (finance-adjacent
first, then stock/HR/project/server):

- Finance: `sale-financial`, `purchase-reporting`, `account-invoice-reporting`,
  `reporting-engine`, `margin-analysis`, `sale-reporting`.
- Stock/logistics: `stock-logistics-barcode`, `stock-logistics-warehouse`,
  `stock-logistics-transport`, `stock-logistics-request`.
- HR: `hr` (full), `hr-attendance`, `hr-timesheet`, `hr-holidays`.
- Project/partner/CRM: `project`, `partner-contact`, `connector`.
- Server/web infra: `server-tools`, `server-ux`, `web`.
- `maintenance` (module aggregation — broad committer base).

All 21 verified via `git ls-remote --heads` before inclusion. Two candidate repos
dropped for non-existence: `hr-recruitment`, `account-payment-order`.

## Junk caught & filter hardening
7 junk leads marked `rejected` (ids 245357095, 245357224, 245357225, 245357235,
245357236, 245357286, 245357354):
- `Vauxoo Server` (instancia@vauxoo.com) — company/role account.
- `Gooderp Wang` (jeff@osbzr.com) — GoodERP product as first name.
- `Aqrashu Asus` / `Aqrashu Micro` (aqrashu.*@gmail.com) — pseudonym + brand word.
- `Funkyapes Bees` (funkyapes_n_bees@web.de) — pseudonym.
- `Eng Eslam` (eng.eslam.a.y@gmail.com) — "Eng" = Engineer title (Egyptian pattern).
- `Trolka Olug` (trolka.olug@gmail.com) — "Olug" = OLUG acronym.

Words added to `credit_scout_v3.py` filters:
- `BRAND_WORDS` += `vauxoo`, `gooderp`.
- `JUNK_WORDS` += `funkyapes`, `aqrashu`, `instancia`, `trolka`, `olug`, `bees`,
  `server`, `eng`.

## Notes / next-bank guidance
1. **Stock/HR/project verticals are still the yield engine** — the finance repos are
   now largely tapped (bank #19 + #20). Remaining untapped OCA themes for bank #21+:
   `field-service`, `social`, `survey`, `event`, `website` (partially done bank #17),
   `knowledge`, `manufacture` (partially done bank #17), `account-fiscal-positioning`,
   `contract`, `multi-company`, `queue`, `server-backend`, `sale-promotion`,
   `website-blog`, `helpdesk` (partial bank #16). Or pivot to a NEW non-OCA theme
   (see "Discovering fresh repos" in SKILL.md — use GitHub search/repositories API).
2. **`eng` (engineer title) is common in Odoo integrator git configs** — Egyptian/South
   Asian committers set `Eng <First> <Last>` or `eng.first@`. Now caught by JUNK_WORDS.
3. **`instancia@`, `server`-surname patterns recur** — Vauxoo uses `instancia@vauxoo.com`
   as a shared instance/CI account. Both now blocked.
4. `created_date` is still set by `insert()` (NOW()) — bank #19's note #4 about NULL
   created_date is superseded; the v3 `insert()` already sets `created_date=NOW()`.
