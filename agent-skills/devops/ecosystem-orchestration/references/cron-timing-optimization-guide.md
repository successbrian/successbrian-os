# Cron Timing Optimization Guide — Staggering the Fleet

When the ecosystem has 200+ cron jobs across 45+ Hermes profiles plus system crons, timing collisions cause eBay API rate limit errors, model API contention (50+ agent sessions starting simultaneously), and DB connection storms.

## Detection Method

Use `scripts/cron-collision-analyzer.py` (in this skill's scripts/ directory) to scan all sources:

```bash
python3 /home/successbrian/.hermes/profiles/altair/skills/devops/ecosystem-orchestration/scripts/cron-collision-analyzer.py
```

This collects from:
- `profiles/*/cron/jobs.json` (enabled only)
- `crontab -l` (user crontab)
- `/etc/cron.d/*` (system cron)

It buckets by (hour, minute), flags hotspots with 5+ concurrent fires, and distinguishes lightweight scripts (<100ms HTTP checks) from heavyweight agents and eBay API jobs.

## Stagger Patterns

### Saturday Fleet (worst contention — 77 jobs at 07:00)

Convert from 07:00 all-at-once to a 04:00-06:00 rollout:

| Group | Time | Agents | Count |
|-------|------|--------|-------|
| Summit prepopulate | 04:00 | Data load first | 1 script |
| Core agents | 04:10 | DealsDesk, Oliabo, Real Estate dreams + saturday preps | 4 |
| Scout fleet | 04:20 | ai, arbitrage, blog-lead, blood-sugar, business-credit, crypto, forex, general, vibe-code, webinar | 10 |
| Specialist fleet | 04:30 | blog, seo, social-architect, monetization, lead-capture, lead-enricher, dead-mlm, gundry, gotbackup, lyra, vera, muncheye | 12 |
| Oliabo city scouts | 04:40 | atlanta, chicago, drjerry-zoom, duluth, edina, followup, mankato, nashville, rochester, worthington | 10 |
| Niche agents | 04:50 | analytics, compassorbit, contactflow, deal-desk-web, instagram, pc-refurbish, realesate, tax-liens, trading-bot | 9 |
| Summit Phase 1 | 05:00 | Synthesis starts after preps finish | 1 |
| Summit Phase 2 | 05:30 | Strategy | 1 |
| Summit Phase 3 | 06:00 | Commitments | 1 |

### Weekday Dream Cycles (68 jobs at 08:00)

Producer/consumer pipeline — doers first, then synthesizers:

| Tier | Time | Agents | What They Produce |
|------|------|--------|-------------------|
| Doers | 07:30 | DealsDesk, Oliabo, Real Estate, Blog, Social Architect | Deals graded, leads found, content analysis |
| Support | 07:45-07:54 (3min staggered) | Lyra, Vera, GotBackup, Gundry, DeadMLM | Enrichment, infra health, pipeline status |
| Niches | 07:55-08:03 | General Scout, Lead Enricher, Monetization, SEO, Lead Capture | Fresh opportunity flags |
| Synthesizers | 08:15 | Altair, Muncheye | Consolidated bus report to Brian |

### Night Shift Briefings (8 at :00 every hour 2am-5am)

Stagger by 1 minute per agent:
- `:00` — Altair (librarian/lead)
- `:01` — Blog specialist
- `:02` — DealsDesk shift
- `:03` — Muncheye
- `:04` — Oliabo
- `:05` — SEO
- `:06` — Social architect
- `:07` — Real estate (weekdays only)

Apply same grid to 2am, 3am, 4am, and 5am shift blocks.

### eBay API Rate Limit Protection

eBay Browse API has call limits. Stagger all eBay-dependent jobs by 15-30 minutes:

| Time | Job | eBay Usage |
|------|-----|------------|
| 08:00 | Daily DDR5 pricing | Sold data API |
| 08:00 | Rack infrastructure tracker | Browse API |
| 08:00 | Pallet scraper | B-Stock/Liquidation (no eBay) |
| 09:15 | Reddit Sourcing Intel | Reddit (no eBay) |
| 09:30 | Bosgame daily hunt | eBay RSS |
| 09:45 | T4 price tracker | Browse API |
| 10:00 | Returns Pallet Monitor | B-Stock/Liquidation |
| 11:30 | DDR4 harvest scan | Browse API |
| 12:00 | DealsDesk daily + broad arbitrage | Full sweep + Browse |
| 12:30 | Category auction sweep | Browse API (categories) |
| 13:15 | Mini PC recipient scan | Browse API |
| :15 past every /6h | Hidden supplier discovery | Web search (no eBay) |
| :00 every /6h | AI Inference Deal Hunter | eBay search |
| :00 every /6h | DL360 snipe alerts | eBay search |

## Modified Cron Job Schema References

When changing job schedules in `profiles/*/cron/jobs.json`, modify:

```python
j['schedule']['expr'] = new_expr  # e.g. '15 8 * * *'
j['schedule']['display'] = new_expr  # same value
```

Set `j['next_run_at']` to the next upcoming occurrence if the scheduler is stuck (past timestamp). For jobs with `model: None, provider: None` — they can never run until those are set.

## Verification After Stagger

1. Re-run the collision analyzer to verify peak reduction
2. Check `last_run_at` on staggered jobs after their next scheduled time
3. Check the svc log for delivery confirmation
