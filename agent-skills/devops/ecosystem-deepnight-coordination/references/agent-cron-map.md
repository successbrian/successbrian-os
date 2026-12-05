# Agent Cron Job Map — Saturday Summit

Mapping of all 33 active agents to their profile and primary cron job ID.
Used by `summit-chase.py` to force-wake agents during the summit.

| Agent | Profile | Job ID | Job Name |
|---|---|---|---|
| analytics-specialist | analytics-specialist | analytics-daily-brief | analytics-5am-brief |
| arbitrage-scout | arbitrage-scout | arbitrage-morning-scan | arbitrage-8am-scan |
| blog-lead-scout | altair | 713506a18bbf | blog-lead-scout |
| blog-specialist | blog-specialist | *(no match in altair)* | *(uses own profile cron)* |
| compassorbit-specialist | compassorbit-specialist | 1901000001-compassorbit-enrich | compassorbit-enrichment-cycle |
| contactflow-lead | contactflow-lead | 2001000001-crm-pipeline-audit | contactflow-pipeline-audit |
| dead-mlm | dead-mlm | dead-mlm-search | Dead MLM Search Cycle |
| deal-desk-web | deal-desk-web | deal-desk-web-improve | deal-desk-web |
| dealsdesk | dealsdesk | dealsdesk-cycle | dealsdesk-cycle |
| general-scout | general-scout | general-search-cycle | general-search-cycle |
| gotbackup | gotbackup | d87d825102ca | gotbackup_dream_cycle.py |
| gundry-followers | gundry-followers | 1780963323-gundry-search | gundry-search-cycle |
| lead-capture-specialist | lead-capture-specialist | lead-capture-4h-sweep | lead-capture-4h-sweep |
| lead-enricher | lead-enricher | lead-enricher-search | lead-enricher-search |
| lyra | lyra | lyra-health-check | lyra-15min-check |
| meghan-gamma | altair | meghan-shift-briefing | meghan-shift-briefing |
| monetization-specialist | monetization-specialist | monetization-4h-sweep | monetization-4h-sweep |
| muncheye | muncheye | muncheye-2am-scan | muncheye-2am-scan |
| oliabo-atlanta | oliabo-atlanta | 1780963323-atlanta-search | oliabo-atlanta-search-cycle |
| oliabo-chicago | oliabo-chicago | 1780963323-chicago-search | oliabo-chicago-search-cycle |
| oliabo-drjerry-zoom | oliabo-drjerry-zoom | drjerry-find-leads | drjerry-find-zoom-leads |
| oliabo-duluth | oliabo-duluth | oliabo-duluth-search-cycle | oliabo-duluth-search-cycle |
| oliabo-edina | oliabo-edina | 30c8fcb13430 | edina-pipeline-quality-check |
| oliabo-followup | oliabo-followup | oliabo-followup-cycle | oliabo-followup |
| oliabo-lead | oliabo-lead | d8fb2dfbb6b6 | route-scout-leads-to-zoom |
| oliabo-mankato | oliabo-mankato | oliabo-mankato-search-cycle | oliabo-mankato-search-cycle |
| oliabo-nashville | oliabo-nashville | oliabo-nashville-search-cycle | oliabo-nashville-search-cycle |
| oliabo-rochester | oliabo-rochester | oliabo-rochester-search-cycle | oliabo-rochester-search-cycle |
| oliabo-worthington | oliabo-worthington | oliabo-worthington-search-cycle | oliabo-worthington-search-cycle |
| pc-refurbish | pc-refurbish | pc-refurbish-a2a-poll | pc-refurbish-a2a-poll |
| realesate | realesate | realesate-hunt-cycle | realesate-hunt-cycle |
| seo-specialist | seo-specialist | *(no match in altair)* | *(uses own profile cron)* |
| social-architect | social-architect | *(no match in altair)* | *(uses own profile cron)* |
| tax-liens | tax-liens | tax-liens-hunt-cycle | tax-liens-hunt-cycle |
| trading-bot | trading-bot | trading-bot-portfolio-scan | trading-bot-portfolio-scan |
| vibe-code-scout | vibe-code-scout | vibe-code-8am-daily-scan | vibe-code-8am-daily-scan |

**Notes:**
- `blog-specialist`, `seo-specialist`, and `social-architect` have their own profile cron stores that aren't indexed in the altair master `jobs.json`. To fire those, use `hermes cron run` with their profile name and the correct job ID from their own `cron/jobs.json`.
- `meghan-gamma` runs under the altair profile — no separate profile directory.
- Some profiles have `id` as a string name rather than a hash — those map directly in `hermes cron run`.

## July 11, 2026 — Chase Sequence Test Results

| Action | Agents | Success |
|---|---|---|
| A2A ping (round1-ping.py) | 37/37 | ✅ All sent |
| Chase urgent ping | 36/36 | ✅ All sent |
| Fire primary cron jobs (chase-sequence.py) | 36 fired | ✅ Most succeeded |
| Responses received from agents | 0/37 | ❌ **None** |

**Conclusions for summit execution:**
- The cron-fire approach **does not produce real-time Round 1 responses** from any agent
- Only meghan-alpha is consistently active (every 60s in intel_buffer) but she processes her own heartbeat cycle, not summit prompts
- The best approach is **Altair-compiled Round 1**: read agent knowledge from existing sources (prior sessions, cron outputs, dreams) and synthesize manually
- The chase scripts are kept for reference but should NOT be relied upon for real-time summit responses
