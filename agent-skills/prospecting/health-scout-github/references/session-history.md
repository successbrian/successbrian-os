# Health Scout GitHub — Session Log & Reference

Accumulated session notes. SKILL.md carries the canonical methodology; this file
preserves session-specific detail for audit and reproduction.

---

## Session: Aug 31 2026 — GitHub Rate Limit + Apostrophe Fix

### What happened
Ran `health-scout-nov13-fixed.py` → 0 inserts. All candidates were duplicates.
Ran `health-scout-fresh-github-run.py` (40 queries) → hit GitHub 403 rate limit
at query 16, zero inserts for remaining 24 queries.
Switched to `health-scout-focused-run.py` (15 queries) → 7 inserts:
- Warren Bebbington <warrenbebbington88@gmail.com> (cgm data export python)
- Robert Henschel <robert.henschel@gmx.net> (cgm data export python)
- Matt Goodlin <matthew.goodlin12@gmail.com> (cgm data export python)
- Ivan Valkou <ivalkou@gmail.com> (nightscout api client)
- Kristian Wendel-haga <kristian-dev@tannkost.com> (nightscout api client)
- Andrea Monastero <andrea.monastero@primapower.com> (nightscout api client)
- Andrea Monastero <amonster.dev@gmail.com> (nightscout api client)

### GitHub rate limit behavior
- GitHub unauthenticated search: 8 req/min
- Hard 403 after ~16 queries in quick succession
- Commits API is separate and continues working during the 403
- Fix: batch at 15 queries max, 8s sleep between each

### Apostrophe SQL crash (Kerri O'shea)
The `health-scout-nov13-fixed.py` was labeled "fixed" but used os.popen
double-quote shell wrapper. `O'shea` → `syntax error at or near "shea"`.
Root cause: double-quote shell wrapper does NOT protect apostrophes in SQL.
Fix: psycopg2 parameterized queries only.

### Verified working template
`health-scout-focused-run.py` — use as the base for future runs.
Copy to `/tmp/health-scout-run.py`, edit NOVEL_QUERIES, run.

---

## Session: Aug 29 2026 — GitHub Only, Apple Podcasts Dead

### What happened
Ran Aug 29 fresh-run template (35 frontier terms + 30 GitHub queries) →
Apple Podcasts: 1,032 candidate emails, 0 inserts (all duplicates of Aug 28/29 runs)
GitHub commits: 9 inserts (all fresh)
SearXNG: 61 URLs scraped, 0 inserts (blocked by name-match gate)

### Key finding
Apple Podcasts fully saturated across all 47 terms tested.
GitHub commit pipeline is the ONLY productive fresh source.
Rule: skip Apple Podcasts entirely, allocate full time budget to GitHub.

### noreply email handling
`users.noreply.github.com` emails (format: `ID+USERNAME@users.noreply.github.com`)
are valid forwarding addresses. De-anonymize by:
1. Extract username (strip `ID+` prefix)
2. `GET https://api.github.com/users/{USERNAME}`
3. Check `email` / `public_email` fields
4. If null, use noreply as best available

### Novel angles confirmed productive (Aug 29)
- `hypoglycemia alert system` → Kerri O'shea (then crashed on apostrophe)
- `pregnancy glucose monitoring` → Aditya Danturthi
- `diabetes referral system` → Pranjall Kumar

---

## Session: Aug 28 2026 — Apple Podcasts Breakthrough

### What happened
Discovered Apple Podcasts Search API + RSS feed scraping.
15 original terms yielded 15 verified health-coach leads.
Second same-day run: 14/16 leads were duplicates.

### Apple Podcasts saturation pattern
Original 15 terms: fully saturated after first run.
Extended 12 terms: 6-10 fresh leads second run.
All 27 terms: saturated by Aug 29.
Apple Podcasts is now dead for health-scout — do not run.

