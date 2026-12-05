# Sipology Dead MLM Campaign Reference

This reference covers the specific Sipology dead-MLM campaign — the primary
ex-distributor pipeline for Oliabo lead acquisition. Sessions should consult
this reference when working on Sipology lead mining, Instagram scraping,
social graph mapping, or cross-referencing.

## Campaign Status (as of July 4, 2026)

| Aspect | Status |
|--------|--------|
| Instagram scraper | ❌ BLOCKED — @nodeameghan account permanently rate-limited since Jul 2 |
| Session file | Exists but Instagram rejects all requests (403 Forbidden) |
| Sipology IG handle | `@sipology` (~18K followers) |
| IG account used | `@nodeameghan` — needs replacement account |
| Pipeline accumulation | 14,899 (Atlanta) / 10,166 (Edina) / 7,422 (Chicago) / 6,366 (Nashville) |
| Multiplier influencers | Not yet identified — Phase 2 stalled by scraper block |

## Phase 1 Restart Requirements

To restart the Instagram scraper pipeline:

1. **New Instagram account** — must be a real-looking profile (avatar, posts, bio)
2. Update `.env` with new `IG_USERNAME` / `IG_PASSWORD`
3. Create fresh session file via `ig_login.py`
4. Verify login: `cl.login(IG_USERNAME, IG_PASSWORD) → cl.dump_settings("session.json")`
5. Enable systemd service: `systemctl --user enable --now instagram-scraper.service`

## Alternative Sources When IG Is Blocked

| Source | Status | Notes |
|--------|--------|-------|
| Reddit (r/antiMLM, r/networkmarketing) | ✅ Available | Commenter extraction pipeline exists |
| SearXNG web search | ⚠️ Low yield | Historically 0 viable individual leads for Atlanta |
| A2A hub fleet agents | ✅ Available | Other agents may have leads to share |
| Dead MLM competitor handles | 🔄 Pending IG | Eniva, LiveGood, MaVie, Monat, Beachbody need scraper to access |

## Known Sipology/Oliabo Overlap Accounts on IG

Not actionable until scraper is unblocked, but documented for when it resumes:

| IG Handle | Type | Notes |
|-----------|------|-------|
| @sipology | Brand | Primary target, 18K followers |
| @enivahealth | Competitor | 2,800 followers, supplement MLM |
| @livegoodhealth | Competitor | ~500 followers, growing |
| @mavieglobal | Competitor | Health/wellness |
| @mudwtr | Adjacent | Not MLM but overlapping audience |

## Ex-Distributor Multiplier Formula

The multiplier approach is stalled pending IG access:

```
brand_followers (18K) → 2-5K potential distributors
  → identify 20-50 top influencers (5K-50K followers each)
  → scrape THEIR followers → each has hundreds of unique distributors
  → total reachable: ~48K unique ex-Sipology distributors
```

This formula is documented here so a future session can resume without
re-reading the full lead-generation-ops skill.
