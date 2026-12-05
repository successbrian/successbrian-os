# Oliabo Intelligence Analyst

A specialist model/script that reads scraped content and extracts strategic intelligence about Oliabo lead potential — not just scoring but finding hidden connections and suggesting new scraping directions.

## Concept

This is NOT a lead scorer. It's a **research analyst** that reads a piece of scraped content (Reddit thread, blog post, social media comment section) and outputs:

- What's the key insight for lead generation?
- How does this connect to Oliabo's target market?
- What non-obvious patterns or connections exist?
- Where should we scrape next?
- What search queries would yield more leads?

## Script

File: `/home/foxtrot4/oliabo_intelligence.py` (on Foxtrot4, runs via Ollama)

Usage:
```bash
# From a file
python3 /home/foxtrot4/oliabo_intelligence.py /path/to/scraped_content.txt

# From stdin
cat scraped_content.txt | python3 /home/foxtrot4/oliabo_intelligence.py -
```

Outputs JSON to stdout, also posts to `public.scrape_logs` on K11.

## System Prompt

The prompt teaches the model Oliabo's:
- **Target profile:** Health-interested adults 35-65, ex-MLM distributors, people with pain/diabetes/weight loss concerns, business opportunity seekers, health influencer followers
- **Value props:** EVOO-based wellness, Dr. Jerry medical credibility, Mediterranean Longevity Movement, business opportunity
- **Signal categories:** Hidden connections, new community discoveries, pain points matching Oliabo products, MLM opportunity signals

## Performance on CPU

Gemma 4 12B on Foxtrot4's CPU (Intel HD Graphics 630, no GPU):
- Warm model: ~4-5 tok/s generation
- Prompt processing: ~45 tok/s
- Per analysis: 2-5 minutes with full system prompt + content
- **Viable for batch processing only** — queue scrapes overnight, review in morning

## Deployment Plan

| Stage | Provider | Speed | When |
|-------|----------|-------|------|
| **Stage 1** | DeepSeek API (via urllib) | Fast (seconds) | Now — use DeepSeek while credits exist |
| **Stage 2** | Gemma 4 on Foxtrot4 | Slow (2-5 min) | Now — batch/overnight only |
| **Stage 3** | New K11 with GPU | Fast | July — permanent home |

The script has the Ollama endpoint hardcoded. To swap to DeepSeek API, change `OLLAMA_URL` to the DeepSeek endpoint and adjust the payload format. To swap back, just revert.
