---
name: forex-scout-sep19-github-standalone
description: Forex Scout GitHub clone results and partial clone pitfall.
version: 1.0.0
author: Altair
category: prospecting
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Forex Scout Sep 19 — GitHub Direct Clone (Mature Niche)

**Context:** Brian requested Reddit/Twitter/YouTube check. All three structurally DEAD (confirmed). GitHub API at 2/60 → pivoted to direct clone (zero API cost). DB=3647 (mature).

## Platform Status (Sep 19 2026)

| Platform | Status | Why |
|----------|--------|-----|
| Reddit r/Forex | ❌ DEAD | Cloudflare 403, returns HTML not JSON API |
| Twitter/X | ❌ DEAD | 301 redirect → login wall |
| YouTube | ❌ DEAD | JS-walled, no static email data |

## Method That Worked

**Plain `--depth 50` clone** (NOT `--filter=blob:none --no-checkout`):
```bash
git clone --quiet --depth 50 https://github.com/ORG/REPO.git /tmp/REPO
git -C /tmp/REPO log --all --no-merges --format='%an|%ae'
```

## Critical Pitfall — Partial Clone Returns Zero Data

`--filter=blob:none --no-checkout` at depth 50 silently yields **zero commit data** (empty `.git/refs/heads`). Objects are not fetched in shallow partial clones, so `git log` has nothing to traverse. **Always use full `--depth N` clone for email extraction, NOT `--filter=blob:none`.**

## Results

- 20 repos cloned (depth 50) → 36 raw contacts → 22 quality → 14 already in DB → **8 net-new**
- Top yield repo: `florianv/swap` (6 contacts from individual contributors, all personal emails)
- Second: `joshyattridge/smart-money-concepts` (2), `Lumiwealth/lumibot` (4 raw), `peerchemist/finta` (3)
- Inserted IDs: 290775007–290775014

## Quality Filtering Lessons

- **Trader vs Developer split**: Large trading repos (vnpy, backtrader, ccxt) yield mostly **developers**, not traders. Small niche repos (florianv/swap, smart-money-concepts) yield actual **trader/users** with personal emails.
- **Corp domains to reject for trader prospecting**: mollie.nl, alpaca.markets, bluefletch.com, utexas.edu, sr-travel.de, espeo.eu, keyboarders.com, airtimerewards.com, jesse.trade, special.lu, bigdatafed.com
- **`.edu` and `.eu`**: Often students/researchers, not active traders — lower outreach priority
- **Name validation is binding**: At mature scale, ~80% of raw contacts fail name extraction from email local-part alone. Always capture from git log author field with `rsplit('|',1)`

## Repo Selection Strategy (Sep 19 2026)

When GitHub API is at ≤5 remaining:
1. Use API for ≤2 search queries (consume rate budget judiciously)
2. Fall back to topic page scraping via `https://github.com/topics/<term>` for additional repo discovery (no API cost)
3. Clone small-to-medium repos (1K–3K stars) — higher signal of individual contributors vs corporate maintainers
4. Prioritize repos where commit authors match the niche over generic dev tools
