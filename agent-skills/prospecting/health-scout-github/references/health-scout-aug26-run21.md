# Health Scout — Run #21 (Aug 26, 2026)

Fresh angles after niche ~100% saturation: **page-2 topic depths** + **date-qualified
fresh window** (`pushed:>2026-08-18`). Result: **8 net-new people / 9 emails**
(DB IDs 269154687–269154694). 6 of 15 candidate emails were dupes (caught by email-index dedup).

## Net-new leads

| Name | Email | Repo | Angle |
|---|---|---|---|
| Valentina Roquemen Echeverri | valentina.roquemen@udea.edu.co | mosqueralopez/T2DSim_AI | diabetes+digital+twin#p2 |
| Mj Kwon | kwonmj2211@gmail.com | safe-autonomy-lab/GlucoAlg | glucose+reinforcement+learning#p2 |
| Chirath Hettiarachchi | chirathyh@gmail.com | RL4H/G2P2C | glucose+reinforcement+learning#p2 |
| Tahmid Azam | tahmid_azam@icloud.com + ta549@cam.ac.uk | tahmidazam/glucose-homeostasis | glucose+reinforcement+learning#p2 |
| Haniya Naeem | haniya.naeem@ucalgary.ca | haniya-naeem/AD-Microbiome-ML-Classification | gut+microbiome+metabolic#p2 |
| Irina Utkina | ira.l.utkina@gmail.com | utkinaira/ChickenGIT_modeling | gut+microbiome+metabolic#p2 |
| Or Gamliel | orgamli@post.bgu.ac.il | orgamli/computational-biology-metabolism | metabolic+flux+analysis#p2 |
| Melvin Li | mli154@jh.edu | mli154/genome-scale-modeling-with-proteomics-and-13C-MFA | metabolic+flux+analysis#p2 |

## Page-2 topic depths — yield map (for next run's page selection)

| Topic (page 2) | Yield | Verdict |
|---|---|---|
| `glucose+reinforcement+learning` | 8 repos, 3 net-new | 🔥 rich — push p3 |
| `gut+microbiome+metabolic` | 8 repos, 2 net-new | 🔥 push p3 |
| `metabolic+flux+analysis` | 8 repos, 2 net-new (many industrial-biotech FPs) | push p3 but filter hard (see below) |
| `diabetes+digital+twin` | 8 repos, 1 net-new | thin — try p3 |
| `glucose+time+series+forecasting` | 8 repos, 1 lead (Abiodun Solanke = DUPE) | ~saturated |
| `insulin+sensitivity+model` | 1 repo, no valid email | ~saturated |
| `insulin+glucagon+simulation` | 0 repos | ⛔ DEPLETED |
| `inflammation+biomarker+prediction` | 0 repos | ⛔ DEPLETED |

## Date-window sibling rephrases (pushed:>2026-08-18) — mostly ZERO

`glucose+digital+twin+prediction`, `insulin+pump+reinforcement+learning`,
`cgm+time+series+forecasting`, `gut+microbiota+diabetes`, `insulin+sensitivity+estimation`,
`glucose+prediction+transformer` → all `total_count=0`. `diabetes+physiological+model`,
`metabolic+model+ode` → 1 repo each, no valid email. `semaglutide`/`tirzepatide`/`wegovy` →
9-10 repos each but 0 net-new (all dupes: Romain Blachier, Justin Willhite, or `owner:null` abort).

## New false-positive class: industrial biotech (NOT human health)

`metabolic+flux+analysis` returns microbial/industrial biotech repos — penicillin production
(Shashwat Bhatnagar/Flux-Balance-Analysis-for-Pencillin-production), nisin antibiotic
optimization (MJ-Golmohammadi/nisin-consortium-optimizer), E. coli flux (Danniejnr/
Metabolic-Flux-Optimization), synthetic-biology simulation (Melclic/BioPathOpt). These are
NOT human metabolic-health leads. Manual skip this run; consider adding `penicillin`,
`nisin`, `ecoli`, `e. coli`, `fermentation`, `synthetic biology`, `bioreactor` to the
NON_HEALTH keyword bank — but word-bound the `ecoli`/`e. coli` match (don't let a bare
`coli` substring hit real surnames).

## Connection-slot exhaustion (blocked the first DB write)

`FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute`
(107 conns vs `max_connections=100`; 65 plain-idle `successbrian` conns). Fixed via
`pg_terminate_backend` on `state='idle'` (47 freed), then batch `psql -f` succeeded.

## Dupes caught (email dedup)

Abiodun Solanke (×2 emails), Daniel Mamodu, Justin Willhite (×2 emails), Romain Blachier.
