# TikTok Event Date Verification

## Problem

TikTok is one of the only sources returning new local wellness events when standard web search is fully degraded (Variant B/C). However, TikTok-discovered dates are often **imprecise or wrong** because TikTok posts may:
- Announce the wrong year (re-posting previous year's content)
- Use a general season description ("Coming this September") that gets transcribed to a specific date
- Be promotional content for events on different dates

## The Lincoln Park Case (Chicago Cy107)

| Source | Date | Source Type |
|--------|------|-------------|
| TikTok (via web search) | Sep 6 | Secondary — user-generated, imprecise |
| React Physical Therapy website | Sep 25-26 | Primary — event partner |
| Lincoln Park Chamber hwweekend page | June 6-7 (summer event, passed) | Primary — official organizer |
| Choose Chicago (tourism site) | June 6 | Primary — official city affiliate |

**Result:** Three primary sources all contradict the TikTok date. The Sep 6 date is likely wrong. The actual fall edition appears to be Sep 25-26.

## Verification Protocol

When a TikTok-discovered event enters the calendar:

1. **Flag the entry** with ⚠️ immediately — do not trust the date as fact.
2. **Cross-reference against primary sources** — chamber of commerce, official venue calendar, Eventbrite, React Physical Therapy, ChooseChicago, etc.
3. **Try the venue's own website** — the chamber's `/hwweekend/` page and the React PT page both had specific dates that contradicted TikTok.
4. **Attempt browser-based verification** — web_extract may fail (DuckDuckGo backend), so use `curl -sL` or browser tools to fetch the actual event page.
5. **Record the disagreement** in `chicago-events.md` — include which sources say what, so future cycles can converge on the correct date.
6. **Do NOT remove the entry** — partial information is better than none. Keep it flagged until verified.

## General Principle

TikTok = **discovery signal**, not **verification source**. Dates from TikTok are hypotheses until confirmed against a primary source. Always prefer:
- Chamber of Commerce event calendar
- Venue's official events page
- Eventbrite listing
- Local news coverage
- Event partner/promoter website

Over:
- Social media posts (TikTok, Instagram, Facebook events — often stale or reposted)
- Aggregator sites (may scrape and repeat bad dates)
- TikTok-search-results paraphrased by web search (dates get mangled in the LLM paraphrase layer)