### Effective search terms (now saturated)
GLP-1 weight loss podcast, Ozempic doctor podcast, Mounjaro weight loss doctor,
blood sugar health podcast, inflammation weight loss doctor, GLP-1 nutritionist podcast,
semaglutide doctor, tirzepatide weight loss coach, diabetes weight loss coach,
menopause weight loss podcast, GLP-1 menopause, GLP-1 weight loss doctor,
bloating blood sugar podcast, GLP-1 weight loss journey, insulin resistance weight loss

### Credential regex bug (Aug 28 — FIXED)
`CRED_RE` without word boundaries matched inside legitimate names:
ND→Li (Lindsey), HC→Arbald (Archibald), DC→Anderon (Anderson), PA→Tricia (Patricia).
Fix: add `\b` word boundaries to all single-token abbreviation patterns.

---

## Session: Aug 27 2026 — Brave Search + Direct Scrape

### What happened
SearXNG antibot triggered, Reddit login-walled, Twitter rate-limited.
Brave Search HTML is SSR-broken in cron mode (SvelteKit JS-shell).
Proven working: direct site scrape of curated health-coach list.
Fallback: Apple Podcasts RSS (discovered Aug 28).

### Verified health-coach sites
strongwithsarah.com, thewomansbodycoach.com, nottinghampersonaltrainer.com,
theglpcoach.com, balancebylea.com, kellyepowers.com, hopkinsmd.com, leggday.com,
drmowll.com, bluewatermednw.com, jennypena.com, drhyman.com, mercola.com,
drwilliamli.com, masteringdiabetes.org, tidepool.org, diatribe.org,
glp-1.com, drannacabeca.com, thebloodsugardiet.com, drfranklipman.com,
hvmn.com, bodybio.com

---

## Prioritized Query List (unsaturated as of Aug 31 2026)

Highest-potential queries still producing fresh leads:
1. `cgm data export python` — 3 inserts, high developer activity
2. `nightscout api client` — 4 inserts, active CGM ecosystem
3. `bpc-157 tracker app` — 0 inserts in test but peptide niche real
4. `senolytic supplement tracker` — 0 inserts, longevity space active
5. `nad nmn tracker health` — 0 inserts, longevity space active
6. `gut liver axis metabolism` — 0 inserts, emerging research angle
7. `dexcom glucose csv import` — 0 inserts, high developer need

Next frontier categories to generate queries for:
- Peptide therapy / BPC-157 / TB-500
- Mitochondrial health / NAD / senolytics
- Gut-liver axis / postbiotics / butyrate
- Continuous glucose monitor data export / visualization
- Insulin sensitivity calculators (Matsuda, HOMA-IR, QUICKI)
- Glucose variability / time-in-range apps
- Cortisol/glucose interaction / HPA axis
- Pregnancy gestational diabetes trackers

---

## Verified Leads Database (Aug 2026)

All inserted with source='health-scout', status='new', tags=['health','glp1','metabolic'].

### Aug 31 batch (7 leads)
- id 281630131 Warren Bebbington <warrenbebbington88@gmail.com>
- id 281631132 Robert Henschel <robert.henschel@gmx.net>
- id 281631133 Matt Goodlin <matthew.goodlin12@gmail.com>
- id 281632149 Ivan Valkou <ivalkou@gmail.com>
- id 281632150 Kristian Wendel-haga <kristian-dev@tannkost.com>
- id 281632151 Andrea Monastero <andrea.monastero@primapower.com>
- id 281632152 Andrea Monastero <amonster.dev@gmail.com>

### Aug 30 batch (9 leads)
- 9 GitHub leads from: nightscout cgm, glucose alarm app, openaps diabetes, etc.

### Aug 29 batch (9 leads)
- 9 GitHub leads from: hypoglycemia alert, pregnancy glucose monitoring, etc.

### Aug 28 Apple Podcasts batch (15 leads)
- Sara Moreira, Cindi Stickle, Carrie Schrader, Kelsey Wickenhauser,
  Kristen Noriega, Dr. Meg Mill, Anita Roussel, Elizabeth McGann,
  Rob DiMedio, Stephanie Crassweller, Chanel Stuck, Lara Frendjian,
  Bria Gadd, Lacy Lain, Lise Lively
