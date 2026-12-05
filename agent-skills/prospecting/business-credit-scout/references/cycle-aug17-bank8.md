# Aug 17, 2026 — Cron Session — GitHub Bank #8

## Summary
- **182 leads inserted** from bank #8 (accounting/invoicing/time-tracking/ERP/CRM/IT-asset/PM/library/school-admin repos).
- **1 bot rejected post-insert:** `Openproject Ci <operations+ci@openproject.com>` (id=237512159) — the OpenProject CI operations account.
- **Net: 181 clean leads** (vs 20-45 typical GitHub yield; this is the highest single-bank yield to date).
- DB total credit-scout: 2319 → ~2500.

## Bank #8 repos (19, 1 dead)
`akaunting/akaunting`, `invoiceninja/invoiceninja`, `InvoicePlane/InvoicePlane`, `LedgerSMB/LedgerSMB`,
`kimai/kimai`, `firefly-iii/firefly-iii`, `snipe/snipe-it`, `partkeepr/PartKeepr`,
`frappe/erpnext`, `dolibarr/dolibarr`, `salesagility/SuiteCRM`, `espocrm/espocrm`,
`vtigercrm/vtigercrm` (**REPO_GONE** — auth-prompt), `opf/openproject`, `redmine/redmine`,
`Koha-Community/Koha`, `francoisjacquet/rosariosis`, `GibbonEdu/core`, `grocy/grocy`.

## Yield by source (top contributors)
- **dolibarr/dolibarr** (7647 author lines) — dominant yield: ATM Consulting (atm-consulting.fr), altairis.fr, 2byte.es, vold.lu, scopen.fr consultants — ~70 leads. These are French SMB ERP integrators/consultants (independent consultants = prime business-credit prospects).
- **opf/openproject** (7938) — OpenProject GmbH employees + a handful of personal emails.
- **invoiceninja** (9821) — freelance/founder contributors.
- **Koha-Community/Koha** (library niche, fresh) — bywatersolutions.com, openfifth.co.uk, inlibro.com, biblibre.com, catalyst.net.nz — library SMB vendors.
- **firefly-iii** (821) — personal/SMB finance contributors.

## Quality notes
- 10 leads already picked up by downstream enrichment within minutes (8 `processing`, 2 `no_contact_found`) — pipeline is healthy.
- Many corporate-domain emails (openproject.com, atm-consulting.fr, bywatersolutions.com, etc.) — these are employees/consultants at SMB software/consulting firms. Per pipeline philosophy (throughput > purity), accepted as named contacts; downstream MSV/holehe will refine.

## New Pitfall Discovered
1. **`Ci` as a standalone git-author name token = CI bot (bank #8):** `Openproject Ci <operations+ci@openproject.com>` passed `split_name` because "Ci" has a vowel ('i') so the consonant-only 2-3-char surname gate didn't fire, and "ci" was not in BARE_BOT. The email local part `operations+ci` is a CI-operations role alias. **Fix:** add `ci` to BARE_BOT, and detect `+ci@` / `+ci` in the email local part as a bot signal. Applied to bank8.py after run (for future banks).
