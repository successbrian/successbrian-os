# Source Quality Analysis — Cycle #1177
**Date:** 2026-09-16  
**Analyst:** Automated Quality Review  
**Scope:** Two zero-yield sources from Cycle #1177 + other low-yield source monitoring

---

## Executive Summary

Cycle #1177 deployed 541 candidates across 6 sources, yielding 10 verified leads (1.85% yield). Two sources produced **zero** verified leads: **six_state_scraper** (0/27) and **fastexpert_realtor** (0/29). Historical analysis shows six_state_scraper's failure was due to a known SQL filter bug, while fastexpert_realtor has been on a steady quality decline since mid-September. Both sources remain in the cycle scripts but require attention.

---

## Source #1: six_state_scraper

### Profile
- **Profession:** Pastor/Minister  
- **Geographic scope:** MN/IA (multi-state, 6 states per name)
- **Cycle #1177 result:** 0 verified / 27 candidates (93% rejection)
- **Source priority rank:** #4 (540 fresh prospects per cycle)
- **Script location:** `cycle1177_find_apply.py` line 44

### Cycle #1177 Performance Detail
All 27 candidates exhibited one or more quality failures:
- **Placeholder names:** "Council Member", "Main Street", "Book Your" — institutional page scraping artifacts
- **Bad email domains:** `.gov`, `.insurance` (employer join-error domains)
- **Name/email mismatches:** Systematic pattern of names not matching associated emails

### Historical Performance
| Cycle | Verified | Total | Notes |
|-------|----------|-------|-------|
| 1148-1157 | ~1-3/cycle | ~100/cycle | **Productive period.** Produced consistent leads (e.g., knorby@foclutheran.org, mhiller@foclutheran.org, brents@harvestdesmoines.org). |
| 1160-1161 | 1/cycle | ~10/cycle | Six_state_scraper as 10th slot, valid leads (brents@harvestdesmoines.org, emilyf@harvestdesmoines.org). |
| 1166-1168 | 1/cycle | ~10/cycle | **Quality degrading:** leads from junk domains (raneylaw.net, chapman4.com, kefispaces.com, tontiproperties.com, ti.com, verdewestmarketing.com, neisd.net, paramount.com, charter.net). |
| **1177** | **0** | **27** | **Zero yield.** Root cause confirmed in cycle1177_analysis.md: `SQL_FREE_EMAIL_FILTER = ''` (empty string). Query pulled all records including free-email/junk before Python filter could act. |
| 1179-1181 | 1/cycle* | ~10/cycle | Re-included but quality questionable (junk domains: spliceaudio.com, .edu domains in candidates). |

*Cycles 1179-1181 ran in parallel on Sep 5 with near-identical candidate sets.

### Diagnosis
**The Cycle #1177 zero-yield was a known infrastructure bug (empty SQL filter), NOT source degradation.** The source has historical precedent for producing valid pastor leads (cycles 1148-1161). However, quality has noticeably declined since cycle 1166, with increasing junk-domain contamination.

The source appears to scrape web pages that mix individual pastor contacts with institutional/governmental directory pages ("Council Member", "Main Street" entries). The occupation filter (`occupation ILIKE '%pastor%' OR ...`) catches these entries but can't distinguish real pastor records from institutional pages that happen to contain the word "pastor."

### Recommendation: **FIX**

| Action | Priority | Detail |
|--------|----------|--------|
| Restore proper SQL filter | **CRITICAL** | Already fixed in production (cycle1177_analysis.md confirms the SQL filter was restored). |
| Add institutional page filter | **HIGH** | Reject entries where name matches patterns like "Council Member", "Main Street", "Book Your", "Contact", "Directory". |
| Add domain blocklist | **HIGH** | Add `.gov`, `.insurance`, `.k12`, `.isd`, `.county` subdomains to JUNK_DOMAINS or add a regex filter in the SQL query. |
| Verify source endpoint | **MEDIUM** | Manually check the scraping endpoint to confirm it still returns individual pastor contacts vs. institutional directory pages. |

**Expected outcome after fix:** Return to 1-3 verified leads/cycle (historical average).

---

## Source #2: fastexpert_realtor

### Profile
- **Profession:** Real Estate Agent  
- **Geographic scope:** Multi-state (IL, TN, GA, MN visible in data)
- **Cycle #1177 result:** 0 verified / 29 candidates (93% rejection)
- **Source priority rank:** #9 (82 fresh prospects per cycle)
- **Script location:** `cycle1177_find_apply.py` line 45

