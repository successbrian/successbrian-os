# Psychology Today Directory Scraping — Mental Health Pipeline (Cycle #111+)

**Status:** ✅ PROVEN — 349 leads recovered post-Cycle #127 data loss across Cycles #127-#160. Pages 1-30 deployed. Pages 31-34 untapped (~80+ above-carousel, ~100+ below-carousel). Pagination to **34 pages** confirmed (EXPANDED 33→34 #160). Page 29 FULL ROTATION confirmed (#160 — all #159 held reserves absent, 2nd 100% rotation after page 26 in #155). Page 30 FIRST ACTIVATION (#160 — dual-source deployment, 4 from rotation + 6 from first harvest). NEW CREDENTIAL TYPES (#160): 2nd ATR-BC in pipeline, 7-Endorsed dual-state LMFT, LPCC+LADC dual license #2, BPD/OCD specialist. **2nd FULL ROTATION confirmed (#160 — page 29), PAGE 30 FIRST ACTIVATION (#160).** See `references/cycle-155-page26-full-rotation.md`, `references/cycle-157-page28-first-activation.md`, `references/cycle-158-page28-completion.md`, `references/cycle-159-page29-first-activation.md`, and `references/cycle-160-page29-rotation-page30-first.md`.

The `people.people` mental health tag pool (21 rows) was fully exhausted by Cycle #110. Psychology Today's therapist directory provides a MASSIVE replacement pipeline — 600+ therapists in Edina alone, each with name, credentials, location, phone, and practice description. 9 pages per city, multiple adjacent cities.

## Technique (PROVEN — Cycle #111)

```
1. browser_navigate("https://www.psychologytoday.com/us/therapists/mn/edina")
2. browser_snapshot() — initial page load captures ~20 therapists
3. Extract from snapshot: name, credentials, location (ZIP), phone, specialty notes
4. browser_scroll(direction="down") — reveals additional therapists per page
5. Read full snapshot: read_file(path=snapshot_path, offset=N, limit=200)
   — The file path is printed in the snapshot output
6. browser_click on "Next" link or page "2" link for subsequent pages
   — 9 pages confirmed for Edina directory
```

## What Each Therapist Entry Provides

- **Full name** (link text, e.g., "Amanda Mulfinger")
- **Credentials** (StaticText after name, e.g., "Psychologist, PhD, LP")
- **Location** (ZIP code, e.g., "Edina, MN 55439")
- **Phone** (StaticText, e.g., "(952) 314-4879")
- **Endorsement count** (e.g., "17 Endorsed")
- **Practice description** (1-4 sentence bio)
- **Accepting clients status** (Waitlist / Not accepting / Evening Availability)

## Cross-Reference Pattern

Two approaches — use BOTH for thorough verification:

**Approach 1: Case-insensitive name grep (RECOMMENDED — catches cross-source duplicates):**
```bash
for name in "Carol Woodbury" "Anna King" "Raven LeFebvre"; do
    count=$(grep -ci "$name" /home/successbrian/gotbackup-agent-output/leads-found.md 2>/dev/null || echo 0)
    echo "${name}: ${count}"
done
```
Count=0 means FRESH. Count>0 requires context verification with `grep -ni`.

**Approach 2: Bold-name matching (stricter — may miss cross-source duplicates):**
```bash
for name in "Amanda Mulfinger" "John K Nash" "Jean Naymark"; do
    count=$(grep -c "|.*\\*\\*${name}\\*\\*" /home/successbrian/gotbackup-agent-output/leads-found.md 2>/dev/null || echo 0)
    echo "${name}: ${count}"
done
```

**⚠️ Always use Approach 1 first.** Approach 2 (bold-name matching) can miss therapists who were deployed from a different source with different credential formatting (see Cross-Source Duplicates pitfall). Case-insensitive name grep catches these — the follow-up `grep -ni` reveals whether it's a genuine duplicate or a summary-only mention.

## Entry Format for Psychology Today Leads

