# Blog Scout Session — Sep 4, 2026: Saturation & New Methods

## Summary
Ran blog-scout cron job. GitHub repo-based search (primary method since Aug 2026) is now **saturated** — 0 new prospects from 50 repos across 10 queries. GitHub user search (bio-based) yielded 0 prospects. Two new methods proved effective.

---

## Method Effectiveness Matrix

| Method | Result | Notes |
|--------|--------|-------|
| **GitHub repo search** (topic:personal-blog, blogging for beginners, etc.) | ❌ 0 new | All 50 repos already harvested in earlier Sep runs |
| **GitHub user search** (`blogger in:bio`, `blog in:bio`, `content creator in:bio`) | ❌ 0 new | 45 profiles checked; most users don't set public email |
| **Author/Team page extraction** (BloggersPassion.com) | ✅ 6 verified | Names + emails from `/about/` + `/contact/` pages |
| **HN post extraction** (Offer HN post) | ✅ 1 found | NatashaTheRobot → natasha@natashatherobot.com |
| **Reddit /r/Blogging** | 🚫 Blocked | JS challenge / bot detection |
| **WordPress.org support forums** | ❌ 404 | Search URL structure changed |
| **Google / Bing / DuckDuckGo** | 🚫 Blocked | Bot detection / dictionary results |
| **SearXNG web search** | ❌ Poor relevance | Returns dictionary/wiki pages |
| **alltop.com** | ⚠️ Pivoted | Now prediction market site |

---

## New Effective Techniques

### 1. Author/Team Page Extraction (BloggersPassion)
**Target:** Authority blogging sites with public team pages
**Pattern:**
1. Navigate to `/about/` or `/team/` page
2. Extract mailto: links via browser console: `Array.from(document.querySelectorAll('a[href^="mailto:"]')).map(a => a.href)`
3. Extract names from nearby headings/alt texts: `Array.from(document.querySelectorAll('img[alt]')).map(img => img.alt)`
4. Cross-reference names with emails (position matching or explicit pairing in HTML)

**Results:** 6 team members confirmed (Anil, Bhavesh, Rahul, Yash, Diya, Nirmala) with @bloggerspassion.com emails.

**Sites to replicate:** ProBlogger, CopyBlogger, SmartPassiveIncome, NicheHacks, BloggingWizard.

### 2. HN Post Extraction
**Target:** "Ask HN" / "Show HN" / "Offer HN" posts where bloggers share contact info
**Pattern:**
1. Search HN for blogging-related posts
2. Look for emails in post body or comments (e.g., "email me at X")
3. Visit author's site/profile for full name
4. Insert with source_method: `hn-post-extraction`

**Result:** Found `natasha@natashatherobot.com` from Offer HN post about iOS app development.

---

## Saturation Indicators
- GitHub repo search `topic:personal-blog` + blog-intent terms → 0 new after ~500 repos harvested in Sep
- Need **fresh query frontier**: `topic:newsletter`, `topic:static-site-generator`, `topic:headless-cms`, `topic:digital-garden`, `topic:personal-website`
- Consider **author-centric** over **repo-centric** search

---

## False Positive Handling
- **"Autonomous Engine"** / `bot@wealthautomater.ai` slipped through initial filter
- Caught by: `is_valid_email` check for `bot@` substring (in v3 filter module)
- Cleanup: DELETE email, NULL primary_email (person row retained due to FK constraint)

---

## Recommendations for Next Runs
1. **Priority 1:** Author/team page extraction on 5+ authority blogging sites
2. **Priority 2:** HN "Ask HN" monitoring for blogging questions with contact info
3. **Priority 3:** Rotate GitHub queries to fresh topics (newsletter, digital-garden, headless-cms)
4. **Avoid:** Reddit, Google, Bing, DuckDuckGo — require residential proxies
5. **Consider:** Substack API for author profiles when handle known

---

## DB State (Sep 4, 2026)
- Total blog-scout prospects: **12,670**
- Inserted today: **139**
- @bloggerspassion.com emails: **14** (6 unique team members)