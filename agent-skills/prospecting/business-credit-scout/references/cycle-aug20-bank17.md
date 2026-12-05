# Aug 20, 2026 — Cron — GitHub Bank #17 (OCA l10n-* localization + account/sale/manufacture/hr/pos)

## Summary
- **1137 leads inserted** (1047 skipped as email-duplicates). 4 junk marked
  `rejected` post-insert → **1133 net**.
- DB total credit-scout: 5723 → 6860 people, 5620 → 6757 emails.
- 16/16 repos cloned OK. Full-history clone (see below) surfaced 2184 unique
  valid emails.

## Key change: full-history clone
Bank #17 dropped `--depth 300` entirely and used
`git clone --quiet --filter=blob:none --no-checkout` (full commit history, no
blobs) + `git log --all`. This surfaced the **long-tail committer base** that
depth-capped runs missed. Result: 2184 unique emails vs ~749 for bank #16's
depth-300 run — and 1137 net inserts, the highest single-bank yield to date
(previous record: bank #16 at 571).

## Bank #17 theme & repos (16, all cloned OK)
Untapped OCA **l10n-* localization repos** (huge local SMB integrator committer
bases — exactly the "independent integrator / small-agency owner needing business
credit" profile) + untapped account/sale/manufacture/hr/pos/website verticals:
`l10n-brazil` (87131 author lines), `l10n-spain` (34486), `l10n-italy` (21915),
`l10n-france` (10499), `l10n-romania` (16435), `l10n-switzerland` (5293),
`account-financial-tools` (18743), `account-invoicing` (18315),
`account-fiscal-rule` (4216), `sale-workflow` (36813), `manufacture` (14367),
`hr` (15087), `pos` (9688), `project` (13058), `website` (6288),
`server-tools` (23540).

## Founder / owner-grade leads surfaced (high value)
Local SMB integrator founders/owners across Brazil, Spain, Italy, Romania,
France, Switzerland, Belgium, Netherlands:
- `Renato Lima`, `Raphaël Valyi`, `David Beal`, `Magno Costa`,
  `Sebastien Beau`, `Matthieu Saison`, `Benoit Guillot`, `Abdessamad Hilali`
  (Akretion — BR/FR/MA offices)
- `Pedro Baeza`, `Victor Martin`, `Alex Morel`, `Adasat Torres` (Tecnativa, ES)
- `Jordi Ballester`, `Jaume Bernaus`, `Oriol Miranda`, `Elmer Garcia`
  (ForgeFlow / Eficent, ES)
- `Mihai Fekete`, `Cojocaru Marcel`, `Stana Natanaela`, `Horja Robert`,
  `Dorin Hongu` (Nexterp / Terrabit, RO)
- `Lorenzo Battistini`, `Simone Vanin`, `Nicola Malcontenti`, `Alberto Re`,
  `Michele Rusticucci`, `Leonardo Pistone` (AgileBG / Domsense / LinkEurope, IT)
- `Yenthe Ginneken`, `Stefan Rijnhart`, `Giovanni Capalbo`, `Danny Jong`
  (Van Ginneken / Opener / Therp, NL/BE)
- `George Daramouskas` (Therp), `Jay Vora`-adjacent SerpentCS staff
  (`Sudhir Arya`, `Chanakya Soni`, `Vandan Pandeji`, `Parvez Qureshi`),
  `Daniel Reis` (Open Source Integrators)

## Junk caught post-insert (4 marked `rejected`)
- `Odooexperts Visioncode` (odooexpertsvisioncode@gmail.com) — company+product
  name.
- `Solomon Workspace` (solomon.workspace@gmail.com) — role/noun surname.
- `Usdoo Wedoo` (jbr@wedoo.tech) — company-as-name.
- `Entrepreneur Aj` (aj@eajglobal.com) — role-word first name.

## Changes applied (landed in credit_scout_v3.py)
1. **BRAND_WORDS** += `visioncode`, `odooexperts`, `workspace`, `wedoo`,
   `usdoo`, `haidd`, `entrepreneur`.
2. **JUNK_WORDS** += same set.

## New pitfalls / notes
1. **Full-history clone is the new default.** Depth-capped runs were leaving the
   majority of OCA committers unmined. Always use
   `--filter=blob:none --no-checkout` (no `--depth`) for OCA and other
   long-lived community repos. Cost is modest (l10n-brazil = 87K author lines
   still cloned in ~60s); blobs are never fetched.
2. **l10n-* repos are a multi-bank reservoir.** Only 6 l10n repos tapped here;
   OCA has `l10n-*` for nearly every country (mexico, argentina, chile,
   colombia, peru, venezuela, portugal, belgium, luxembourg, austria, czech,
   poland, sweden, norway, denmark, finland, turkey, japan, china, vietnam,
   thailand, indonesia, iran, etc.). Each is a fresh pool of local SMB
   integrators. Rotate through them in future banks before re-mining.
3. **Surname-first git configs are frequent in l10n-romania/france** (`Fekete
   Mihai`, `Horja Robert`, `Cojocaru Marcel`, `Didderen Jeremy`). Name order is
   reversed but identity/email are real — cosmetic, not rejected. Future
   improvement: a Romanian/French surname-first normalization table.
4. **Multi-email same-person inserts are common in l10n repos** (one integrator
   commits under personal + company + old-provider emails → 3 person rows).
   Same as the Aug 19 health-scout note: consolidate by
   `UPDATE people.emails SET person_id=<keep> WHERE person_id=<dup>` then
   `DELETE FROM people.people WHERE id=<dup>` — never DELETE from
   `people.emails`.
5. **OCA core/legacy `openerp.com` / `tinyerp.com` emails** flooded in from
   `server-tools` full history (dozens of `*@openerp.com`, `*@tinyerp.com`).
   These are Odoo S.A. employees (historically), not independent integrators.
   If future banks over-weight them, add `openerp.com`/`tinyerp.com`/`odoo.com`
   to the employee-domain block in `valid_email` (presently only FAANG listed).
