# 20-Round Deep Research Framework

Progressive questioning strategy for hardware/infrastructure research with Gemini.

## Round Structure
- 5-6 questions per round
- Each round builds on previous answers
- Store all findings in `altair.research_insights`
- Commit research to `/home/dealsdesk/research/`

## Round Topics

1. **Landscape:** DDR5 prices, Strix Halo vs Point, used market viability
2. **Power & Cooling:** Electricity costs, thermal throttling, UPS sizing
3. **GPU Deep Dive:** Model-by-model comparison, stacking, AMD/Intel alternatives
4. **Training Reality:** QLoRA requirements, cloud GPU costs, dataset sizing
5. **Power Reality:** Circuit capacity, sustained load thermals, quiet networking
6. **Database Scaling:** Replication strategy, connection pooling, migration, storage
7. **Agent Orchestration:** Message queues, container orchestration, crash recovery
8. **Model Selection:** Head-to-head comparisons, specialization strategy, evaluation tests
9. **Data Sourcing:** Scraping viability, APIs, proxies, second sources
10. **Market Valuation:** Pricing formulas, condition adjustments, refresh frequency
11. **Telegram Integration:** Native API, interactive buttons, delivery strategy
12. **Backup & DR:** Failover, offsite backup, restore testing
13. **Monitoring:** Lightweight observability, drift detection, silent degradation
14. **Security:** Attack surface, agent-to-agent encryption, secrets management
15. **Cost Optimization:** 3-year electricity projection, tax incentives, resale value
16. **Future Hardware:** Next-gen APUs, LPDDR6 timeline, ARM alternatives
17. **Competitive Landscape:** What others are building, market gaps
18. **Edge Cases:** Graceful degradation, local model fallbacks, search engine alternatives
19. **Team & Process:** Onboarding path, documentation, AI ops runbooks
20. **Big Picture:** Single biggest bottleneck, optimal $5K spend, December 2026 projection

## Key Insights Gained (Rounds 1-12)
- DDR5: No relief until 2028. EVO-X2 cheaper than building equivalent with socketed RAM.
- R720 killed — DDR3 chokes. R730 minimum for any server.
- P40 killed — no Tensor Cores. RTX 3060 12GB is best GPU under $300.
- NATS > Redis for agent messaging. Docker Swarm for orchestration.
- RSS feeds + official APIs > scraping. GovDeals is best second source.
- TWMA pricing formula with 15% liquidity buffer. 10 listings = statistical reliability.
- python-telegram-bot native > OpenClaw bridge. InlineKeyboard for BUY/SKIP buttons.
