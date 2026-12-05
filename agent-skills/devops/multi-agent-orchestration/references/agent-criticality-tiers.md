# Agent Criticality Tiers — Resource Planning

When API credits are tight or models need to be downgraded to local inference, this is the order of priority. Tier 1 first, Tier 4 last.

Current inventory (Jun 2026): 63 agent profiles, 14 active scouts, 3 systemd daemons.

## Tier 1 — Revenue-Critical (must run, full model)

These directly generate or support revenue. If they stop, money stops.

| Agent | Reason | LLM Use | Fallback Option |
|-------|--------|---------|-----------------|
| **oliabo-edina** | Drives Oliabo event attendance (Lidy's June 25, Joe Morton July 9). Warm handoffs happen here. | Prompt crafting, lead scoring | Could narrow to local model for basic email drafting |
| **vera-enricher** (systemd) | Enriches raw leads → actionable prospects with phone/email/address. Without it, scouts produce names only. | Enrichment parsing | Can run on smaller model — enrichment is deterministic pipeline work |
| **altair** (this profile) | Infrastructure glue — keeps everything running. | Tech support | Can run on small local model for status checks; needs full model for complex fixes |

## Tier 2 — Lead Pipeline (keep running, possibly downgraded)

These bring in new prospects. If they stop, no fresh leads enter the system.

### Scouts (14 active, every 2h)

All scouts follow the same pattern: web search → extract names → insert to people.people. They're interchangeable in terms of LLM needs.

| Scout | Niche | Priority |
|-------|-------|----------|
| real-estate-scout | Real estate agents, brokers | High — aligns with Brian's full-stack pitch (vibe sites + GBU + MarkoMax) |
| dead-mlm | Ex-MLM distributors looking for next opportunity | High — highest intent leads |
| systemeio-scout | Systeme.io users | High — product alignment |
| ai-scout | AI/tech community | Medium |
| blood-sugar-scout | Health/wellness | Medium |
| business-credit-scout | Business funding seekers | Medium |
| crypto-scout | Crypto investors | Medium |
| forex-scout | Forex traders | Medium |
| general-scout | General (catch-all) | Medium |
| gig-worker-scout | Gig economy workers | Medium |
| options-trading-scout | Options traders | Low |
| seo-lead-scout | SEO professionals | Low |
| social-media-scout | Social media marketers | Low |
| webinar-scout | Webinar attendees | Low |
| blog-lead-scout | Blog readers | Low |

### City-Specific Oliabo Scouts

| Agent | Event Pipeline | Priority |
|-------|---------------|----------|
| oliabo-chicago | Future events | Medium |
| oliabo-atlanta | Future events | Medium |
| oliabo-nashville | Future events | Medium |
| oliabo-rochester | Future events | Low |
| oliabo-duluth | Future events | Low |
| oliabo-mankato | Future events | Low |
| oliabo-worthington | Future events | Low |

### Enrichment

| Agent | Reason | Priority |
|-------|--------|----------|
| lead-enricher | Secondary enrichment | Medium |
| instagram-scraper | Instagram lead harvesting | Medium |

## Tier 3 — Content & Outreach (can pause, pick up later)

These build long-term growth engines. Important, but not urgent.

| Agent | Purpose | Priority |
|-------|---------|----------|
| **gotbackup** | Blog pipeline for GBU SEO | Medium |
| **gotbackup-zoom** | GBU content intelligence | Medium |
| **memoryplace** | Event photography content | Medium |
| **markomax** | Social media automation | Medium |
| **sendshark** | Email autoresponder to downline | Medium |
| **send-coordinator** | Coordinates outreach sends | Medium |
| **oliabo-followup** | Follow-up for Oliabo prospects | Medium |
| **oliabo-influencer** | Influencer outreach | Low |
| **oliabo-drjerry-zoom** | Dr Jerry Zoom event ops | Low |

## Tier 4 — Monitoring & Learning (nice to have)

| Agent | Purpose | Priority |
|-------|---------|----------|
| **scout-health-check** | Health monitoring (bash script, 0 LLM) | Runs free — no API needed |
| **anythingllm-deep-dive** | Learning/research (3am weekdays) | Low — can disable in credit crunch |
| **watchdog-alpha** (systemd) | A2A watchdog | Low — reliability but not critical |
| **maigret enricher** | Social profile discovery (0 LLM needed — pure maigret tooling) | Runs free — no API needed |
| **YouTube scraper** | Scrapes YouTube comments (0 LLM needed — pure yt-dlp + PSQL) | Runs free — no API needed |
| **pipeline-247.sh** | System watchdog (bash script, 0 LLM) | Runs free — no API needed |

## Tier 5 — Side Projects (can stop entirely)

| Agent | Purpose |
|-------|---------|
| dealdesk | Deal desk project |
| tax-liens | Tax lien investing |
| trading-bot | Automated trading |
| monetizer | Monetization experiments |
| pc-refurbish | PC refurbishing side project |
| gbu-onboarding | GBU onboarding automation |
| workerbee-1/2/3/4 | General-purpose kanban workers |
| gundry-followers | Gundry MD audience capture |
| myleadgensecret | Lead gen experiments |
| lyra | Legacy orchestrator (superseded by Meghan) |
| realesate | Stale real estate profile |
| TEMPLATE_AGENTS.md | Template, not an agent |

## Agents That Need 0 LLM (Run Free on Local CPU)

These can run indefinitely even with zero API credits:

- **Maigret enricher** — Pure subprocess calls to maigret binary
- **YouTube comment scraper** — yt-dlp + youtube_comment_downloader library
- **MSV scrapers (32)** — Playwright-based, deterministic scraping pipeline
- **scout-health-check** — Simple bash script
- **pipeline-247.sh** — Bash watchdog
- **anythingllm-deep-dive** — Only uses LLM if the prompt triggers it; otherwise static doc search

## Decision Rules for Credit Crunch

1. Tier 1 keeps full model access
2. Tier 2 moves to small/cheap model (deepseek-v4-flash is efficient; or local 7B GGUF via llama.cpp)
3. Tier 3 pauses entirely
4. Tier 4 continues — most are free
5. Tier 5 pauses entirely
6. Non-LLM agents (maigret, YouTube, MSV scouts, pipeline scripts) run regardless — they cost 0 tokens

## Local Inference Options

| Option | Pros | Cons |
|--------|------|------|
| **llama.cpp** (GGUF, 7B-13B) | Already installed on K11, 0 API cost | Slower, requires GPU or CPU RAM |
| **vLLM** | High throughput, OpenAI API compatible | Needs GPU setup, more complex |
| **Ollama** | Easiest setup, broad model support | Extra service to manage |
