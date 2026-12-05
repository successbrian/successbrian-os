-- Question engine topic grouping for dedup at scale
-- When question_engine has 50+ unanswered entries, this groups them by topic
-- to identify which topics already have 3+ variants (stop inserting on those)
-- and find the single highest-value unasked question on an underrepresented topic.
--
-- Run: psql -h localhost -U altair -d ecosystem_central -f references/question-engine-dedup.sql

SELECT 
  CASE 
    WHEN question ILIKE '%heartbeat%' OR question ILIKE '%daily.*report%' OR question ILIKE '%re-report%' OR question ILIKE '%kill.*heartbeat%' OR question ILIKE '%stop.*heartbeat%' OR question ILIKE '%daily.*check%' THEN 'heartbeat reports'
    WHEN question ILIKE '%second_brain%' OR question ILIKE '%research.*format%' OR question ILIKE '%narrative%' OR question ILIKE '%structured%format%' OR question ILIKE '%anythingllm%' THEN 'second_brain research format'
    WHEN question ILIKE '%inference%' OR question ILIKE '%client.*inference%' OR question ILIKE '%cloud.*burst%' OR question ILIKE '%voice.*verif%' OR question ILIKE '%STT%' OR question ILIKE '%TTS%' OR question ILIKE '%gamma.*reliance%' THEN 'AI inference model plan'
    WHEN question ILIKE '%scrutiny%' OR question ILIKE '%chapter%gate%' OR question ILIKE '%redraft%' OR question ILIKE '%core-production%' OR question ILIKE '%sonic%write%' OR question ILIKE '%shakespeare%weave%' THEN 'chapter-scrutiny gate'
    WHEN question ILIKE '%einstein%' OR question ILIKE '%resource.*corollary%' OR question ILIKE '%allocation%' OR question ILIKE '%driver%' OR question ILIKE '%car%' OR question ILIKE '%engine%' OR question ILIKE '%0.66%' THEN 'Einstein / resource corollary'
    WHEN question ILIKE '%phone.*quality%' OR question ILIKE '%phone.*gate%' OR question ILIKE '%passive%' OR question ILIKE '%rolodex%' OR question ILIKE '%writer.*entry%' OR question ILIKE '%80%' THEN 'phone quality gate'
    WHEN question ILIKE '%qwen3.6%' OR question ILIKE '%Qwen3.6%' OR question ILIKE '%qwen%' THEN 'Qwen3.6 routing'
    WHEN question ILIKE '%crew2%blast%' OR question ILIKE '%blast%cron%' OR question ILIKE '%blast%execution%' OR question ILIKE '%blast%scout%' OR question ILIKE '%crew2%' THEN 'Crew2 blast scope'
    WHEN question ILIKE '%daily_log%' OR question ILIKE '%user_daily_log%' OR question ILIKE '%backfill%' OR question ILIKE '%log.*empty%' THEN 'daily_log empty'
    WHEN question ILIKE '%node zero%' OR question ILIKE '%Node Zero%' OR question ILIKE '%srv1485029%' OR question ILIKE '%lyra_services%' OR question ILIKE '%Vera pipeline%' THEN 'Node Zero / Vera'
    WHEN question ILIKE '%worker.*memory%' OR question ILIKE '%last_processed%' OR question ILIKE '%idempoten%' THEN 'Worker memory boundaries'
    WHEN question ILIKE '%schema%' OR question ILIKE '%ALTER TABLE%' OR question ILIKE '%ALTER.*autonom%' THEN 'Schema ALTER autonomy'
    WHEN question ILIKE '%email.*tracking%' OR question ILIKE '%tracking.*quality%' OR question ILIKE '%open rate%' OR question ILIKE '%tracking pixel%' OR question ILIKE '%simulated%' OR question ILIKE '%email_engagement_processor%' THEN 'Email tracking quality'
    WHEN question ILIKE '%hold%' OR question ILIKE '%HOLD%' OR question ILIKE '%send cron%' OR question ILIKE '%email.*send%' OR question ILIKE '%oliabo.*enabled%' THEN 'Email send HOLD'
    WHEN question ILIKE '%deepseek.*balance%' OR question ILIKE '%balance.*deepseek%' OR question ILIKE '%$%.*balance%' OR question ILIKE '%top.up%' OR question ILIKE '%balance%' THEN 'DeepSeek balance'
    WHEN question ILIKE '%graph%' OR question ILIKE '%nodes%' OR question ILIKE '%edges%' OR question ILIKE '%canonical layer%' OR question ILIKE '%income_streams%' OR question ILIKE '%canonical%' THEN 'Graph canonical layer'
    WHEN question ILIKE '%income%' OR question ILIKE '%stream%' OR question ILIKE '%merge%' OR question ILIKE '%consolidat%' OR question ILIKE '%money_flow%' THEN 'Income stream merge'
    WHEN question ILIKE '%recheck%' OR question ILIKE '%bulk.archiv%' OR question ILIKE '%stale%' OR question ILIKE '%991%' OR question ILIKE '%verify%' THEN 'Recheck registry cleanup'
    WHEN question ILIKE '%psql%' OR question ILIKE '%pgport%' OR question ILIKE '%port%' OR question ILIKE '%connection%' OR question ILIKE '%env fix%' THEN 'DB connection/port'
    ELSE 'other'
  END as topic,
  COUNT(*) as cnt,
  ARRAY_AGG(id ORDER BY id DESC LIMIT 2) as sample_ids
FROM altair.question_engine
WHERE answered_at IS NULL AND target='brian'
GROUP BY 1
ORDER BY cnt DESC;
