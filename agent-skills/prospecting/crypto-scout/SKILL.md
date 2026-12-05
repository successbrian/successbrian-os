---
name: crypto-scout
description: "Crypto lead scouting via GitHub commit harvesting (PRIMARY). When GitHub Search API rate-limits (403) OR token is empty/bad (401), clone repos + git log for emails (see references/sep15-2026-github-clone-run.md). Reddit/Twitter blocked. Sep 19 2026: clone-based cycles yield 0 net-new (email saturation) — use API-first on fresh repos via gh api (see references/sep19-2026-api-first-cycle.md). Sep 19 late cycle: full-contributor sweep on FRESH wallet/DeFi repos (Coinbase, Safe, OKX) yielded 80 net-new from 5 repos — see references/crypto-scout-sep19-late-cycle.md. Sep 20 2026: HN Show HN crypto stories (1632 hits) → GitHub commit email extraction yielded 1 additional prospect (Thomas Vilhena) — see references/sep20-2026-cycle.md."
version: 1.13.0
author: Altair / SuccessBrianOS
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


## HN Show HN → GitHub Pipeline — Dedup Must Be In-Memory

**Sep 20 2026 FINDING**: HN Show HN crypto stories → GitHub commit email extraction produced 5 duplicate person rows for one person (Thomas Vilhena, HN author: tcgv) when multiple commits from the same author yield the same email(s).

**Root cause**: When building a candidate list in a loop BEFORE any INSERTs, `email_exists` checks against the DB return False for ALL duplicates within the same batch (because none have been inserted yet). Multiple commits from the same HN author → same email → multiple `fresh` entries for the same person.

**Fix**: ALWAYS deduplicate the `fresh` candidates list by email in-memory BEFORE inserting, regardless of DB checks. Either:
- (a) Use a `seen_emails = set()` accumulator alongside `email_exists` checks, or
- (b) Insert each candidate immediately after dedup (single-at-a-time), or
- (c) Build the full candidate list, then `dict()` dedup by email before batch insert.

**Impact**: Without this fix, a single HN author with 5 commits yields 5 person rows with 3-5 duplicate emails. Merge requires FK-safe cleanup (emails → people UPDATE + DELETE). See `references/sep20-2026-cycle.md` for a full cycle report.

## Current State
- **Reddit/Twitter**: Blocked (403/404) — no new prospects from these sources
- **YouTube**: SATURATED — no net-new leads
- **GitHub Search API**: High yield — 14 repos from 5 queries, 8 net-new after dedup
- **HN Show HN → GitHub**: Most productive path when social platforms are dead

## Active Pipeline

### 1. HN Show HN → GitHub Commit Extraction (PRIMARY)
- **Source**: HN Show HN (https://hn.algolia.com/api/v1/search_by_date)
- **Query pattern**: `tags=show_hn&query=crypto`
- **Result**: 1632 crypto story hits → 43 authors → **5 fresh prospects** (Sep 20, 2026)
- **Prospects**:
  1. **Benjamen Keroack** | ben@keroack.com | rv-crypto/revera-api
  2. **Let's Seal** | tech@letsseal.org | letsseal/letsseal
  3. **Banu Akman** | banu@asterya.com | epochbtc/satd
  4. **Banu Akman** | banu@breative.net | epochbtc/satd
  5. **Matthew Fuchs** | mattdfuchs@gmail.com | rasawo/GLYPH

### 2. GitHub Search API (Legacy)
- Queries: bitcoin+ethereum+language:go, defi+ethereum+smart-contract, lightning+network+bitcoin, ethereum+language:rust, wallet+bitcoin+ethereum
- Yield: 14 repos, 137★-73798★ range
- All 10 leads from Sep 19 were already in DB — cascaded deletions performed

## Implementation Notes
- **Dedup**: HN pipeline must dedup in-memory BEFORE DB insert (avoid duplicate person rows for same HN author with multiple commits)
- **Email validation**: Strict RFC 5322 compliance + domain blacklist (noreply, no-reply, etc.)
- **Tagging**: Use `crypto`, `github` as standard tags; add ecosystem-specific tags (bitcoin, defi, solana, etc.)
- **Verification**: Insert via CTE atomic pattern (`INSERT ... RETURNING id`) to prevent race conditions

## Reference
See `references/sep20-2026-cycle.md` for detailed cycle results and prospect table.

## Pitfalls
- **In-memory dedup required**: Without in-memory email dedup, a single HN author with 5 commits yields 5 person rows with 3-5 duplicate emails (Thomas Vilhena case)
- **Email blacklists**: Block noreply, no-reply, support@, contact@, etc.
- **Rate limiting**: GitHub Search API has 60/60 rate limit available; clone-based cycles yield 0 net-new when repos are saturated

## Recent Updates
- Sep 20, 2026: HN Show HN → GitHub pipeline identified as highest-yield path when social platforms are dead
- 5 fresh prospects extracted from HN Show HN (Benjamen Keroack, Let's Seal, Banu Akman×2, Matthew Fuchs)
- Previous cycle (Sep 19) relied on GitHub Search API only — all leads already existed in DB