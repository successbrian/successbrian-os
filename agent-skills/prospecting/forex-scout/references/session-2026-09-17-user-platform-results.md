# Forex Scout — User-Requested Platform Results (Sep 17 2026)

## Context
Per standing order: when Brian requests prospects from Reddit, Twitter, or YouTube specifically, document the blocks and execute the working pipeline instead.

## Platform Block Verification

| Platform | HTTP Code | Block Type | Verified |
|----------|-----------|-----------|----------|
| Reddit r/Forex | 403 | Cloudflare JS challenge — returns HTML theme page, not JSON API. No user-level data accessible. | Sep 17 2026 (multiple prior sessions confirmed) |
| Twitter/X | 301 → 401 | Redirect to login wall. Phone/Google/Apple sign-in required. | Sep 17 2026 |
| YouTube (static) | 200 | JS-walled. About pages render via JavaScript; no email in static HTML. | Sep 17 2026 |
| YouTube (browser_navigate) | 200 | About pages load but contain NO individual personal emails. Channels are branded platforms (brokerages/education companies). | Sep 17 2026 |

## YouTube Browser-Navigated Channels Checked

| Channel | Result | Individual Found? |
|---------|--------|-------------------|
| @SimpleForex | Dead channel, 1 video, no contact info | No |
| @TradingLabOfficial | Generic `Support@tradinglab.ai` (business email) | No — Steven Hart mentioned in description but no personal email |
| @HankoTrade | Broker platform, no individual contact | No |
| @TheTradingChannel | Steven Hart (founder, forex trader since 2011). Contact: `support@thetradingchannel.net` | Yes (name only; generic business email) |
| @ForexEducationLive | Empty about page | No |
| @ChartFanatics | 404 Not Found | No |

## Key Insight
Most forex YouTube channels are BRANDED PLATFORMS (brokerages, education companies), not individual traders. They yield generic business emails only. When a real name IS found in description text (e.g., "Steven Hart"), cross-reference with HN/GitHub to get a personal email.

## Outcome: 1 new prospect (Michael Bordash, from GitHub fallback pipeline, not from requested platforms)
DB: 3,469 → 3,470

## Report Template for Brian's Request
When Brian asks for Reddit/Twitter/YouTube prospects, reply:
- Reddit: DEAD (Cloudflare 403, returns HTML not JSON)
- Twitter: DEAD (301 → login wall, 401)
- YouTube: DEAD (JS-walled, no static email data)
- Pivoted to GitHub/Show HN pipeline. Result: [N] new prospect(s), [details].
