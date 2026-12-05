# Blog Scout Session — Sep 19, 2026 (API Blackout, Updated)

## Source State
ALL sources dead or rate-limited:

| Source | Status | Yield |
|--------|--------|-------|
| Reddit API | BLOCKED (403) | N/A |
| Mastodon ALL instances | 403 (confirmed still dead) | N/A |
| GitHub API | 403 after 2 requests | 0 |
| HN Algolia profiles | 0/60 emails (Sep 17: 0/25, Sep 18: 4/110) | 0% |
| HN story pages | 0/8 mailto links (Sep 18: 2/8) | 0% |
| HN Algolia story search | WORKING (primary source) | 78 stories across 10 queries |
| Blog about pages (BloggersPassion, DaringGourmet) | Accessible | 1 NEW (Dmitry) |
| Blog about pages (SM, Sallys, Kitchn) | Cloudflare-blocked | N/A |
| FlavioCopes, Arnon.dk | 406/no content | N/A |
| Podcast RSS | 1/7 valid (junk domains for rest) | ~14% |
| Web search | Ineffective (dictionary results) | N/A |

**Primary source this session**: HN Algolia story search + blog about page extraction for NEW prospects not already in DB (13,176+ records).

## Prospects Found This Session (Sep 19)

### CONFIRMED (real person, verified email)
1. **Dmitry Dragilev** <dmitry@criminallyprolific.com> — criminallyprolific.com/contact. HN story "I Grew My Blog from 700 to 3000 Email Subscribers". Multi-exit founder, sold 4 companies to Google/Semrush/Adobe. id=290684398, status=enriched.
2. **Rob Ryan** <rob@robryan.me> — HN profile email (karma=6296). Affiliate marketing blogger, HN story "Why Every Affiliate Marketing Business Can Benefit From PPC". @RobRyan Twitter, robryan.me Ghost blog. id=290684608, status=enriched.

### UNCERTAIN (needs verification)
3. **Moore Doe** <hn@mooreds.com> — HN profile email (karma=95735). HN story SEO consulting. HN about has NO display name; site is "Moore Consulting". Name uncertain — "Moore" may be surname only. id=290684607, status=needs_verification.

### ALREADY IN DB (checked, confirmed duplicates)
- Anil Agarwal, Bhavesh Jadhav, Rahul Kuntala, Yash Jain, Diya Makwana, Nirmala Santhakumar (BlogersPassion)
- Kimberly Killebrew (DaringGourmet)
- Jason Kottke, Deb Perelman, Flavio Copes, Marek Dlugos

## Key Learnings
1. **HN profiles have EMAIL but no NAME** — `mooreds` and `robryan` had emails in HN profiles but no display names. Derive names from Twitter/GitHub/domain, flag as needs_verification.
2. **HN story-page mailto DEGRADED further** — Sep 18 yielded 2/8, Sep 19 yielded 0/8. HN Algolia story search is now sole primary HN method.
3. **HN Algolia profiles 0/60** — confirmed dead. 0/25 (Sep 17), 4/110 (Sep 18), 0/60 (Sep 19).
4. **Over-strict script validation filters valid prospects** — scripts rejecting @company-domain emails miss valid prospects (BlogersPassion team).
5. **All 6 known high-yield about pages already in DB** (13,176+ records) — new prospects must come from HN story search + about pages for less-known bloggers.
