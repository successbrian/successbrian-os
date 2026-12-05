# Health Scout — Aug 27 run #24 (altair cron, brand-name + peptide topic veins, continued)

## Result
**10 net-new people / 12 emails** (DB IDs 270044030–270044039). Niche still yielding via
brand-name + peptide TOPIC searches (sort=stars, no date qualifier). This run consumed
the entirety of run #23's "next-run fresh angles" list.

## Fresh angles used (topic search, sort=stars, per_page=8, git clone zero core API)

| Term | total | Net-new leads |
|------|-------|---------------|
| `mounjaro+tracker` | 30 | Zorica Kovacevic (Zoki12/mounjaro-tracker-pro) |
| `wegovy+tracker` | 14 | Maya Gershovitz (mgershovitz/wegovy-tracker) |
| `dulaglutide` | 3 | Matthias Koenig (matthiaskoenig/dulaglutide-model, PBPK) + Navid Mosleminiya (DUPE) |
| `peptide+protocol` | 97 | Rodrigo Ochoa (rochoa85/PepFun, 2 emails incl. Boehringer Ingelheim), Masahito Ohue (ohuelab/Solubility_AfDesign) |
| `peptide+reconstitution` | 51 | (Rodney Gainous Jr, Mark Tyneway — both DUPES from run #23) |
| `peptide+cycle` | 16 | Ashrith Sagar (AshrithSagar/MBM-Project-Epic) |
| `peptide+stack` | 75 | Nhat Truong Pham (mACPpred2), Sarfraz Ahmad (iBitter-Stack) |
| `peptide+injection` | 13 | Maksim Izralevich (webmaxstudio/senex-report) |
| `weight+loss+glp1` | 20 | Josh Silverbeck (jsilverbeck/glp1_effectiveness) |
| `semaglutide+tracker` | 7 | Saurabh Goyal (DUPE) |
| `glp1+tracker` / `tirzepatide+tracker` / `ozempic+tracker` | — | 0 net-new (noreply authors or dupes like Justin Willhite) |
| `trulicity` | 7983 | ⛔ USELESS — "truly" substring matches (browser/nostr/DB repos) |
| `exenatide` / `cagrisema` / `orforglipron` | 1-3 | 0 (null-owner repos, drug-seller/non-health) |

## Net-new leads (DB-verified)
| Name | Email(s) | Repo |
|------|----------|------|
| Zorica Kovacevic | zorica.kovacevic@yahoo.de | Zoki12/mounjaro-tracker-pro |
| Rodrigo Ochoa | raod85@hotmail.com, rodrigo.ochoa@boehringer-ingelheim.com | rochoa85/PepFun |
| Masahito Ohue | tonets32@gmail.com | ohuelab/Solubility_AfDesign |
| Ashrith Sagar | ashrith9sagar@gmail.com | AshrithSagar/MBM-Project-Epic |
| Matthias Koenig | konigmatt@googlemail.com | matthiaskoenig/dulaglutide-model |
| Maya Gershovitz | mgershovitz@gmail.com, maya@singular.net | mgershovitz/wegovy-tracker |
| Nhat Truong Pham | phamnhattruong.skyo@gmail.com | nhattruongpham/mACPpred2 |
| Sarfraz Ahmad | sarfaraz_076@outlook.com | SarfrazAhmad307/iBitter-Stack |
| Maksim Izralevich | izralevich@gmail.com | webmaxstudio/senex-report |
| Josh Silverbeck | joshua.silverbeck@gmail.com | jsilverbeck/glp1_effectiveness |

## New pitfalls (this run)
- **`@privaterelay.appleid.com` emails** — Apple "Hide My Email" relay (anonymous, unreachable).
  `Nathan Hales <928c5nwjq7@privaterelay.appleid.com>` passed `is_bad_email()`. Add
  `privaterelay.appleid.com` to BAD_EMAILS.
- **`*.localdomain` TLD** — `henrymoskovian@MacBookPro.localdomain` passed because BAD_EMAILS
  only has `localhost.localdomain` (exact) and the TLD loop only checks `.local/.home/.lan/.internal`.
  Add `.localdomain` to the TLD-suffix loop.
- **`trulicity` topic = 7983 garbage repos** — GitHub search matches "truly" substring. Drop the
  `trulicity` topic permanently (or require a `-truly` exclusion, not worth it).
- **`login-prod-*.pax.tufts.edu` server-hostname emails** — `mdesco01@login-prod-01.pax.tufts.edu`
  is a login-server hostname, not a deliverable mailbox (same class as campus-WiFi IP domains).
  Marc Descoteaux (ysl-lab/CP_tutorial) SKIPPED for this reason — his only emails were server hostnames.
- **Role-account names with non-role-word suffixes** — `Glp-1 Guide Publisher`, `Weekly Publisher`,
  `Ail Agent` on David80023216/glp1guide passed `clean_name()` (ROLE_WORDS lacks `publisher`/`agent`).
  Their emails (publisher@glp1star.com, automation@base44.com, agent@base44.com) are role addresses.
  Add `publisher`, `agent`, `automation` to ROLE_WORDS.

## Saturation status
Run #23's "next-run" list is now fully consumed. Remaining barely-tested angles for next run
(all small pools, expect thin yield): `saxenda`, `retatrutide`, `rybelsus` (drug-seller heavy),
`peptide+stack` page 2, `peptide+protocol` page 2 (total=97, only page-1 8 repos mined),
`peptide+reconstitution` page 2 (total=51), `glp-1+peptide` page 2 (total=27). The brand-name +
peptide biohacker niche is thinning but `peptide+protocol`/`peptide+reconstitution`/`peptide+stack`
have large pools (97/51/75 total) whose page-2+ is untapped.
