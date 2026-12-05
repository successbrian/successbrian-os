# Aug 19, 2026 — Cron #3 — GitHub Bank #16 (OCA / Odoo integrators)

## Summary
- **571 leads inserted** (5 junk marked `rejected` post-insert → 566 net) from
  bank #16: **OCA (Odoo Community Association) SMB-ERP integrators + vertical
  niches**. 14/14 repos cloned OK, 749 unique valid emails harvested.
- DB total credit-scout: 5152 → 5723.

## Bank #16 theme & repos (14, all cloned OK)
OCA repos are community-maintained Odoo vertical modules. Their committers are
overwhelmingly independent ERP consultants / integrators / small-agency owners —
the exact "business owner needing business credit" profile. Fresh OCA verticals
not covered by banks #2-#15:
`field-service` (1845 author lines), `vertical-hotel` (446), `pms` (22),
`contract` (1339), `credit-control` (771), `maintenance` (910),
`delivery-carrier` (1378), `stock-logistics-transport` (348), `payroll` (432),
`account-reconcile` (969), `account-analytic` (970), `multi-company` (973),
`e-commerce` (938), `helpdesk` (1401).

## Founder / owner-grade leads surfaced (high value)
- `Alexis Lattre` (Akretion founder), `Pedro Baeza` (Tecnativa CTO), `Jairo Llopis`
  (Moduon/tecnativa), `Stéphane Bidoul` & `Laurent Mignon` (Acsone), `Guewen
  Baconnier` / `Alexandre Fayolle` / `Yannick Vaucher` / `Joel Grandguillaume`
  (Camptocamp), `Nicolas Bessi` (Camptocamp), `Jay Vora` (SerpentCS founder),
  `Daniel Reis` (Odoo author, Open Source Integrators), `Holger Brunn` &
  `Stefan Rijnhart` (Therp), `David Vidal`, `Lorenzo Battistini` (AgileBG),
  `Jordi Ballester` (ForgeFlow/Eficent), `Graeme Gellatly` (Moahub NZ),
  `Andrius Preimantas` (Versada).

## Junk caught post-insert (5 marked `rejected`)
- `Oca Transbot` (transbot@odoo-community.org) — OCA translation **bot**.
- `Mendez Foto` (mendez.foto@gmail.com) — "Foto" = ES "photo" junk surname.
- `Paradoxxx Zero`, `Firemage Dima`, `Lapin Mike` — pseudonyms.

## Changes applied (landed in credit_scout_v3.py)
1. **BRAND_WORDS** += `serpentcs`, `aktiv`, `heliconia`, `transbot`, `odoo`
   (integrator company names + OCA bot used as git-author surnames).
2. **JUNK_WORDS** += `foto`, `paradox`, `paradoxxx`, `firemage`, `lapin`,
   `nmtm`, `icsc`, `zero`, `transbot`.

## New pitfalls / notes
1. **OCA is the highest-yield source found to date** (571 leads in one cycle vs
   ~100-500 for prior banks). The entire OCA org (~60+ repos) is effectively a
   multi-bank reservoir — rotate through untapped OCA repos (`account-*`,
   `stock-logistics-*`, `l10n-*`, `server-*`, `manufacture`, `sale-workflow`,
   `purchase-workflow`, `hr`, `project`, `website`, `pos`, `mis-builder`,
   `rma`, `margin-analysis`, `partner-contact`, `edi`, `social`, `dms`,
   `spreadsheet`, etc.) in future banks. l10n-* localization repos attract
   local SMB integrators (l10n-brazil, l10n-italy, l10n-spain — huge committer
   bases).
2. **`transbot` bot leak** — OCA's translation bot commits under a plausible
   author name + `transbot@odoo-community.org`; not caught because `transbot`
   was in no bot list. Added to JUNK_WORDS + BRAND_WORDS.
3. **Integrator company names become surnames** — Indian/European integrators
   use `firstname.<company>@gmail.com` (`vandan.p.serpentcs@gmail.com`,
   `palkesh.aktiv@gmail.com`, `oca@heliconia.in`), so `name_from_email_local`
   fabricates `"Vandan Serpentcs"`. Company-as-surname class, now blocked via
   BRAND_WORDS. Note these are real people (employees) with real emails — the
   surname is wrong, not the identity. ~20 slipped through this cycle; not
   rejected (real individuals), but blocked going forward.
4. **Surname-first git configs** (French/Spanish convention) still slip through
   (`Bejaoui Souheil`, `Valaeys Stéphane`) — name order reversed. Cosmetic,
   not worth a filter yet; flag as future improvement.
