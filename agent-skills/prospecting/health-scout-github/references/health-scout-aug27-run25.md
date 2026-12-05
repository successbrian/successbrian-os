# Health Scout — Aug 27 run #25 (altair cron, brand-name + peptide + inflammation angles)

## Result
**11 net-new people / 11 emails** (DB IDs 270044908–270044918). Niche still yielding via
brand-name + peptide TOPIC searches + page-2 depths of the large peptide pools.

## Angles used (topic search, sort=stars, per_page=8, git clone zero core API)

| Term | total | Result |
|------|-------|--------|
| `saxenda` | 9 | Jérôme Pasquier (jpasquier/unisante-cool-saxenda) |
| `rybelsus` | 14 | Rushabh Shroff (Rushabhshroff/nn-rybelsus, @browserstack.com) |
| `glp1+tracker` | 46 | Michelle Hand (GLP_ROI_Model), Hau Tran (flutter-glp1-tracker) |
| `glp-1+inflammation` | 3 | 0 net-new (noreply authors) |
| `inflammation+blood+sugar` | 7 | 0 net-new |
| `glp-1+insulin+resistance` | 2 | 0 net-new |
| `peptide+stack` p2 | 75 | Brian Alvaira (PeptideStack), Ben Nagel (peptide-app) |
| `peptide+protocol` p2 | 97 | Mark Garrison (peptidetrack), Claiborne Tydings (lanthi_folding, Vanderbilt), Leonardo Alves (Peptide-Calculator), Ben Stallan (peptide-calculator) |
| `peptide+reconstitution` p2 | 51 | Haris Delalić (delalic/quikshot) |
| `glp-1+peptide` p2 | 27 | 0 net-new |

Dead angles (total=0): `semaglutide+inflammation`, `glp-1+blood+sugar`, `semaglutide+blood+sugar`.
`retatrutide` (total=40) and `semaglutide+calculator` (total=2) returned only drug-seller/noreply repos.

## Net-new leads (DB-verified)
| Name | Email | Repo | Tags |
|------|-------|------|------|
| Michelle Hand | michellehand@outlook.com | michellehand/GLP_ROI_Model | health,glp-1,weightloss |
| Jérôme Pasquier | jerome.pasquier@unisante.ch | jpasquier/unisante-cool-saxenda | health,glp-1,weightloss |
| Rushabh Shroff | rushabh.s@browserstack.com | Rushabhshroff/nn-rybelsus | health,glp-1,weightloss |
| Brian Alvaira | Brian40302000@gmail.com | Brian403020/PeptideStack | health,glp-1 |
| Mark Garrison | mark.a.garrison@gmail.com | markagarrison-42/peptidetrack | health,glp-1 |
| Claiborne Tydings | claiborne.w.tydings@vanderbilt.edu | tydingcw/lanthi_folding_protocol_capture | health (marginal: lanthipeptide folding bioinfo, not GLP-1) |
| Ben Nagel | bnagel@cct-ent.com | BSNCOU/peptide-app | health,glp-1 |
| Leonardo Alves | leonardoascontato@gmail.com | AsLeonardo/Peptide-Calculator | health,glp-1 |
| Ben Stallan | benstallan1@gmail.com | myguyben/peptide-calculator | health,glp-1 |
| Hau Tran | tranthienhau@gmail.com | tranthienhau/flutter-glp1-tracker | health,glp-1 |
| Haris Delalić | haris.delalic@gmail.com | delalic/quikshot | health,glp-1 |

1 dupe skipped: Roberto Pereira (pereiraquijano@hotmail.com, robertpq-clivi/glpcompara — already in DB from Aug 13).

## Notes
- Inflammation × GLP-1/blood-sugar cross-terms are largely dead (total=0–7). The inflammation
  niche has no meaningful open-source developer pool — do not re-search `*+inflammation` combos.
- `retatrutide` / `saxenda` / `rybelsus` remain drug-seller heavy; brand-name search yields are thinning.
- Confirmed the run #23/#24 filters held: Apple `privaterelay.appleid.com`, `mynetworksettings.com`,
  `.localdomain` TLD, `woocommerce/ecommerce/shopify`, drug-seller (`buy/wickr/whatsapp/telegram/pharmacy`),
  role words (`publisher/agent/automation`) all applied cleanly (0 false positives in output).

## Saturation status
Page-2 of `peptide+stack` (75), `peptide+protocol` (97), `peptide+reconstitution` (51), `glp-1+peptide` (27)
now mined. Remaining untapped: `peptide+stack` p3+, `peptide+protocol` p3+, `peptide+reconstitution` p3+,
`glp-1+peptide` p3+. Brand-name + peptide biohacker space is thinning but page-3 depths of the big
peptide pools (75/97/51 total) are the last productive angle. Expect ~5-8 net-new/run before bottoming out.
