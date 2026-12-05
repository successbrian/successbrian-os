---
name: federated-prospecting
description: "Mastodon/Bluesky prospecting via federated search."
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Federated Prospecting

**Use when:** Closed platforms (Twitter/X, LinkedIn) are rate-limited or auth-walled, and the target niche has practitioners on open federated platforms.

## Philosophy

Closed platforms wall off contact data. Open federated platforms index the same conversations publicly. When Twitter/X rate-limits you and LinkedIn blocks your scraper, Mastodon, Bluesky, and similar platforms still serve search results in plain HTML with no authentication required.

The key insight: **leads self-identify on these platforms** — food producers post about their products, consultants share their expertise, traders discuss strategies. You just need the right keywords and the right instances.

## Platform Tier List

### Tier 1: Mastodon (Fediverse)
**Status: PRODUCTION-VERIFIED — 10 EVOO prospects confirmed (Sep 1, 2026)**

Mastodon's federated search indexes posts across the entire fediverse. No auth required. Plain HTML results.

**Working instances for search:**
- `mastodon.social` — largest instance, broadest index
- `fosstodon.org` — tech-focused but general search works
- `hachyderm.io` — tech/professional, good for B2B verticals
- `mastodon.online` — general, solid coverage

**Query pattern:**
```bash
# Direct instance search (no auth needed)
curl -s -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36" \
  "https://mastodon.social/search?q=[keyword]&type=statuses" \
  | grep -oE 'data-username="[^"]+"' | head -20
```

**SearXNG federated pattern:**
```
site:mastodon.social "[keyword1]" OR "[keyword2]"
site:fosstodon.org "[niche term]"
```

**What you get:** Display names (often real names), profile URLs, post content with context, follower counts.

**Yield:** 5-15 prospects per keyword set for niche verticals. Verified EVOO run: 10 real prospects.

### Tier 2: Bluesky (AT Protocol)
**Status: OPEN — public search available, no auth required for public posts**

Bluesky's AT Protocol exposes public posts via its App View API. Search is accessible without authentication for public content.

**Query pattern:**
```bash
# Bluesky search via web UI
curl -s -A "Mozilla/5.0" \
  "https://bsky.app/search?q=[keyword]&type=posts" \
  | grep -oE '"handle":"[^"]+"' | head -20
```

**What you get:** Handles (often real names or business names), post content, follower counts.

**Niche fit:** Tech professionals, developers, crypto/web3, creators. Strong overlap with AI/startup verticals.

### Tier 3: Pixelfed (Image-focused fediverse)
**Status: OPEN — instance-level search, federated**

Photo-sharing platform in the fediverse. Useful for visual product niches (food, crafts, design).

**Query pattern:** Same as Mastodon (it's ActivityPub-compatible).

**Niche fit:** Food producers, artisans, visual artists, design professionals.

### Tier 4: Lemmy (Link aggregator)
**Status: OPEN — instance search works**

Reddit-like link aggregator in the fediverse. Good for community discovery but less individual contact info.

**Niche fit:** Tech, science, news, niche hobby communities.

## Proven Workflow: Keyword → Instance Search → Enrichment

### Step 1: Define keywords (3-5 per niche)
- Primary: exact niche term (e.g., "olive oil importer")
- Secondary: role + niche (e.g., "EVOO producer")
- Tertiary: context terms (e.g., "extra virgin", "Mediterranean food")

### Step 2: Search instances
- Run SearXNG queries against 2-3 Mastodon instances
- Extract author handles from result pages
- Rate limit: 1-2 req/sec per instance

### Step 3: Enrich leads
- Pass handles through MSV (Microsoft Live Search) to get real names
- Run holehe for email/social discovery
- Score by follower count + post relevance to niche

### Step 4: Score and route
- Follower count > 100 = likely real business
- Post content matches niche keywords = qualified
- Route to oliabo_leads or appropriate campaign table

## Niche Vertical Performance

| Vertical | Mastodon | Bluesky | Lemmy | Notes |
|----------|----------|---------|-------|-------|
| Food/produce importers | **HIGH** | MEDIUM | LOW | EVOO confirmed 10 prospects |
| B2B professional services | HIGH | HIGH | MEDIUM | Consultants self-identify |
| Health/wellness | MEDIUM | MEDIUM | LOW | Strong on Twitter, weak here |
| Crypto/web3 | MEDIUM | **HIGH** | MEDIUM | Bluesky stronger for this |
| Forex trading | LOW | LOW | LOW | Mastodon/Bluesky JS-heavy, low yield; Show HN more effective |
| Network marketing | LOW | LOW | LOW | Wrong audience |
| Real estate | LOW | MEDIUM | LOW | Concentrated on LinkedIn |

## Pitfalls

1. **Instance search is NOT full-text** — typically indexes 1-2 weeks of recent posts only
2. **Some instances block non-instance IPs** — fall back to SearXNG if curl returns empty
3. **Display names ≠ real names** — enrichment pipeline (MSV → holehe) is mandatory
4. **Rate limiting** — 1-2 req/sec per instance, rotate across instances
5. **Federated content varies by instance** — search 3+ instances for coverage

## Scripts

| File | Purpose |
|------|---------|
| `scripts/mastodon-search.sh` | Generic Mastodon instance search via curl |

## References

| File | Purpose |
|------|---------|
| `references/mastodon-federated-prospecting.md` | Sep 1, 2026 Oliabo-Lead EVOO session — confirmed 10 prospects, query patterns, instance notes |
| `references/sep6-2026-mastodon-b2b-validation.md` | Sep 6, 2026 daily knowledge distill — validated Mastodon B2B for 8 professional verticals (EVOO/fitness coaches), 11% email rate, 0 buyers without enrichment follow-up. |
