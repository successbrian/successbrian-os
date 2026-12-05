# Daily Intel Collector Pattern

Built by Altair on 2026-06-22 to aggregate ecosystem-wide activity.

## Purpose
Collect daily metrics from all agents to identify patterns for training/optimization decisions.

## Script Location
`~/.hermes/profiles/altair/scripts/daily_intel_collector.py`

## What It Collects
1. Session counts by agent (from ~/.hermes/sessions/*.json)
2. Task completion rates by type (from people.tasks)
3. Scrape event patterns (from scrape_logs)
4. Active worker distribution

## Output
`~/.hermes/profiles/altair/daily_intel/daily_intelligence_YYYY-MM-DD.json`

## Key Metrics (Production Output)
- Agents: 61 total profiles
- Sessions: 43 historical sessions (mostly older)
- Active tasks by source_group: unknown(1.4M), edina_priority(85K), fec_donor_2010(39K), etc.
- Events: holehe_social_finder.run_start (1728 in 24h), vera_enricher_run (164 in 24h)

## Usage
```bash
python3 ~/.hermes/profiles/altair/scripts/daily_intel_collector.py
```

## Integration Points
- Should run daily via cron (add to crontab)
- Gamma sessions inaccessible — need A2A coordination
- Quality monitor adds Cloudflare challenge detection and junk data detection