### Cycle #1177 Performance Detail
All 29 candidates exhibited quality failures:
- **Name/email mismatches (all 29):** Agent names don't match their associated emails.
- **Duplicates:** ALL 29 entries were duplicates of existing leads in the database.

### Historical Performance
| Cycle | Verified | Total | Notes |
|-------|----------|-------|-------|
| **1135** | **10** | **10** | **Full rotation.** Mixed quality: Todd.Merritt@ccm.com (name/email mismatch), Acalvin777@yahoo.com, Listings@MyChicagoREsource.com. |
| 1136 | **10** | **10** | Full rotation. JeffGraves@atproperties.com valid; Listings@MyChicagoREsource.com (case-mismatch/domain issue); Franklardino@yahoo.com. |
| 1145-1149 | **10** | **10** | Consistently full rotation, but quality deteriorating: Jaymiblock@kw.com, brosk357@icloud.com (free email), Joe@TheMarellas.com (duplicate). |
| 1154-1157 | **3** | **10** | Rotating as 7th-9th slot. Emails more legitimate. But still: nGJocis@koenigrubloff.com (case-mismatch), Listings@MyChicagoREsource.com (recurring). |
| 1160+ | **0** | **N/A** | **Dropped from rotation** (not in cycles 1160-1176 run logs). |
| **1177** | **0** | **29** | **Briefly re-added for cycle 1177** (in SOURCES list), produced zero verified leads. |
| 1178+ | **0** | **N/A** | **Not in cycle 1178+ scripts.** Effectively paused by the system. |

### Diagnosis
**Source is in terminal decline.** fastexpert_realtor has shown consistent degradation since cycle 1135:
1. **Name/email mismatches are systemic**, not random. "Kristi Goldstein" → `Todd.Merritt@ccm.com` indicates a data extraction bug where the scraper associates the wrong email with the wrong agent record, OR the source website has restructured its data.
2. **Case-mismatch patterns** suggest the scraper is pulling data from directory listings where the display name and contact email come from different page elements.
3. **Recurring junk domains:** `ccm.com`, `MyChicagoREsource.com`, `kw.com` (law firm, not personal email) appeared repeatedly across cycles.
4. **Duplicate contamination:** Every entry in cycle 1177 was a duplicate — the source has a small/fixed dataset that gets exhausted.
5. **Low prospect pool:** Only 82 fresh prospects (vs. 540 for six_state_scraper), shrinking each cycle.

### Recommendation: **PAUSE** (do not replace yet)

| Action | Priority | Detail |
|--------|----------|--------|
| Keep paused (current state) | **HIGH** | Already effectively paused since cycle 1178. |
| Do NOT invest in fixing | **HIGH** | Source data appears structurally degraded (mismatches are systematic, not random). |
| Evaluate replacement source | **MEDIUM** | If real estate agent leads still needed, explore alternatives (state REALTOR directories, MLS public data, Zillow agent profiles). |

---

## Other Low-Yield Sources to Monitor

| Source | Verified | Rejection | Concern | Action |
|--------|----------|-----------|---------|--------|
| **health-scout** | 1/100 (99%) | **HIGH** | Many placeholder names ("Pod Casts", "The Gastro", "Ahm Ad"). GitHub-sourced entries. | **Monitor.** Add garbled-name blocklist (flagged in cycle1177_analysis.md as pending). |
| **cslb_contractors** | 3/100 (70%) | **MODERATE** | Bad email domains (.org, .gov). Consistent 3-lead yield. | **Continue.** 70% rejection acceptable at this yield. |
| **lslbc_la_contractors** | 3/100 (70%) | **MODERATE** | Bellsouth/att junk. Consistent 3-lead yield. | **Continue.** Same as cslb. |
| **npi_atlanta** | 3/100 (70%) | **MODERATE** | Placeholder names and empty state fields. | **Monitor.** Empty state fields need enrichment quality pass. |

### Sources NOT in Cycle #1177 Worth Watching
- **atlanta_church_staff** — Excluded from cycle 1177 SOURCES but historically produced valid pastor leads. Could be replacement for six_state_scraper if the latter can't be fixed.
- **npi_clovis / npi_visalia / npi_fresno_metro** — Nurse sources, low priority but consistently yield 1-3 leads when deployed.
