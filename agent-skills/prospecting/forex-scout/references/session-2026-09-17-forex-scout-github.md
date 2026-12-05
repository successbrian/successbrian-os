# Forex Scout Session — Sep 17 2026 (Cron GitHub Run)

## Context
All primary platforms BLOCKED per standing order: Reddit r/Forex (403/Cloudflare), Twitter/X (401/login wall), YouTube (HTML structure changed Aug 28), Quora (Cloudflare). Show HN saturated (480K+ results, DB at 3392+). Podcast RSS yield minimal (email extraction blocked). GitHub targeted terms were the only productive source.

## GitHub Targeted Queries Used

| Query | HN Hits | Top Result |
|-------|---------|------------|
| forex expert advisor language:python | 13 | Joaopeuko/Mql5-Python-Integration 212★ |
| scalping bot forex | 53 | 3aLaee/xauusd-trading-bot 169★ |
| tradingview forex strategy | 75 | DillonGrech/Metatrader-Strategies 73★ |
| xauusd gold forex | 69 | 3aLaee/xauusd-trading-bot 169★ |
| forex scalping (HN) | 76 | Various |
| EA31337/EA31337 (forex robot) | 1294★ | Marco Chan (marcochan94@hotmail.com) |

## Repos Cloned (14 at depth 50, --filter=blob:none --no-checkout)

| Repo | Stars | Prospects |
|------|-------|-----------|
| EA31337/EA31337 | 1294★ | Marco Chan (NEW: marcochan94@hotmail.com) — GitHub profile 404 |
| 3aLaee/xauusd-trading-bot | 169★ | Alae El Fahsi (NEW: a.elfahsi@aui.ma) |
| shahmeetk/grid-scalper-ea | 12★ | Meet Shah (NEW: meet.shah@network.global) |
| NadirAliOfficial/eurusd-scalper-ea | 17★ | Nadir Ali Khan (in DB) |
| DillonGrech/Metatrader-Strategies | 73★ | Dillon Grech (in DB) |
| KamranAliOfficial/forex-ea-mt5-robotic-trading | 35★ | Kamran Ali (in DB) |
| handiko/Reverse-RSI-Forex-Strategy | 8★ | Handiko Gesang (in DB) |
| Joaopeuko/Mql5-Python-Integration | 212★ | João Paulo Euko (in DB) |
| NulvexN/Forex-Scalping-EA-MT5-MT1 | 24★ | no valid names |
| NziCode/mt5-trading-bots | 5★ | Mohammad Ali Nazari (noreply only — skip) |
| lightningfast66/forex-stgfx-advanced-strategy-mt4 | 14★ | no real name |
| RobertAgee/Real_Time_Strategy_Scanner | 34★ | only noreply email |

## Results

### NEW Insertions (3)
| ID | Name | Email | Quality |
|----|------|-------|---------|
| 290635374 | Alae El Fahsi | a.elfahsi@aui.ma | University email — verify |
| 290635375 | Meet Shah | meet.shah@network.global | Corporate domain — verify |
| 290635376 | Marco Chan | marcochan94@hotmail.com | GitHub profile 404 — verify |

## DB Count
3395 forex-scout people (up from 3392). All 3 new person+email pairs verified via JOIN.

## Key Learnings
1. GitHub targeted terms remain the ONLY productive fallback when HN, Reddit, Twitter, YouTube, Podcast RSS are all exhausted
2. 12 unique committers from 14 repos → 3 net-new inserts (25% conversion, acceptable)
3. Marco Chan (EA31337 contributor) GitHub profile 404 — flag for verification before outreach
4. Most HN Show HN forex results are tool/platform announcements, not individual traders
5. 3-call pattern with PID variable capture worked correctly (no bugs this session)

---

## HN Broad Search + GitHub Topic Mining Run (Same Day — Mature Niche Approach)

Mature-niche approach when DB > 3000 entries: HN broad search (8 queries → 110 unique founders) as name-discovery feed → GitHub topic mining (6 topics → 27 repos). Pipeline: `git log --all --format=%an|%ae` → quality filter → DB dedup. Result: 93 unique commit lines, 29 quality-filtered prospects, 4 net-new emails (3 new people).

### New Pitfalls Discovered
1. **Git-generated service emails** — `git@dave-cohen.com` passes all standard filters. Add `git@` to rejection filter.
2. **Book-title usernames** — `metaperl` = *Structure and Interpretation of Computer Programs*. GitHub API `name` returned book title, not person. Check user bio/repo count before trusting API name.
3. **os.popen() silent failures** — Use `subprocess.run()` with capture_output=True instead.

### Net-new DB Insertions
| ID | Name | Email |
|----|------|-------|
| 290660908 | Renato Athaydes | renatoathaydes@hotmail.com |
| 290660909 | Mathis Klos | m.klooss@loewenstark.com |
| 290660923 | Andrew Magnaye | guzul@hotmail.com |
