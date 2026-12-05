# Cycle #185 — Psychology Today Pages 9-12 Rotation Harvest

**Date:** 2026-08-08 | **Heartbeat:** #185 | **10 deployed (#1886-#1895)**

## Source

Psychology Today Edina directory pages 9-12 rotation harvest. First systematic re-rotation since Cycles #169-#170 (~15 cycles ago).

## Scraping Method

Four browser sessions (`browser_navigate` to `?page=9`, `?page=10`, `?page=11`, `?page=12`), names extracted via `browser_console` with `document.querySelectorAll('a[href*="/us/therapists/"]')`, phones extracted via `Array.from(document.querySelectorAll('a[href^="tel:"]')).map(a => a.textContent.trim())`. Cross-reference via Python heredoc with last-name grep. Insertion via Python heredoc with 6-pipe reverse-scan.

## Results

| Metric | Value |
|--------|-------|
| Total cards across 4 pages | ~79 |
| Fresh candidates (last-name not in leads file) | 23 |
| Duplicates filtered | 56 |
| Rotation rate | ~29% |
| Leads deployed | 10 |

## Rotation Rate — TREND DISRUPTION (IMPORTANT)

Pages 9-12 showed ~29% rotation — significantly LOWER than pages 6-8 (~47% in #184). This BREAKS the previously-observed monotonic trend:

| Page Group | Rotation Rate | Cycle | 
|------------|--------------|-------|
| Pages 1-3 | ~16% | #182 |
| Pages 4-5 | ~25% | #183 |
| **Pages 6-8** | **~47%** | **#184** |
| **Pages 9-12** | **~29%** | **#185** |

**The trend is NOT monotonic.** The "deeper pages rotate faster" pattern from #182-#184 was an artifact of those specific page groups, not a universal law. Pages 9-12 broke the ascending pattern. This means future cycle planning cannot assume rotation rate increases with page depth — each page group must be evaluated independently.

## Deployed Leads

| # | Name | Credentials | Location | Phone | Key Trait |
|---|------|-------------|----------|-------|-----------|
| 1886 | Catherine Porthan | MA, LMFT | Edina 55424 | (612) 360-2539 | Solo LMFT, children through families |
| 1887 | Julie Weekley | MA, LP | Edina 55435 | (952) 248-4526 | Sandwich-generation caregiver specialist |
| 1888 | Dr. Erin Lawton | Psychologist | Edina 55435 | (651) 946-2601 | Solo psychologist |
| 1889 | John M Lampert | MA, LMFT | Edina 55435 | (612) 562-6918 | 1 Endorsed, Waitlist, male therapist |
| 1890 | Jessica Nelson-Mitchell | MA, LAMFT, LADC | Edina 55435 | (952) 592-9484 | DUAL CREDENTIAL: couples + addiction |
| 1891 | Michael Kosim | MA, MFT | Edina 55435 | (612) 230-7171 | 2 Endorsed, middle-age couples, male |
| 1892 | Stacia Hanson | MA, LP | Edina 55435 | (763) 703-4215 | PRACTICE FOUNDER: Lilium Center |
| 1893 | Richard Douglass | PhD, LP | Edina 55424 | (612) 324-4865 | NEUROPSYCH TESTING: Twin Cities Psych Testing |
| 1894 | Ben Powers | MA, LPCC | Edina 55435 | (952) 466-6904 | 1 Endorsed, LGBTQ+, male therapist |
| 1895 | Dr. Jackie LaPlant | PhD, LMFT | Edina 55435 | (612) 482-3587 | 2 Endorsed, PhD-level, Waitlist |

## Post-Deployment Integrity

- 0 seven-pipe entries
- First entry (#1326 Esther Vogelzang) unchanged
- 357 6-pipe entries (was 347, +10)
- Each new lead verified with exact count = 1
- Header updated to Cycle #185

## Strategy for #186

Pages 13-16 rotation harvest. No assumption about rotation rate — evaluate fresh.
