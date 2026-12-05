# Health Scout — Aug 27 run #23 (altair cron, brand-name + peptide topic veins)

## Result
9 net-new people / 10 emails (DB IDs 269961309–269961317). Niche is NOT dead —
brand-name and peptide *topic* veins still yield. Confirms run #22's finding.

## What worked this run (fresh angles, in order of yield)

### Pass 1 — date-qualified sweep (`pushed:>2026-08-14`) → only 2 net-new
The fresh-window date sweep is mostly exhausted. Only 2 net-new from 17 search calls:
- Spencer Thompson (`spencer.thompson@veteransunited.com`, birria-corp/ZepTrack)
- Jinyuan Guo (`jinyuan.guo.pku@outlook.com`, JY-Bioinfo/peptide-drug-design-handbook)

### Pass 3 — TOPIC search (no date qualifier, sort=stars) → 7 net-new
The productive vein. These brand-name/peptide terms were NEVER searched as topic veins
(only date-sweep touched a few repos). `sort=stars&per_page=6` surfaces the full untapped pool:

| Term | total | Net-new leads |
|------|-------|---------------|
| `zepbound` | 24 | Scott Hoge (barbergeek/ZepTrack) |
| `liraglutide` | 15 | Faruq Adeyemi Yusuff (GLP-1 hypertension transcriptomics) |
| `peptide+dosing` | 38 | Mark Tyneway (tynes/peptide-calculator), Rodney Gainous Jr (SafeDose) |
| `peptide+therapy` | 31 | Trisha Dach (alttoby7/peptides-nearby) |
| `glp-1+calculator` | 12 | Ahmad Hussain (PeptideCalcPro) |
| `glp-1+peptide` | 27 | Jan Homolak (janhomolak/Brain-gut-GLP-1) |

### Pass 2 — owner-profile email resolution → 0 leads
All high-value repos' owners have `email=None` on their GitHub profiles. Noreply authors
do NOT resolve to public emails via `/users/{username}`. Skip this angle going forward.

## Fresh terms that returned total=0 in the pushed:>2026-08-14 window (don't retry date-sweep on these)
`liraglutide`, `dulaglutide`, `exenatide`, `cagrisema`, `orforglipron`, `semaglutide+dosage`.
(These have repos, just none pushed in the last ~13 days — use TOPIC search instead.)

## Next-run fresh angles (untried, non-zero smoke-test counts)
- `mounjaro+tracker`, `tirzepatide+tracker`, `ozempic+tracker`, `wegovy+tracker` (rate-limited during smoke test; retry)
- `semaglutide+calculator`, `glp1+tracker`
- `peptide+protocol`, `peptide+reconstitution`, `peptide+cycle`
- `dulaglutide`, `exenatide`, `cagrisema`, `orforglipron`, `trulicity` as TOPIC searches (not date-qualified)

## Pitfalls (new this run)
- **`@mac.mynetworksettings.com` emails** — Apple's mDNS placeholder domain (e.g. `johngilbert@mac.mynetworksettings.com`). Undeliverable. NOT caught by the existing `is_bad_email()` (it has dots, no `.local` TLD). Add `mynetworksettings.com` to BAD_EMAILS.
- **Drug-seller repos flood brand-name terms** — `retatrutide`/`zepbound`/`saxenda` topic searches return "Buy <drug> 20mg" / "Wickr/Whatsapp/Telegram" seller repos (jonathandwayne22, LIENPEPTIDEPHAMACY, reta-peptide). Their authors are single-word/brand names → filtered by is_bad_name, but they burn clone budget. Consider filtering description keywords `buy`, `wickr`, `whatsapp`, `telegram`, `supplies`, `pharmacy`.
- **WooCommerce/e-commerce hired-dev false positives** — `WebDeveloper-Taslima/eCommerce-WooCommerce-Website` (a hired web dev building a "research-grade peptides" store). Added `woocommerce`, `ecommerce`, `e-commerce`, `shopify` to NON_HEALTH.
- **Name/email mismatch is not disqualifying** — `Trisha Dach` authored alttoby7/peptides-nearby but email local-part is `trisha.penrod`. Married/pseudonym name. Insert with git name; email is what matters for outreach.

## Saturation status update
Topic-search on the ORIGINAL 7 angles + CGM/retinopathy veins = fully saturated (unchanged).
But the **brand-name + peptide biohacking topic space is still yielding** — every run since #22
has found fresh brands (mounjaro, zepbound, retatrutide, saxenda, liraglutide) or peptide
sub-niches (dosing, therapy, injection, stack, calculator, reconstitution). Keep rotating brand
names + peptide compound terms; the consumer/biohacker tool-builder niche is far from dead.
