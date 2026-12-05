# Database Exhaustion Status — August 11, 2026

## Verified as of Cycle #319

### oliabo_leads — FULLY EXHAUSTED
- **Total rows with status='new':** 79
- **All 79 are wellness/fitness/chiro** — deployed across cycles #175-#318
- **0 rows with non-wellness professions** (real estate, teachers, nurses, pastors, small biz)
- **0 rows with verified emails remaining undeployed**
- **Verdict:** DO NOT query for fresh leads. The "388K rows" mentioned in earlier skill versions referred to total table size, not deployable leads with verified emails.

### oliabo_edina_leads — FULLY EXHAUSTED (as of #319)
- **First-wave scrape leads (IDs 1-9, 32-46):** 5 deployed in #318 (Anderson #3035, Tague #3036, Peterson #3037, Sharkey #3038, Valois #3039), 10 deployed in #317. Remaining: 3 viable (IDs 3, 6, 33 — Katie Howe Found, Jason Stempel, Isaac Ricard — all need enrichment). Plus IDs 8, 43, 44, 45 are international (Czechia, South Africa, UK — skip). ID 46 is non-person (UMN staff directory).
- **Wellness Grade A/B (IDs 10-18):** All deployed in Cycle #175.
- **Wellness Grade B (IDs 94-143):** All deployed in cycles #175-#316.
- **Verdict:** First-wave scrape only. Expect 0-2 enriched leads per cycle from remaining IDs 3, 6, 33.

### lead table (people_unified)
- **Pipelines:** crypto_intelligence, real_estate only
- **Got Backup pipeline:** Does not exist
- **Real estate leads:** Florida LLCs only, no verified emails
- **Verdict:** Not a Got Backup source.

### msv_results — NOT A DIRECT SOURCE
- Contains enriched contact data but no Twin Cities MN matches
- All results from June 2026, mostly out-of-state
- **Verdict:** Useful for enrichment only, not lead discovery.

## Active Sourcing Strategies (Post-Exhaustion)

### PRIMARY: Psychology Today — BLOOMINGTON GEOGRAPHIC EXPANSION (Cycle #324+)

- **Edina directory: FULLY CLOSED.** All 34 pages, ~680 listings processed. Edina chapter complete.
- **Bloomington directory: ACTIVE.** Page 1 FULLY HARVESTED across 2 cycles (#324: 7 leads, #325: 10 leads). 17 total deployed from page 1. 3 cross-market duplicates (Padilla, Hartley, Walters). Page load shifted between cycles — some previously deferred names (Beth Saunders, Judy Cavazos-Beal, Geneva H. Adams, Aaryn Anderson) may appear on Page 2. 300+ therapists across 9+ pages.
- **Page 1 deployed (#324):** Amber Schupp (10 Endorsed, LPCC), Caitlin McKeever (3 Endorsed, LADC+pre-LPCC), Martina Jensen (ASDCS, LICSW), Elizabeth Sersland (LICSW), Anna Quincer (LICSW), Jonathan Guzman (Male LPCC), Amanda M Mollner (LPC, LLC owner).
- **Page 1 deployed (#325):** Brianna Hockemeyer (LGSW, pre-licensed), Zinaisha Lee (Pre-Licensed, 10yr, TF-CBT), Kristof Chara (LPCC, Immediate Availability), Brice Dzubinski (Pre-Licensed, ex-attorney+mechanic), Tanner Zimmerman (LMFT, sex/kink specialist), Philip Lee Burton (LPCC+LADC dual, 2 Endorsed), Mary S Mackiewicz (LPCC, Affinity Psych, 1 Endorsed), Jan Weber (LICSW, Therapy Place Services LLC), Nancy Temple (LPCC), Dasha Cuellar (Pre-Licensed, Brainspotting, international).
- **NEXT:** Page 2 for Cycle #326. Then Eden Prairie, Richfield, St. Louis Park.

### ⚠️ PITFALL: PT Page Loads Are Non-Deterministic

**Discovery (Cycle #325):** The Psychology Today directory page listing shifted between #324 and #325. Names that appeared on the "deferred" list from #324 (Beth Saunders, Judy Cavazos-Beal, Geneva H. Adams, Aaryn Anderson) were absent from the #325 page load. Conversely, new names appeared that weren't in the #324 load (Rami Lahyani, Mi Ki Leong, Kay Cooper, Christine Hensgens, Jeff Shively, Jean Wagner, Bridget Cup).

**Implication:** "Deferred" lists saved from one cycle are UNRELIABLE for the next cycle. The PT directory rotates its display algorithmically — likely based on profile activity, availability status changes, or session-based randomization.

**Rule:** Each cycle must do a FRESH harvest of whatever the page currently shows. Cross-reference against ALL prior deployed leads (not against a saved deferred list) at harvest time. Names absent from the current load may appear in future loads — they're not "gone," just rotated out temporarily. When a page completes, mark it as fully harvested and move on regardless of what the previous cycle's deferred list said.

### SECONDARY: Source URL Enrichment
- First-wave scrape leads have verifiable source URLs (LinkedIn, Behance, university pages, bank bios)
- These URLs can be scraped for contact info via enrichment pipeline
- Every enriched lead becomes a fully deployable prospect

### TERTIARY (Not Yet Activated):
- **MN Professional Licensing Boards** — chiropractic, massage therapy, real estate, teaching
- **Chamber of Commerce Directories** — Edina, Minnetonka, Eden Prairie, St. Louis Park
- **LinkedIn Sales Navigator** — Twin Cities small business owners filterable by industry
- **New Geographic Markets** — expand beyond Edina/Twin Cities

## New Verticals Opened (Cycle #318)
- **Creative Freelance** — Behance/Dribbble creative professionals
- **Referral Partners** — Banking executives who serve small business clients
