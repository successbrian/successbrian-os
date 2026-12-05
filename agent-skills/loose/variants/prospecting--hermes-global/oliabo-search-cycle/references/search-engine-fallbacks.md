# Search Engine Fallbacks During Event Discovery

City scouts often need to search for event listings on the public web.
This reference documents which engines work in which contexts and how to
interpret ambiguous results.

## Engine Reliability Order (from cron-mode / DC IP)

| Engine | Cron-mode reliability | Notes |
|--------|----------------------|-------|
| **Bing** | ✅ Best | Works from DC IP. Returns full SERP HTML. Accepts `curl` with Mozilla UA. |
| **DuckDuckGo** | ❌ **Confirmed 100% timeout** (Cy4, Jul 14) | `html.duckduckgo.com` consistently unreachable from cron-mode Python `urlopen`. **Do not use** in self-contained cycle scripts. |
| **DuckDuckGo lite** | ⚠️ Untested from this env | `lite.duckduckgo.com/l/?q=...` may work but not verified in this cron environment. |
| **Google** | ❌ 429 rate-limited | Blocks DC IPs aggressively. Single request often triggers 429. |
| **SearXNG** | ⚠️ Per-instance | `http://100.118.196.66:8888` — unreliable for city-specific queries (~25-60% success). |

### ⚠️ DuckDuckGo HTML: 100% Timeout Rate (Cy4 Confirmed)

Confirmed in Fresno scout Cycle 4 (Jul 14 01:34 UTC): ALL 8 concurrent queries to
`https://html.duckduckgo.com/html/?q=...` timed out at 15s each. This is **not a transient
issue** — consistent across multiple cycles (Cy3 also reported DuckDuckGo timeout).

**Hermes `web_search` tool** works reliably from session context (3+ queries succeeded
in Cy4 returning real results). It routes through a different backend.

**Recommended approach for cycle scripts:**
- If running from an interactive Hermes session → use `web_search` tool
- If running as a self-contained cron-mode cycle script → use **Bing HTML search** as the
  primary embedded engine (`https://www.bing.com/search?q=...&format=rss&cc=US` or
  `https://www.bing.com/search?q=...` with Mozilla UA)
- Avoid embedding DuckDuckGo-HTML calls in self-contained cycle scripts

## ⚠️ Bing SERP Keyword False Positives

**This is the most important pattern to understand.**

When Bing returns a search results page, the HTML contains every keyword you
searched for, scattered across snippet text, sidebar widgets, related searches,
and knowledge panels. These are NOT event listings — they are organic SERP
elements that happen to contain matching text.

### How the false positive manifests

```python
# Example: searching for "Dream Big Fresno Oliabo Joe Morton August 2026"
# The Bing SERP contains:
html.count("Dream Big")   # = 4  ← from snippets, knowledge panels, "People also search for"
html.count("Oliabo")      # = 7  ← from general MLM review site snippets
html.count("Fresno")      # = 7  ← from unrelated Fresno news

# But NONE of these are an actual event listing for Dream Big Fresno.
# They are:
# - "Dream Big" from a Disney On Ice snippet
# - "Oliabo" from a ScamsRadar review page
# - "Fresno" from Fresno Bee articles about unrelated topics
```

### Detection pattern (how to tell real events from SERP noise)

| Signal | SERP Noise (False Positive) | Real Event Listing |
|--------|---------------------------|-------------------|
| Keywords appear in scattered positions | ✅ — across sidebar, multiple unrelated snippets | ❌ — clustered in one result area |
| Event-specific phrase appears in a link URL | ❌ — in snippet or knowledge panel text only | ✅ — link URL contains `/event/`, `/dream-big-fresno/`, etc. |
| Date appears near the event name | ❌ — dates from unrelated results | ✅ — "August 15" or "Aug 15" near "Dream Big" in one result |
| Venue name present | ❌ — no venue | ✅ — venue name in same snippet or title |
| Multiple engines find the same result | ❌ — Bing-only | ✅ — Google + Bing + DuckDuckGo agree |

### Defensive coding pattern

```python
def is_likely_event_result(html, event_name, city):
    """Distinguish real event listings from SERP keyword noise."""
    # Check for venue indicators
    venue_keywords = ["convention center", "arena", "theatre", "theater",
                      "hall", "center", "venue", "hotel", "resort"]
    has_venue = any(k in html.lower() for k in venue_keywords)

    # Check for date proximity to event name
    date_pattern = r'(August\s+1[5-9]|Aug\s+1[5-9]|8/15|2026)'
    has_date = bool(re.search(date_pattern, html, re.I))

    # Check for event-specific URL patterns
    url_pattern = r'href="[^"]*' + re.escape(event_name.lower().replace(' ','-'))
    has_event_url = bool(re.search(url_pattern, html, re.I))

    # A real event listing typically hits 2+ of these
    score = sum([has_venue, has_date, has_event_url])
    return score >= 2
```

## Confirmed Pattern: Dream Big Fresno (from 4 search cycles)

Four independent search cycles (Cy1-4) all reached the same conclusion:
the Dream Big Fresno event (Aug 15, Joe Morton) has **zero public web footprint**.
Bing returned keyword hits on all query terms, but every hit was SERP noise
(ScamsRadar reviews, Disney On Ice, Fresno Bee articles, Oliabo.com homepage,
Russian Wikipedia for Joe Morton the actor). DuckDuckGo HTML consistently times out.
Hermes web_search returns only generic Fresno info.

**Conclusion for private/internal events:** When 4+ cycles across multiple
engines produce only SERP noise and no actual event page, the event is likely
not indexed on the public web. Pivot to direct prospecting (social groups, MLM
circles, referrals) rather than continuing event-based web searches.

## Fallback Chain

When standard event queries produce zero verifiable results across all engines:

1. **Rotate query** — Try venue-specific queries (Fresno Convention Center, etc.)
2. **TikTok cross-reference** — `site:tiktok.com "Fresno" "wellness" event` — validated pattern from Chicago Cy106
3. **Direct URL checks** — Known MLM event calendars, company event pages
4. **Halt event search** — Report "no public footprint found" and pivot to direct prospecting

## References

- `lead-finding-free-sources` skill's `references/search-engine-reliability-july-2026.md` — Broader search engine behavior analysis
- `lead-finding-free-sources` skill's `references/atlanta-env-limitations.md` — Atlanta GA environment blockers and working fallbacks
- `oliabo-search-cycle` skill's `references/fresno/cycle-config.md` — Cy4 confirmed DuckDuckGo 100% timeout rate
