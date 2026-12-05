# Cycle Report — Aug 14, 2026 (cron, GitHub repo mining — fresh 23-repo bank)

## Result
- **591 leads inserted** (source=credit-scout, tag=business_credit) from 1,781 unique author|email lines.
- **11 junk marked `status='rejected'`** post-insert (bots/companies/pseudonyms).
- **580 net quality leads** — highest single-cycle yield yet (beats cron4's 123).
- Enrichment pipeline engaged near-real-time: within minutes, 3 already `enriched`, 11 `processing`, 29 `no_contact_found`.
- DB total credit-scout: 724 → 1315.

## Method (zero-API direct clone, expanded fresh bank)
1. GitHub search API (`topic:` × 16) → 366 fresh candidate repos (deduped vs prior mined banks).
2. Curated 23 repos — invoicing/accounting/ERP/CRM/billing/POS/payroll/budgeting niche.
3. `git clone --depth 400 --single-branch` each (fresh `/tmp/bcs_<ts>/`, cleaned up after).
4. `git log --all --format='%an|%ae' | sort -u` → 1,781 author|email lines.
5. Filter with `credit_scout_v3` helpers (valid_email + valid_person_name + insert email-indexed dedup).

## Fresh 23-repo bank (NOT previously mined)
twentyhq/twenty, odoo/odoo, frappe/erpnext, hcengineering/platform, monicahq/monica,
krayin/laravel-crm, nocobase/nocobase, midday-ai/midday, QuestPDF/QuestPDF, getlago/lago,
grocy/grocy, frappe/hrms, btcpayserver/btcpayserver, ledger/ledger, killbill/killbill,
SuiteCRM/SuiteCRM, hql287/Manta, simonmichael/hledger, jishenghua/jshERP,
flexprice/flexprice, opensourcepos/opensourcepos, jameskokoska/Cashew, ellite/Wallos

## High-signal founders captured (spot-check)
- Félix Malfait (felix.malfait@gmail.com) — Twenty CRM co-founder/CEO
- Géry Debongnie (ged@odoo.com) — Odoo co-founder
- Rushabh Mehta (rmehta@gmail.com) — Frappe/ERPNext founder
- Stéphane Brossier (stephane@kill-bill.org) — KillBill founder
- John Wiegley (johnw@newartisans.com) — ledger maintainer
- Ivan Novosad / Romain Sempé / Thomas Battiston — Lago (getlago.com) founders
- Simon Michael — hledger author

## Junk caught (11, all marked rejected)
1. `Frappe Bot` ×3 (developers@frappe.io / frappe.pr.bot@gmail.com) — bot name, not "[bot]" suffix.
2. `Odoo Bot` (c3p@odoo.com) — bot.
3. `Frappe ERPnext` (m.lewicz@gmail.com) — company-in-name.
4. `Bepro Odoo` (bepro@odoo.com) — partner/company account.
5. `Cursor Agent` (cursoragent@cursor.com) — AI tool account.
6. `John Wick` (brad@digitalspyders.com) — pseudonym (movie character).
7. `Kale Code` (marty.the.mad@gmail.com) — pseudonym.
8. `Sun Howwrongbum` ×2 (sun.animus@gmail.com / sun@libermatic.com) — garbage surname.

## Name fixes applied (3)
- `AMZIL Ayoub` → `Ayoub Amzil` (SURNAME-first French ordering)
- `HENRY Florian` → `Florian Henry` (email florian.henry@scopen.fr confirms order)
- `VISHWAJEET THAKUR` → `Vishwajeet Thakur` (title-case only)

## New pitfalls discovered
1. **Standalone-word bot names:** git author names like `Frappe Bot`, `Odoo Bot`, `Cursor Agent`
   are bots/automation accounts. The old `[bot]`-suffix / BOT_TOKENS check does NOT catch a
   bare word `Bot` or `Agent` as the second name. Add `first/last in {'bot','agent','cursor'}`
   to the junk rejection.
2. **DELETE times out under contention — use point UPDATE for junk cleanup.** `DELETE FROM
   people.emails WHERE person_id IN (...)` spun >6min during heavy MSV/holehe/agent load and
   left orphaned backend transactions (had to `pg_terminate_backend`). Mark junk with
   `UPDATE people.people SET status='rejected' WHERE id IN (...)` (point update by PK = fast)
   instead of DELETE. Only DELETE if the table is quiet.
3. **`people.people.status` is free-text** (no enum/default) — `'rejected'` is a valid value
   for marking junk without deleting.
