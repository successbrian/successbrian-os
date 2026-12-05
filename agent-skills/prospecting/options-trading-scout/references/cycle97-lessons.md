# Cycle 97+ YouTube Video-Description Sweep — Lessons Learned

## What Worked (Aug 27, 2026)

**YouTube API key**: `AIzaSyBzPwx4k4FD2lx_7-I7tZF-LXc5Mo7OdE4` — working, 550K+ results for "options trading"

**Primary approach**: Search VIDEOS (type=video) not channels. Video descriptions contain sponsorship/collab/business-inquiry emails that channel About pages hide behind CAPTCHA.

**Pagination**: 3 pages × 50 videos = 150 videos per search term. Cycle 97 used only 1 page (cap=25). Pagination finds niche creators not on first page.

**Search terms that yield individual traders**:
- "monthly income options" → 5 of 9 cycle 97 hits
- "options trading for beginners" → 3 of 9 hits
- "covered call writing" / "wheel strategy options trading" / "theta gang strategy" / "selling options premium" — steady producers
- "options trading canada" / "options trading uk" / "asx options trading" — regional diversity

**Brand filtering is ESSENTIAL**: ~60% of YouTube "options" channels are brands/communities, not individual traders.

**Blocklist (confirmed noise)**:
- Channel names: "the plain bagel", "social proof", "black girl stocks", "stock dads", "kelvin learns investing", "financial gk", "bwb consulting", "kamikaze cash", "trade with me", "the smart option seller", "income options trading", "lenidy", "investment gains", "options pilot", "more money less problems", "the trading crew", "upswing", "project option", "simpler trading", "market rebellion", "tastylive", "tastytrade", "warrior trading", "the chart guys", "rayner teo", "humbled", "ben felix", "the motley fool", "graham stephen", "the financial diet", "two minute papers", "andre jikh", "mark tilbury", "chris sain", "ryan scribner", "dontez akram", "lander schlessinger", "karson gaule", "brad finn"

**Email blocking patterns (confirmed noise)**:
- `*@sentry.*` (error tracking)
- `*@wixpress.*` (Wix hashed internal)
- `*.png`, `*.jpg`, `*.jpeg`, `*.gif`, `*.svg` (image asset names)
- `user@domain.com` (placeholder)
- `info@`, `support@`, `contact@`, `noreply@`, `hello@`, `team@` (generic)
- `*flags@` (image assets)
- `api-services-support@` (AWS internal)
- `*@amazon.com$`, `*@google.com$` (corporate)
- `*ingest.us.sentry.io` (Sentry)

**Name recovery priority**:
1. Channel title → if looks like "FirstName LastName" (2-4 capitalized words, no brand tokens)
2. Website meta tags: `<meta name="author">`, `<meta property="og:author">`, JSON-LD `"@type":"Person"`
3. Email local-part parsing: `first.last@`, `first_last@`, `camelCase`

**Name-email matching**: Require first name or last name to appear in email local-part (prevents "Crypto Portfolio <commercial@gmail.com>" mismatches).

## What Failed / Pitfalls

**YouTube API rate limit**: 429 after ~200 requests. Add `time.sleep(0.3)` between search calls. Respect quota.

**Email parse false positives**: 
- "Biz Sagarsinha" from `biz.sagarsinha@gmail.com` (channel "Sagar Sinha" was correct)
- "Dariusjamal Invest" from `dariusjamal.invest@gmail.com` (channel "Darius Jamal" was correct)
- Fix: Prefer channel title over email parse when both available.

**Brand names masquerading as person names**:
- "Education Jack Media" (channel with unicode math-font chars)
- "Entrepreneur Investor" (brand)
- "Crypto Portfolio" (brand, channel "Edward Kay")
- "Jitendra Kumar" from `hi@pushkarrajthakur.com` (podcast channel, email mismatch)
- "Karlton Dennis" from `ryan@taxalchemy.com` (channel name ≠ email person)
- Fix: `looks_like_person_name()` must reject tokens like "education", "entrepreneur", "crypto", "portfolio", "media", "investor"

**Reddit / Twitter scraping**: Currently yield 0. Reddit returns HTML (anti-bot), nitter instances offline. Not worth effort for now.

**Direct curl to known sites**: Only 1 new prospect (Andrei Jikh — already in DB). Sites use JS/contact forms, not plain emails.

## DB Insertion Pattern

```sql
INSERT INTO people.people (first_name, last_name, source, tags, status, primary_email)
VALUES ('First','Last','options-scout',ARRAY['options_trading'],'new','email@x.com') RETURNING id;

INSERT INTO people.emails (person_id, email, source) VALUES (<id>,'email@x.com','options-scout')
ON CONFLICT (person_id, email) DO NOTHING;
```

**Enrichment loop race**: Live enrichment flips `new → enriched` in <2 min. Verify on STABLE invariants:
- `count(*) WHERE source='options-scout' AND id BETWEEN <min> AND <max> AND primary_email IS NOT NULL`
- `count(*) FROM people.emails WHERE person_id BETWEEN <min> AND <max> AND source='options-scout'`
- `count(*) WHERE 'options_trading' = ANY(tags)`

**Dedup strategy**:
1. Email IN() batch check against `people.emails` (indexed, <1s)
2. Name dedup: `source='options-scout' AND LOWER(first_name)=... AND LOWER(last_name)=... AND 'options_trading' = ANY(tags)`
3. Insert with `ON CONFLICT (person_id, email) DO NOTHING`

## Valid Prospects Inserted This Run (IDs 271217794-271217801)

| ID | Name | Email | Source | Status |
|----|------|-------|--------|--------|
| 271217794 | Sagar Sinha | biz.sagarsinha@gmail.com | youtube | enriched |
| 271217796 | John Mitchell | mitchellfinancialcoaching24@gmail.com | youtube | enriched |
| 271217797 | Saheli Chatterjee | saheli.chatterjee.165@gmail.com | youtube | enriched |
| 271217799 | Jennifer Lammer | jennifer@diamondnestegg.com | youtube | enriched |
| 271217800 | Darius Jamal | dariusjamal.invest@gmail.com | youtube | enriched |
| 271217801 | Marcos Milla | marcosmillabusiness@gmail.com | youtube | enriched |

**Total**: 6 valid, 5 invalidated (brand/name mismatches), 11 net fresh from 13 candidates.

## Next Cycle Recommendations

1. **Add name-email match filter** to script (first/last name must appear in email local-part)
2. **Expand brand blocklist** with newly discovered brand channels
3. **Add pagination** (already in scout_youtube.py — 3 pages)
4. **Try YouTube comment scraping** for additional emails (creators often reply with contact info)
5. **Re-run with rotated search terms**: "my options trading journey", "how i trade options", "options trading diary", "weekly options review", "options trading income update"
6. **Consider GitHub sweep** as secondary source (still productive for quant/bot developers)

## Files Created This Session

- `scripts/scout_youtube.py` — enhanced with pagination, DB dedup/insert, stricter brand filtering
- `scripts/multi_scout.py` — multi-source attempt (YouTube + Reddit + Twitter)
- `scripts/extra_scoop.py` — stricter YouTube narrow terms (rate-limited)
- `/tmp/youtube_options_prospects.json` — raw YouTube candidates
- `/tmp/multi_scout_prospects.json` — all-source candidates
- `/tmp/direct_curl_prospects.json` — direct site candidates