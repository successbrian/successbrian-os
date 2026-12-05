# Sep 16, 2026 — Author/About Page Extraction (PRIMARY FALLBACK)

## Context
All API sources unavailable/blocked: Reddit API 403, Mastodon all instances 403, GitHub rate-limited, web_search ineffective (returns dictionaries not forum content). Pivoted to PRIMARY FALLBACK per skill documentation.

## Results: 8 Prospects via Browser Navigation + Console Extraction

| Name | Email | Source URL | Role/Context |
|------|-------|-----------|--------------|
| Deb Perelman | deb@smittenkitchen.com | smittenkitchen.com/about/ | 16-yr food blogger, NYT bestselling author |
| Jason Kottke | jason@kottke.org | kottke.org/about/ | Kottke.org founder, 25 best bloggers per The Guardian |
| Anil Agarwal | anil@bloggerspassion.com | bloggerspassion.com/contact/ | Full-time blogger/SEO consultant, 20+ years |
| Bhavesh Jadhav | bhavesh@bloggerspassion.com | bloggerspassion.com/about/ | SEO Manager |
| Diya Makwana | diya@bloggerspassion.com | bloggerspassion.com/about/ | Social Media Manager |
| Nirmala Santhakumar | nirmala@bloggerspassion.com | bloggerspassion.com/about/ | Content Writer |
| Rahul Kuntala | rahul@bloggerspassion.com | bloggerspassion.com/about/ | Lead Content Writer |
| Yash Jain | yash@bloggerspassion.com | bloggerspassion.com/about/ | Senior Writer & Content Editor |

## Issues Encountered & Fixed
1. **Bulk UPDATE...FROM promoted contact@ to primary_email** — Anil Agarwal had `contact@bloggerspassion.com` set as primary (role-prefixed). Fixed by deleting role email row and resetting primary to `anil@bloggerspassion.com`. See SKILL.md pitfall "Bulk UPDATE...FROM Promotes Role Emails."
2. **`no_contact_found` + NULL primary_email** — 6 of 8 had this known pattern. Fixed via the documented SQL pattern (UPDATE FROM people.emails).
3. **FK constraint on dedup** — `people.tasks` table blocked person deletion during dedup. Required 3-step pattern: tasks → emails → people.
4. **Duplicate person rows** — 3 duplicate Anil Agarwal rows from prior session inserts. Cleaned via email-row dedup.

## Verification
All 8 confirmed: status='enriched', primary_email populated, single email row each (duplicates cleaned).

## Browser Console Email Extraction Pattern Used
```javascript
// On about/contact pages:
Array.from(document.querySelectorAll('a[href^="mailto:"]')).map(a => a.href)
```
