Session verification (Sep 8 2026):
- Removed local AI models (deepseek-r1:32b, llama3.1:8b) per user direction to relieve K11 Alpha tax.
- Verified searxng_health_monitor.py uses PostgreSQL for state sharing (no Redis).
- Confirmed user preference: use n8n + PostgreSQL for workflow orchestration, state sharing, queue routing; avoid Redis and Baserow.
- All enrichment pipeline fallback scripts (circuit_breaker, enrichment_cache, fallback_enrichment, fuzzy_matcher, metrics_collector) remain functional and zero-local-inference.