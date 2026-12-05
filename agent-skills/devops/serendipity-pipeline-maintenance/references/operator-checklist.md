# Serendipity Pipeline Operator Checklist

## Daily Health Checks (Run these each session)

### 1. Extractor Health
```
[ ] Check extractor log for LLM usage (no "LLM extraction failed")
[ ] Verify extractor ran in last 4h: ls -lt logs/serendipity_extractor.log*
[ ] Confirm Ollama available: curl -s http://localhost:11434/api/tags | grep qwen2.5:7b
[ ] Check for captured findings: psql -d ecosystem_central -c "SELECT COUNT(*) FROM altair.serendipity_captures WHERE created_at > NOW() - INTERVAL '4 hours';"
```

### 2. Scheduler Health
```
[ ] Check scheduler ran recently: ls -lt logs/serendipity_scheduler.log*
[ ] Verify captures processed: psql -d ecosystem_central -c "SELECT status, COUNT(*) FROM altair.serendipity_captures GROUP BY status;"
[ ] Check for pending captures: psql -d ecosystem_central -c "SELECT COUNT(*) FROM altair.serendipity_captures WHERE status = 'captured' AND priority >= 6;"
[ ] Verify digs launched: psql -d ecosystem_central -c "SELECT status, COUNT(*) FROM altair.mini_deep_digs GROUP BY status;"
```

### 3. Integration Health
```
[ ] Check integration ran recently: ls -lt logs/serendipity_integration.log*
[ ] Verify completed digs processed: psql -d ecosystem_central -c "SELECT COUNT(*) FROM altair.mini_deep_digs WHERE status = 'completed' AND completed_at > NOW() - INTERVAL '24 hours';"
[ ] Check knowledge_bridge entries: psql -d ecosystem_central -c "SELECT COUNT(*) FROM altair.knowledge_bridge WHERE subject LIKE 'Serendipity Dig Completed%' AND created_at > NOW() - INTERVAL '24 hours';"
[ ] Verify pipeline tasks created: psql -d ecosystem_central -c "SELECT COUNT(*) FROM public.tasks WHERE entity_type = 'serendipity_intel' AND created_at > NOW() - INTERVAL '24 hours';"
```

### 4. SearXNG Pipeline Feed
```
[ ] Check for pending queries: psql -d ecosystem_central -c "SELECT status, COUNT(*) FROM pipeline.searxng_query_queue GROUP BY status;"
[ ] Verify workers running: systemctl status searxng-worker searxng-worker2 --no-pager
[ ] Check for unprocessed results: psql -d ecosystem_central -c "SELECT COUNT(*) FROM pipeline.searxng_results r JOIN pipeline.searxng_query_queue q ON r.query_id=q.id LEFT JOIN altair.searxng_side_finding_tracking t ON r.id=t.searxng_result_id WHERE t.searxng_result_id IS NULL AND r.scraped_at > NOW() - INTERVAL '4 hours';"
```

## Weekly Maintenance

### 1. Query Queue Refresh
```
[ ] Add fresh research queries to pipeline.searxng_query_queue if pending < 5
[ ] Example queries to insert:
    - '"lithium mining claim" Nevada"'
    - '"AI startup" "Series A" funding"'
    - '"active BLM gold claim" Arizona"'
    - '"patent" "lipid nanoparticle" "mRNA"'
    - '"mineral rights" "For Sale" "Nevada"'
```

### 2. Log Rotation Check
```
[ ] Verify logs not growing excessively: du -sh logs/serendipity*
[ ] Consider truncating if > 100MB: > logs/serendipity_*.log
```

### 3. Extractor LLM Test
```
[ ] Test extraction prompt manually:
    cd /home/successbrian && python3 -c "
    from serendipity_extractor import build_extraction_prompt
    test = [{'id':1,'query':'test','url':'http://ex.com','title':'BLM Claim AZ-2024-045671','snippet':'Active precious metals claim near Yuma'}]
    print(build_extraction_prompt(test, 'test query')[:300])
    "
```

## Troubleshooting Flowchart

### If No New Captures:
```
1. Check extractor logs → "No unprocessed results"?
   ↓ YES
2. Check searxng_query_queue → pending = 0?
   ↓ YES
3. Add pending queries to queue
4. Force extractor run
5. Wait for scheduler cycle
```

### If Extractor Using Keyword Fallback:
```
1. Check extractor logs → "LLM extraction failed"?
   ↓ YES
2. Verify Ollama running → curl localhost:11434/api/tags
   ↓ NO → Start Ollama service
   ↓ YES
3. Check model available → qwen2.5:7b present?
   ↓ NO → Pull model: ollama pull qwen2.5:7b
   ↓ YES
4. Test LLM directly → ollama run qwen2.5:7b "Hello"
   ↓ WORKS → Check extractor prompt/timeout
   ↓ FAILS → Check Ollama service/logs
```

### If No New Digs Launched:
```
1. Check scheduler ran in last hour?
   ↓ NO → Check cron/system
   ↓ YES
2. Check pending captures (priority >= 6)?
   ↓ 0 → Wait for extractor to create captures
   ↓ >0 → Check scheduler logs for errors
```

### If No Pipeline Tasks Created:
```
1. Check integration ran in last 30m?
   ↓ NO → Check cron
   ↓ YES
2. Check completed digs last 24h?
   ↓ 0 → Wait for digs to complete
   ↓ >0
3. Check if all skipped as "already integrated"?
   ↓ YES → Verify these are truly new digs (check completed_at vs last integration)
   ↓ NO → Check integration logs for errors
```

## Emergency Restart Procedure

### When Pipeline is Completely Stalled:
```
1. Add seed queries to searxng_query_queue:
   psql -d ecosystem_central -c "
     INSERT INTO pipeline.searxng_query_queue (query, priority, status, agent_id, campaign_id)
     VALUES 
       ('"active BLM gold claim" Arizona", 9, 'pending', 'serendipity_extractor', 'serendipity'),
       ('"AI agent startup" funding", 8, 'pending', 'serendipity_extractor', 'serendipity'),
       ('"lithium mining claim" Nevada", 9, 'pending', 'serendipity_extractor', 'serendipity')
     ON CONFLICT DO NOTHING;
   "

2. Force extractor run:
   cd /home/successbrian && python3 scripts/serendipity_extractor.py 4 30

3. Wait 5 minutes, then force scheduler:
   cd /home/successbrian && python3 scripts/serendipity_scheduler.py

4. Wait for digs to complete (5-20 min per dig), then force integration:
   cd /home/successbrian && python3 scripts/ecosystem_integration.py process

5. Verify new pipeline tasks created in public.tasks
```

## Success Indicators
```
[ ] Extractor captures 1-5 new findings per run (when queue fed)
[ ] Scheduler launches 2-4 new digs per hour (mix deep/shallow)
[ ] Integration creates 0-2 new pipeline tasks per run (after dedup)
[ ] knowledge_bridge grows steadily with serendipity entries
[ ] Extractor logs show LLM usage, not keyword fallback
[ ] SearXNG workers show active processing (not perpetual idle)
[ ] public.tasks shows steady flow of serendipity_intel tasks
```