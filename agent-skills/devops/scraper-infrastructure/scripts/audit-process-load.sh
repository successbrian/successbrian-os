#!/bin/bash
# Audit process load on SuccessBrianOS - check for training contention
# Run before/during training to identify competing processes

echo "=== Process Load Audit ==="
echo "Total processes: $(ps aux | wc -l)"
echo "Load average: $(cat /proc/loadavg | cut -d' ' -f1-3)"
echo "Memory: $(free -h | awk '/^Mem:/ {print $3\"/\"$2\" used\"}')"
echo ""

echo "=== Training & Scraper Processes ==="
ps aux | grep -E "(python|train|scraper|enrich)" | grep -v grep | head -20

echo ""
echo "=== Process Count by Type ==="
echo "Enrichers: $(ps aux | grep people_enricher.py | grep -v grep | wc -l)"
echo "Scrapers: $(ps aux | grep msv_scraper | grep -v grep | wc -l)"
echo "OpenClaw: $(ps aux | grep openclaw | grep -v grep | wc -l)"
echo "Ollama: $(ps aux | grep ollama | grep -v grep | wc -l)"

echo ""
echo "=== PostgreSQL Connections ==="
psql -d llm_trainer -c "SELECT count(*) as active_conns FROM pg_stat_activity WHERE state = 'active';" 2>/dev/null || echo "DB check failed"