#!/bin/bash
# Verify Content/SEO Pipeline Deployment

echo "=== Content Webhook Routes ==="
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
SELECT name, priority, enabled, source_id
FROM public.webhook_routes
WHERE name ILIKE '%content%' OR name ILIKE '%seo%' OR name ILIKE '%blog%' OR name ILIKE '%campaign%'
ORDER BY priority DESC;"

echo ""
echo "=== Handler Functions ==="
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
SELECT proname FROM pg_proc WHERE proname IN (
  'handle_content_published','handle_seo_ranking_improved',
  'handle_keyword_opportunity','enforce_campaign_blog_dependency',
  'handle_content_performance','handle_blog_scheduled',
  'handle_competitor_gap','handle_traffic_spike'
);"

echo ""
echo "=== Campaign Blog Dependency View ==="
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
SELECT * FROM public.v_campaigns_blog_dependency LIMIT 10;"

echo ""
echo "=== Keyword Inventory ==="
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
SELECT COUNT(*) as total_keywords,
       COUNT(*) FILTER (WHERE publishable) as publishable,
       COUNT(*) FILTER (WHERE opportunity_score > 70) as high_opportunity
FROM public.keyword_inventory;"

echo ""
echo "=== Content Goals (Initiative 15) ==="
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
SELECT id, title, priority, status FROM public.goals
WHERE initiative_id = 15 AND (title ILIKE '%blog%' OR title ILIKE '%seo%' OR title ILIKE '%content%' OR title ILIKE '%wordpress%')
ORDER BY id;"