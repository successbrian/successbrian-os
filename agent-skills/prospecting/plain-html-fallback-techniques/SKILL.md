---
name: plain-html-fallback-techniques
description: Extract leads from JS sites via privacy pages and sitemaps.
version: 1.0.0
author: Altair / SuccessBrianOS
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Plain-HTML Fallback Techniques for Lead Scouts

## When to Use

You're a lead scout agent. You `curl` a target site and get an empty page, a login wall, or `<div id="root">` with no content. The site is JS-rendered. Instead of giving up, use these techniques.

## Technique 1: GDPR/CCPA Privacy Policy Mining ★★★★

**Why it works:** GDPR (EU) and CCPA (California) require businesses to list a contact email in their privacy policy. These pages are often plain HTML or server-rendered — even when the main site is a JS SPA — because they're rarely updated and don't need interactivity.

**Predictable paths to try:**
```
/privacy/
/privacy-policy/
/privacy-notice/
/bma-privacy-notice/
/terms/
/terms-of-use/
/terms-of-service/
```

**Extraction command:**
```bash
curl -sL -A 'Mozilla/5.0' --max-time 8 "https://DOMAIN/privacy/" \
  | grep -oP '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}' \
  | grep -vi 'example\|test\|2x\|\.png\|\.jpg\|\.css\|\.js\|schema\|w3\|google\|cloudflare\|wordpress\|recaptcha\|gstatic\|jquery\|gravatar\|host\|server' \
  | sort -u | head -5
```

**Proven:** Jason Stapleton's `support@jasonstapleton.com` extracted from `/privacy/` while his main site returned empty HTML (Aug 2026).

## Technique 2: Sitemap/Robots.txt Probing ★★★

**Why it works:** Many JS-rendered sites still serve plain-XML sitemaps and plain-text robots.txt. Use them to discover what pages exist, then target the ones most likely to be plain HTML (privacy, terms, blog archives).

**Step 1 — Check if domain is reachable at all:**
```bash
curl -sL -A 'Mozilla/5.0' --max-time 8 "https://DOMAIN/robots.txt" | wc -c
# If >50 bytes, domain responds to curl — proceed
```

**Step 2 — Get sitemap to discover page structure:**
```bash
curl -sL -A 'Mozilla/5.0' --max-time 8 "https://DOMAIN/sitemap.xml"
```

**Step 3 — Look for high-value paths in the sitemap:**
- `privacy`, `terms`, `legal` → GDPR mining (Technique 1)
- `about`, `contact` → possible plain-HTML contact pages
- `blog`, `post-sitemap` → author bylines, RSS feeds

**Proven:** Rob Booker (robbooker.com) and Timon Weller (forexstrategieswork.com) sitemaps accessible Aug 2026 despite JS-rendered main pages.

## Technique 3: Platform Username Extraction ★★★

**Why it works:** Large platforms (TradingView, GitHub, Medium) embed usernames in inline JSON or HTML attributes that curl can extract — even when the full page is JS-rendered. Usernames feed the enrichment pipeline (maigret, social search).

### TradingView
```bash
# Get forex idea authors (usernames in inline JSON)
curl -sL -A 'Mozilla/5.0' --max-time 15 'https://www.tradingview.com/ideas/forex/' \
  | grep -oP '"username":"[^"]+"' | sort -u

# Check a specific user's profile for linked websites/socials
curl -sL -A 'Mozilla/5.0' --max-time 8 "https://www.tradingview.com/u/USERNAME/" \
  | grep -oP 'https?://[^"'\''\s]+' \
  | grep -vi 'tradingview\|google\|facebook\|youtube\|instagram\|linkedin\|w3\.org\|schema'
```

**What you get:** 20-30 usernames per scrape. Usernames with underscores often map to real names (Hannah_Marland, Owen_Steele). Profile pages expose linked Twitter/Telegram URLs.

### GitHub
```bash
# Username → check if they have a GitHub profile
curl -sL -A 'Mozilla/5.0' --max-time 8 "https://github.com/USERNAME" \
  | grep -oP '(?<=<span class="p-name vcard-fullname[^"]*" itemprop="name">)[^<]+'
```
GitHub profiles are always plain HTML and often have real names. Commit emails sometimes exposed.

## Pitfalls

1. **Don't retry main-page curl on known JS sites.** TradingView profiles, YouTube About pages, ForexFactory, BabyPips, Reddit — all JS-rendered. Curl will always return empty. Use the fallback techniques above instead.

2. **Privacy pages aren't guaranteed.** Some sites use third-party privacy policy generators (iubenda, termly) that load via JS. If `/privacy/` returns empty, try `/privacy-policy/`, `/terms/`, or check the sitemap for alternate paths.

3. **TradingView usernames are not emails.** They feed the enrichment pipeline (maigret → social → email discovery), not direct contact. Flag them with `status='pending_enrichment'` and note the platform handle.

4. **robots.txt doesn't mean the site is cooperative.** It just means the server responds. Many sites that serve robots.txt still block curl on main pages with JS redirects.

## Integration with Lead Scouts

Every scout agent (forex-scout, crypto-scout, ai-scout, etc.) should use these techniques when their primary curl-based extraction returns empty pages. The pattern is universal:

1. Try main page curl → empty? Switch to fallback.
2. Try privacy/terms pages (Technique 1).
3. Try sitemap/robots.txt (Technique 2) to find more plain-HTML pages.
4. For platform-based searches (TradingView, GitHub), extract usernames (Technique 3) and feed to enrichment.

## Storage

Usernames without emails go to `people.people` with `status='pending_enrichment'` and the platform handle in `tags`. Emails found via privacy pages go in as normal with `status='new'`.
