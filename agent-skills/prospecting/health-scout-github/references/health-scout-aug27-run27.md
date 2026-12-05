# Health Scout — Aug 27 run #27 (altair cron, peptide p3-6 + fresh-term p2-3)

## Result
**8 net-new people / 8 emails** (13 raw → 3 email dupes vs DB + 2 bad-filter skips).
DB: people 1369→1377, emails 1356→1364 (health-scout source). Niche thinning hard.

## Leads inserted
| Name | Email | Vein |
|------|-------|------|
| Marc Papineau | marc@cornerstoneregroup.ca | peptide+stack p5 |
| Jacqueline Calderón | jacquecr23@gmail.com | peptide+protocol p6 |
| Alex Rotaru | alexmircearotaru@gmail.com | peptide+reconstitution p5 |
| Paul Fitchford | paul@tournament.gg | peptide+reconstitution p6 |
| Anas Elahi | m.a.elahi7475@gmail.com | peptide+calculator p2 |
| Aretas Gaspariunas | aretasgasp@gmail.com | peptide+calculator p3 |
| Rex Huang | rexhuang@intelpro.tw | glp1+weight p2 |
| Athena Downing | athenadowning21@proton.me | glp1+weight p3 |

## Angles mined this run (sort=stars, per_page=8, git clone --depth 50 full-log = zero core API)
- `peptide+stack` p5,p6 → 2 net-new
- `peptide+protocol` p5,p6 → 1 net-new (Jacqueline) + 1 placeholder-name skip
- `peptide+reconstitution` p5,p6 → 2 net-new
- `peptide+cycle` p3,p4 → **0 repos (EMPTY — vein exhausted)**
- `peptide+injection` p3,p4 → **0 repos (EMPTY — vein exhausted)**
- `peptide+calculator` p2,p3 → 2 net-new
- `glp1+coach` p2,p3 → **0 repos (EMPTY — vein exhausted)**
- `glp1+weight` p2,p3 → 2 net-new
- `semaglutide+tracking` p2,p3 → 0 leads (rate budget hit — p2/p3 not reached; still untested)

## Dupes skipped (email dedup vs DB)
Jose Luis Ojeda De Leon (proxtend@gmail.com), Mark Tyneway (mark.tyneway@proton.me),
Mateus Reis (mateusreis@outlook.com).

## Bad-filter skips (new pitfall)
- **`Jane Doe <faisalfarooq.work@gmail.com>`** — placeholder name (`Jane Doe` = template default)
  with a real email. SKIP: fake name pollutes DB worse than no lead.
- **`Sam Gregware <samgregware@sams-air-9.mynetworksettings.com>`** — Apple macOS
  private-network domain `.mynetworksettings.com` (hostname `sams-air-9` = MacBook Air).
  Undeliverable, same class as `.local`/`.fritz.box`. ADD `.mynetworksettings.com` (and the
  generic `sams-air`/`-air-` hostname shape) to `is_bad_email` + the BAD_EMAIL_SUBSTR list.

## Saturation status
Remaining untapped: `semaglutide+tracking` p2+ (was rate-budgeted out this run),
`peptide+stack` p7+ (75 total → p7=49-56), `peptide+protocol` p7+ (97 total),
`peptide+reconstitution` p7+ (51 total → p7 near-end). `peptide+cycle`/`peptide+injection`/
`glp1+coach` are now EMPTY. Expect ~2-4 net-new/run; the peptide pool is near exhaustion.
