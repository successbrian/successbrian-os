# Health Scout — Apple Podcasts Session, Sep 18 2026

## Context
User requested 5-10 GLP-1/Ozempic/blood sugar/inflammation prospects from Reddit, Twitter, health forums. Cron mode — all social platforms blocked.

## Session Results

### Channels Tried

| Channel | Status | Leads |
|---------|--------|-------|
| Reddit | BLOCKED (login wall) | 0 |
| Twitter/X | BLOCKED (rate-limited) | 0 |
| Health forums | BLOCKED (bot detection/DNS) | 0 |
| Apple Podcasts API + RSS | Worked, saturated | 4 valid / 52 garbage |
| Oliabo cross-reference | 0 health leads not in DB | 0 |
| HN→GitHub | DEAD (0% yield) | 0 |
| Direct site scrape | BLOCKED in cron mode | 0 |

### Apple Podcasts Detail
- 15 niche search terms x 5 results = 75 podcasts queried
- 58 raw leads extracted from RSS feeds
- 52 garbage entries removed (corporate/PR entity names, generic info@ emails, non-health businesses)
- **4 valid health leads retained:**
  1. Dr Emily Cooper — info@diabesityinstitute.org (Diabesity Institute founder, GLP-1 era metabolic health)
  2. Dr Emily Cooper — info@coopermetabolic.com (secondary email, same person)
  3. Melanie Avalon — podcast@melanieavalon.com (Model Health Show host, metabolic health/fasting)
  4. Brigitte Mel — thepcosgirls@gmail.com (The PCOS Girls podcast, PCOS/hormonal health)

### Garbage Categories (52 entries cleaned)
- **"The PR" / Magic PR network** (36 entries): PR firm name passed name validation; RSS feeds exposed emails from unrelated businesses (roofing, plumbing, law, logistics)
- **Tatiana Fogt** (3 entries): Music website contacts, not health
- **Corporate brands**: Coach, fitness, wellness brand names passing as people
- **Generic admin@/info@/contact@ emails**: From non-health domains

### Key Pitfall: Corporate Entity artistName (NEW — Pitfall #31 in SKILL.md)
Apple Podcasts API returns PR firms and corporate entities as `artistName` that pass name validation. Their RSS feeds expose co-host/producer emails at unrelated businesses. See Pitfall #31 in SKILL.md for detection code and fixes.

### Existing GLP-1 Relevant Leads Already in DB
- Dustin Holston — info@theglpcoach.com (The GLP Coach founder, telehealth for GLP-1 users)
- Dave GLP — MounjaroMan@gmail.com (GLP-1 podcast)
- Laura GLP1Journey — laura.glp1journey@gmail.com (GLP-1 journey persona)
- Janice Blumer — support@glp-1.com (glp-1.com health coaching)

### Saturation Exit Protocol: TRIGGERED
All automated channels exhausted. Per protocol: escalation to Brian for manual research or Ask Gemini ecosystem collab. See health-forum-access-techniques skill Saturation Exit Protocol.

### Session Record
Written to `public.second_brain` (topic='Health Scout Sep 18 cron - SATURATION EXIT').
