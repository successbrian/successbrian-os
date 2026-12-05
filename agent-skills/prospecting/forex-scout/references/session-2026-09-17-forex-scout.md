# Forex Scout Session — Sep 17 2026

## Results
- **5 new prospects** via iTunes Podcast RSS `<itunes:owner>` email extraction
- DB count: 3,395 → 3,412 (forex-scout source)
- All 5 from iTunes Podcast RSS — the ONLY productive source this cycle

## New Prospects
| ID | Name | Email | Source |
|----|------|-------|--------|
| 290637002 | Barry Burns | barry@topdogtrading.com | Top Dog Trading podcast |
| 290637003 | Rande Howell | rande@mytradersstateofmind.com | Top Dog Trading co-host |
| 290637004 | Ryan Mallory | ryan@shareplanner.com | Swing Trading the Stock Market |
| 290637005 | Lance Breitstein | lance@theonelanceb.com | TheOneLanceB Trading |
| 290637006 | Phil Newton | phil@antivestor.com | AntiVestor podcast |

## Source Status (Sep 17 2026)
- Reddit r/Forex: ❌ DEAD (403 Cloudflare)
- Twitter/X: ❌ DEAD (401)
- YouTube: ❌ DEAD (JS-walled)
- HN Algolia: ⚠️ 2,379 Show HN hits but story_text empty, dates 2020-2025 — no fresh founder content
- iTunes Podcast RSS: ✅ WORKING — initial `forex trading` search saturated, broadened to `scalping trading`/`swing trading strategy`/`eurusd trader` for fresh results
- GitHub API: 18/60 rate limit remaining (not needed this cycle)

## Key Techniques Validated
1. **iTunes term broadening**: When `forex trading` emails saturate, switch to niche terms (`eurusd trader`, `scalping trading`, `swing trading strategy`) — yields fresh podcasts with real-name hosts
2. **RSS body name cross-reference**: When API/HN profiles lack names, parse RSS feed body text for host full names. Episode descriptions often contain "FirstName LastName from Show Name" patterns. Critical for "Rande" → "Rande Howell" resolution.
3. **Podcast RSS saturation**: Initial iTunes searches return mostly duplicates. Broadening terms is required before declaring saturation.

## HN User API Pattern
HN Algolia user API (`/api/v1/users/{username}`) returns `username`, `about`, `karma` but almost NEVER returns `name` field for forex-scout accounts. All 20 profiles checked had empty name fields. Do NOT rely on HN user API for name resolution — use GitHub commit emails or RSS body cross-reference instead.