```
|||||| NNNN | **Full Name** | Credentials | Edina, MN ZIP | CYCLE NNN -- PSYCHOLOGY TODAY SCRAPE -- [DISTINCTIVE HOOK]. [Why Got Backup fits -- HIPAA data, practice size, specialty angle]. Phone: (xxx) xxx-xxxx. | Psychology Today / browser scrape |
```

## Adjacent City Expansion (Cycle #112+)

Psychology Today has separate directories for each city:
- `https://www.psychologytoday.com/us/therapists/mn/bloomington`
- `https://www.psychologytoday.com/us/therapists/mn/eden-prairie`
- `https://www.psychologytoday.com/us/therapists/mn/richfield`
- `https://www.psychologytoday.com/us/therapists/mn/saint-louis-park`
- `https://www.psychologytoday.com/us/therapists/mn/minneapolis` (massive pool)

Each city directory has its own pagination. The Edina page footer shows "600+" therapists — verify per-city counts on first load.

## Pitfalls

- **Snapshot truncation:** `browser_snapshot()` returns ~200 lines by default. Large pages are truncated — read the full file via `read_file` with the path shown in the snapshot output.
- **Waitlist/no-new-clients:** Some therapists are marked "Waitlist for new clients" or "Not accepting new clients." These are still valid Got Backup prospects (they have data to protect, just not accepting therapy clients). Include them.
- **Page count:** The Edina directory shows pages 1-9 with "..." continuation. Each page represents ~20 therapists. Plan for 9+ pages per city. **Updated Cycle #124:** Page 7 navigation bar confirmed pagination to page 11 — plan for at least 11 pages per city. **Updated Cycle #130:** Page 10 navigation bar confirmed pagination to page 14. Page 10 itself yielded 19 listing cards (10 above carousel + 9 below). Pages 11-14 are untapped. **Updated Cycle #134:** Page 13 navigation bar shows pages 1-17 — pagination has expanded by one page per cycle in recent runs (14→15→16→17 over #130-134). **Updated Cycle #137:** Page 14 navigation bar shows pages 1-18 — pagination continues expanding. **Updated Cycle #138:** Page 15 navigation bar shows pages 1-19 — continued expansion. **Updated Cycle #139:** Page 16 navigation bar shows pages 1-20. **Updated Cycle #141:** Page 17 navigation bar shows pages 1-21. **Updated Cycle #143:** Page 19 navigation bar shows pages 1-23 — pagination expanded by 2 pages (21 to 23) in two cycles. Psychology Today is actively adding therapists to the Edina directory. **Updated Cycle #145:** Page 20 navigation bar shows pages 1-24 — pagination continues expanding by 1 page per cycle in recent runs (23→24 over #144-145). **Updated Cycle #148:** Page 22 navigation bar shows pages 1-26 — pagination expanded by 2 pages (24→26 over #145-148). **Updated Cycle #154 (page 26):** Page 26 navigation bar shows pages 1-30 — pagination expanded by 1 page (29→30). **Updated Cycle #157 (page 28):** Page 28 navigation bar shows pages 1-32 — pagination EXPANDED by 2 pages (30→32) during the page 28 first activation. **Updated Cycle #158 (page 28):** Page 28 100% COMPLETE (above + below carousel across #157-#158). Pagination stable at 32. **Updated Cycle #159 (page 29):** Page 29 FIRST ACTIVATION. Pagination expanded 32→33. **Updated Cycle #160 (page 29-30):** Page 29 FULL ROTATION confirmed (2nd 100% rotation). Page 30 FIRST ACTIVATION. Pagination expanded 33→34. Psychology Today is actively adding therapists to the Edina directory. Pages 31-34 are untapped (~80+ above-carousel cards + ~100+ below-carousel cards). Plan for pagination to continue expanding. See `references/cycle-159-page29-first-activation.md` and `references/cycle-160-page29-rotation-page30-first.md`. **⚠️ Cycle #182 DIRECTORY RESTRUCTURING:** Pagination reset to 1-9 with "..." — the directory was restructured. The 34-page era is over. Old "page N" references no longer map to the same content. Rotation harvest strategy remains valid but page numbering is no longer comparable across the restructuring boundary. Still shows "600+" therapists. The new structure has ~20 cards/page with no below-carousel sections observed on pages 1-3. Beyond-carousel content may still exist on deeper pages — verify by scrolling. The "..." after page 9 indicates more pages exist but the total is unknown.
- **Phone numbers:** Psychology Today phone numbers are forwarding numbers, not direct lines. They still route to the therapist — mark as "Phone: (xxx) xxx-xxxx" rather than "direct line." **CYCLE #124 DISCOVERY:** Some therapists do NOT have a phone number listed at all — the `<a href="tel:...">` element is absent from their listing card. This appears to affect therapists at full capacity or with restricted visibility settings (confirmed: Madeline Colford #1291 with "Not accepting new clients," Lauren Becker #1289). Deploy these therapists anyway but mark as "[NO PHONE LISTED — Psychology Today profile does not display a contact number.]" Profile click-through may reveal a phone on their individual page, but this is costly at scale. Two no-phone entries in a single cycle is the first occurrence — expect this to recur.
- **⚠️ Phone extraction from snapshot is unreliable — use browser_console instead (Cycle #124):** Phone numbers can be truncated in `browser_snapshot()` output for therapists whose listing cards span multiple snapshot lines. Instead, extract all phones at once via `browser_console`:
  ```js
  Array.from(document.querySelectorAll('a[href^="tel:"]')).map(a => a.textContent.trim()).join('\n')
  ```
  This returns all phone numbers on the page in listing order — map them to therapist names by position. Also reveals which therapists have NO phone (they simply won't have a matching entry in the tel: list). Proven on Cycle #124 page 7: 18 phones extracted from 20 cards (2 missing = no-phone therapists).
- **⚠️ Cross-source duplicates (Cycle #113):** A therapist may appear on Psychology Today with DIFFERENT credentials than their DB entry. Sonja Benson appeared on Psychology Today Page 2 as "Psychologist, PhD, LP" but was already deployed as #1139 from the `people.people` DB as "Wellness Coach & Counselor." The count=1 grep hit was ONLY in the existing deployment entry — she's the same person captured by two different sources. Always cross-reference with `grep -ci` (case-insensitive) against the FULL name, not just bold-name matching. When count>0, verify context with `grep -ni` to determine if it's a real duplicate or a summary-only mention.
- **Page-to-page shifting (Cycle #113):** Mary Elizabeth Youngquist was listed as a "Page 1 remaining" prospect in the Cycle #112 strategy but appeared on Page 2 during Cycle #113 scraping. Therapists can shift between pages as Psychology Today reindexes. Always verify fresh candidates against the live page, not against the prior cycle's strategy list.
- **⚠️ Full-page rotation (Cycle #116, confirmed pages 5, 6, 7, 9, ZERO-OVERLAP confirmed #149, 100% ROTATION confirmed #155):** The ENTIRE page content can rotate between cycles — not just individual entries. Five therapists listed as "~5 remaining on Page 2" in Cycle #115 (Menger, Wolfgramm, McCormick, Schriger, Jewett) were completely absent from Page 2 in Cycle #116, replaced by an entirely different set of therapists. Page 9 repeated this pattern in Cycle #129 — only 3 of 15 candidates from the Cycle #128 preview appeared on the live page; 15+ entirely new therapists rotated in. **Cycle #149 confirmed the extreme case: Page 22 had ZERO overlap with the #148 snapshot. Cycle #154 confirmed 89% rotation on page 25 — 8 of 9 held names from #153 were gone, only Allison Bjork remained. Cycle #155 achieved the FIRST 100% ROTATION: page 26 had ZERO of the 10 held names from #154 — every single held reserve was absent.** Do NOT treat prior-cycle "remaining" lists as reliable. Always harvest whatever fresh names appear on the live page — the missing names will re-appear naturally on later pages or rotations. Prior-cycle held lists are useless when the page fully rotates.
- **Carousel-only names (no profile data):** Some names only appear in the sidebar/overflow carousel grid at the bottom of the page (images only — Kristin Daniels, Tonya Toutge, Kyle Slawson, Matt Johnson on Page 2). These have NO credentials, phone numbers, or practice descriptions visible. Skip them unless you click through to their individual profile pages (costly). Focus on the main listing cards which provide full data. **⚠️ CAROUSEL GRADUATE PATTERN (Cycle #130, confirmed #138):** A therapist who appeared as carousel-only (image, no data) on an earlier page can "graduate" to a FULL listing with credentials, phone, and practice description on a later page. Kyle Slawson was carousel-only on page 2 (no credentials, no phone) — in Cycle #130 he appeared as a full LPCC/MA/LADC listing on page 10 with complete profile data. Ashley Gulden was carousel-only since Cycle #130 — in Cycle #138 she appeared as a full PsyD/LP listing on page 15 with 5 Endorsed. When cross-referencing, a count=0 for a carousel name is expected (they were never deployed) — but ALWAYS check for name-only mentions in prior cycle summaries (e.g., "Kyle Slawson — carousel-only on Page 2") before concluding they're fresh. Their profile may have existed in the carousel for cycles before graduating to a full listing. When a carousel graduate appears, hold for the next cycle if the current cycle already has 10 candidates.
- **⚠️ Below-carousel listing group (Cycle #123 — Pages 6+):** Starting with page 6, listing cards can appear in TWO groups — above AND below the carousel grid. This structural pattern is now confirmed on BOTH pages 6 and 7 (Cycle #124). The initial `browser_snapshot()` only captures Group 1 (above carousel). Group 2 listings (below carousel) are invisible until you `browser_scroll(direction="down")` past the entire ~40-card carousel image grid and take a second snapshot. Page 6 had 11 above + 8 below = 19 total. Page 7 had 11 above + 9 below = 20 total. In the full snapshot text, Group 2 listings appear roughly 400-500 lines after Group 1. ALWAYS scroll past the carousel on every page before finalizing the candidate list — pages 8-11 almost certainly share this structure. The pagination bar confirms you've reached the end of all listing cards.
- **Cross-page duplicate overlap (Cycle #117):** A therapist deployed from an earlier page (e.g., page 2) can reappear on a later page (e.g., page 3) as Psychology Today rotates its directory. Larry Johnson (#1214, Cycle #116 page 2), Mike Skinner (#1197, Cycle #115 page 2), and Teresa Selah Riley (#1208, Cycle #116 page 2) all appeared on page 3 during Cycle #117 scraping. Cross-reference EVERY candidate before deploying — even on a "fresh" page. The batch grep pattern catches these automatically; never skip it.
- **Web search is ineffective for individual therapist lookup:** Generic web_search queries like "Psychology Today Edina MN therapist [name]" return generic Psychology Today landing pages, not individual profiles. Browser navigation directly to the directory pages (`browser_navigate` to `?page=N`) is the ONLY reliable method for harvesting therapist data at scale.
- **Page 2 URL pattern:** Append `?page=2` to the base URL: `https://www.psychologytoday.com/us/therapists/mn/edina?page=2`. Page numbers go up to 9. The pagination bar appears at the bottom of each page with clickable page links.
- **⚠️ Same-day prior-cycle detection (Cycle #115):** The heartbeat can run multiple times in one day. Before deploying, check if a prior same-day run already deployed leads with the cycle number in the header. If `leads-found.md` header says "Cycle #114" but leads tagged "CYCLE 114" are already present, you're running Cycle #115 — increment the cycle number. Verify by reading the header + checking the last ~5 deployed lead tags. Do NOT deploy leads with an already-used cycle number — the cycle summary and numbering will collide.
