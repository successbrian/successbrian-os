# Aug 21, 2026 — Cron #2 — GitHub Bank #21 (OCA remaining verticals)

## Summary
- **96 leads inserted** (all with emails attached). 2 junk marked `rejected` post-insert
  → **94 net clean leads**. Target 5-10 → exceeded ~10x.
- DB total credit-scout/github-repo: 7424 → 7520 (+96).
- 19/19 repos cloned OK (full-history `--filter=blob:none --no-checkout`, NO `--depth`).

## Bank #21 theme & repos (19, all cloned OK)
Followed bank #20's "next-bank guidance" — the remaining untapped OCA verticals:

- Field service / helpdesk: `field-service`, `helpdesk`.
- Social / community / survey / event: `social`, `survey`, `event`.
- Website / knowledge: `website`, `knowledge`.
- Manufacture / contract / multi-company: `manufacture`, `contract`, `multi-company`.
- Queue / server / workflow: `queue`, `server-backend`, `sale-promotion`, `sale-workflow`,
  `stock-logistics-workflow`.
- Accounting/finance: `account-invoicing`, `account-financial-tools`, `account-closing`,
  `account-reconcile`.

All 19 verified via `git ls-remote --heads` before inclusion. Two candidate repos dropped
for non-existence: `account-fiscal-positioning`, `website-blog`.

## Junk caught & filter hardening
2 junk leads marked `rejected` (ids 245598704, 245598707):
- `Lunextlabs Tobi` (tp@lunextlabs.de) — company name as first name; local part `tp` is
  a 2-char initial so `company_first_guard` couldn't derive a name and fell back to the
  raw git name.
- `Decindustrie Dsi` (decindustrie.dsi@gmail.com) — company name as first name + `DSI`
  (French IT-director acronym) as surname; `gmail.com` domain root made
  `company_first_guard` skip it.

Words added to `credit_scout_v3.py` `BRAND_WORDS`: `lunextlabs`, `decindustrie`.

## Notes / next-bank guidance
1. **OCA is nearly exhausted.** This bank hit the last of the untapped OCA verticals and
   yield dropped to 96 (vs bank #20's 237, bank #19's 240, bank #17's 1137) — the
   diminishing-returns tail. Most remaining OCA repos are either gone (auth-prompt) or
   already tapped. **Bank #22 should pivot to a NEW non-OCA theme** via the GitHub
   `search/repositories` API (see SKILL.md "Discovering fresh repos") — candidates:
   invoicing/billing SaaS, subscription management, payroll, field-service, accounting
   apps (ERPNext forks, Akaunting, Invoice Ninja, InvoicePlane, Odoo-alternatives).
2. **`company_first_guard` gap:** when the git name is `CompanyName FirstName` and the
   email local part is a short initial (`tp@`, `j@`, `d@`) or a provider domain
   (`gmail.com`), the guard can't derive a name and silently falls back to the raw
   company-prefixed git name. The BRAND_WORDS catch (this cycle's fix) is a band-aid;
   a durable fix would reject any git name whose FIRST word matches the email domain
   root OR whose first word is >8 chars AND the email is on a provider domain with no
   name signal.
3. `created_date` is set by `insert()` (NOW()) — verified working.
