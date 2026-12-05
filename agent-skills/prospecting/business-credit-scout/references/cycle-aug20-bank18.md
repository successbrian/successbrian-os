# Aug 20, 2026 — Cron #2 — GitHub Bank #18 (OCA l10n-* round 2: SA/NA/EU/ME/Asia)

## Summary
- **87 leads inserted** (278 skipped as email-duplicates / filtered). 2 junk
  marked `rejected` post-insert (government employees) → **85 net**.
- DB total credit-scout: 6860 → 6947 people.
- 19/19 repos cloned OK (full-history `--filter=blob:none --no-checkout`).

## Bank #18 theme & repos (19, all cloned OK)
Round 2 of OCA `l10n-*` localization repos — bank #17 tapped
brazil/spain/italy/romania/france/switzerland; this bank rotates through the
next wave of countries:

South America: `l10n-argentina`, `l10n-ecuador`, `l10n-mexico`, `l10n-peru`,
`l10n-colombia`, `l10n-chile`, `l10n-venezuela`.
North America: `l10n-usa`, `l10n-canada`.
Europe: `l10n-netherlands`, `l10n-belgium`, `l10n-portugal`, `l10n-germany`,
`l10n-finland`.
Middle East / Asia: `l10n-iran`, `l10n-thailand`, `l10n-china`, `l10n-japan`,
`l10n-indonesia`.

## Founder / owner-grade leads surfaced (high value)
Local Odoo integrator founders/owners across the new countries:
- Argentina: `Sebastian Kennedy` / `Samuel Fabrizio` / `Santiago Said` (e-mips),
  `Laureano Kloss` (Eynes), `Gabriel Davini`.
- Mexico: `Hector Meraz` (JARSA), `Osval Reyes` / `Jorge Rogel` (Vauxoo),
  `Alexis Lopez` (Augetec), `Alfredo Bravo` / `Erick Gonzalez` /
  `Demetrio Arizaga` / `Yesenia Cornejo` (Open Source Integrators).
- Chile: `Nelson Sánchez` (Konos), `Sandy Carter` (Savoir-faire Linux).
- Portugal: `Diogo Duarte` / `Francisco Martins` (OdooGAP), `Pedro Silva` (Sossia).
- Netherlands: `Diego Neto` (Onestein), `Erwin Ploeg` (OdooExperts).
- Finland: `Jarmo Kortetjarvi` / `Aleksi Savijoki` (Tawasta), `Santeri Valjakka`
  / `Mikko Narjanen` / `Daniels Andersons` (Avoin.Systems), `Jussi Lehto` (Cetmix).
- Germany: `Günter Selbert` (Samsa-IT), `Niels Göttsch` (Ziemlich Optimal),
  `Alexander Bigga` (Verdigado).
- China: `Alex Duan` / `Frank Song` / `Xie Xiaopeng` (Elico Corp), `Kevin Dong`.
- Iran: `Faraz Alamdari`, `Ali Sharifi`, `Hamid Karampour`.

## Junk caught post-insert (2 marked `rejected`)
- `Renan Nazate` (renan.nazate@msp.gob.ec) — Ecuador Ministry of Public Health
  (`.gob.ec` = government employee, not a business owner).
- `Juan Salazar` (jsalcedo@minsa.gob.pe) — Peru Ministry of Health (`.gob.pe`).

## Changes applied (landed in credit_scout_v3.py)
1. **Government-domain block** in `valid_email()`: reject any email whose domain
   contains a `.gob.` / `.gouv.` / `.gov.` second-level segment. Spanish/Portuguese
   government uses `.gob.<cc>` (not `.gov`), which the existing `.gov` TLD check
   missed. Verified the change landed (grep `.gob.` in credit_scout_v3.py).

## New pitfalls / notes
1. **`gob` ≠ `gov` for government TLDs.** LatAm/Spanish government domains use
   `gob` as the second-level (`msp.gob.ec`, `minsa.gob.pe`, `*.gob.mx`,
   `*.gob.ar`), France uses `gouv`, Brazil uses `gov.br`. The `.gov`/`.edu`/`.mil`
   TLD checks only catch the US-style top-level form. Any l10n-* mining in
   Spanish/French/Portuguese countries will surface `.gob.`/`.gouv.` government
   employee emails — now blocked.
2. **Remaining untapped l10n repos (bank #19+):** still available — `l10n-ukraine`,
   `l10n-morocco`, `l10n-taiwan`, `l10n-turkey`, `l10n-luxemburg` (note spelling),
   `l10n-greece`, `l10n-paraguay`, `l10n-bulgaria`, `l10n-croatia`,
   `l10n-united-kingdom`, `l10n-russia`, `l10n-estonia`, `l10n-austria`,
   `l10n-slovenia`, `l10n-ethiopia`, `l10n-uruguay`, `l10n-costa-rica`,
   `l10n-ireland`, `l10n-belarus`, `l10n-cambodia`, `l10n-poland`, `l10n-india`,
   `l10n-norway`, `l10n-macedonia`, `l10n-australia`. Note the low-star ones
   (0-4 stars) are likely single-maintainer → thin yield; prioritize the
   mid-star community repos first, then graduate to fresh OCA verticals.
3. **Yield comparison:** bank #18 (87 net from 19 fresh-country l10n repos) is
   well below bank #17's 1137 — because the highest-volume l10n repos
   (brazil/spain/italy) were already mined in #17 and the remaining countries are
   smaller communities. Still a healthy haul. The l10n reservoir is now mostly
   exhausted for the big countries; next banks should pivot to fresh OCA verticals
   (stock, purchase, sale-reporting, crm, hr-*, stock-logistics, connector-*)
   or a new theme entirely.
