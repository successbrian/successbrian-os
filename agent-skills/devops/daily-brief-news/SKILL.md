---
name: daily-brief-news
description: Aggregate crypto/AI/vibe-coding/stock news for the brief.
tags: [briefing, news, rss, hn-algolia, aggregation]
category: devops
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Daily Brief News Aggregator

## Purpose

Feeds Brian's daily brief with news across the categories he cares about. Writes to a single `public.daily_brief_news` table that the briefing-pipeline reads from.

**Brian's categories (2026-09-02):** crypto, AI, vibe coding, open-source AI, stock investing ideas, and "more."

## Architecture

```
Feeds (RSS + HN Algolia)
  ↓
/home/agents/workspace/daily_brief_news.py
  ↓
public.daily_brief_news (ecosystem_central)
  ↓
briefing-pipeline reads for the daily brief
```

## Data Sources (verified reachable)

| Category | Source | Method |
|----------|--------|--------|
| crypto | CoinDesk, CoinTelegraph | RSS |
| ai | TechCrunch AI, The Verge | RSS |
| stock_investing | Seeking Alpha | RSS |
| vibe_coding | HN Algolia "vibe coding", "AI coding agent" | JSON API |
| open_source_ai | HN Algolia "local LLM", "open source AI model" | JSON API |

**HN Algolia is the reliable fallback** (deployed + verified 2026-08/09). Reddit JSON (`r/LocalLLaMA`) is **blocked (403)** from this host — do not rely on it. hnrss.org is also available but Algolia gives points + story URLs.

## Table Schema

```sql
CREATE TABLE public.daily_brief_news (
    id         BIGSERIAL PRIMARY KEY,
    category   TEXT NOT NULL,       -- crypto | ai | vibe_coding | open_source_ai | stock_investing
    title      TEXT NOT NULL,
    url        TEXT NOT NULL,
    summary    TEXT,
    url_hash   TEXT UNIQUE,         -- dedup key
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

## Running

```bash
# Manual (prints one-line summary only)
python3 /home/agents/workspace/daily_brief_news.py
python3 /home/agents/workspace/daily_brief_news.py --verbose   # print items

# Cron: daily-brief-news-aggregator, every 2 hours, deliver=local (silent)
```

## Query for the Brief

```sql
-- Top items per category from the last 24h
SELECT category, title, url
FROM public.daily_brief_news
WHERE created_at > NOW() - INTERVAL '24 hours'
ORDER BY category, created_at DESC;
```

## Integration with Briefing Pipeline

The `briefing-pipeline` skill compiles weather/calendar/revenue/leads/deals. Add a "NEWS" section that pulls the top 1-2 items per category from `daily_brief_news`. Remember the brief's core rule: **stories over stats, one question, everything else to Telegram** — news goes in as one-line headlines, never a wall.

## Silence Rule

This aggregator is a **SILENT data collector**. It writes to the table and prints a one-line summary. It NEVER sends anything to Brian on its own. The brief (not this script) is the only thing that surfaces the news to Brian.

## Pitfalls

- Reddit JSON is blocked (403) — use HN Algolia instead for open-source-AI and vibe-coding.
- Dedup is by `url_hash` (SHA256 of URL, first 16 chars). Same URL re-posted across feeds = one row.
- Seeking Alpha RSS sometimes returns soft-paywalled transcript items — filter for headlines/ideas, not earnings-call transcripts, when compiling the brief.
- Run cadence is every 2 hours; the brief only reads the last 24h window.
