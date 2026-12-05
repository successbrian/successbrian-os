# Content/SEO Pipeline Integration

## 8 Webhook Routes Added
1. `content-published-revenue` → revenue attribution + knowledge bridge
2. `seo-ranking-improved-budget` → budget boost + amplification campaign
3. `keyword-opportunity-brief` → auto-create content brief
4. `campaign-blog-dependency` → enforce blog input required
5. `content-performance-revenue` → money_flow revenue entry
6. `blog-scheduled-resources` → assign writer, designer, SEO
7. `competitor-gap-response` → urgent response brief
8. `traffic-spike-scale` → 3x content production

## 7 Handler Functions
- `handle_content_published` → revenue tracking, money_flow entry
- `handle_seo_ranking_improved` → budget boost, brief creation
- `handle_keyword_opportunity` → inventory update, brief queue
- `enforce_campaign_blog_dependency` → block campaigns without blog
- `handle_content_performance` → money_flow revenue attribution
- `handle_blog_scheduled` → resource allocation tasks
- `handle_competitor_gap` → competitor response briefs
- `handle_traffic_spike` → content scaling

## Campaign-Blog Dependency (ENFORCED)
- Trigger on `content_campaigns` insert → auto-creates blog brief if missing
- `v_campaigns_blog_dependency` view shows blog_post_count, published_blog_count, status
- Campaigns without blogs → status = 'blocked_no_blog'

## Cron Jobs (systemd)
- SearXNG keyword harvest (every 4h) → feeds keyword_inventory
- Content revenue attribution (every 1h) → money_flow entries
- Content performance budget boost (every 6h) → stream budget +15%
- Campaign blog dependency check (daily 6am)
- Keyword inventory maintenance (weekly)
- Blog scheduled publish check (every 30 min)
- Keyword-to-brief auto-generation (daily)

## Tables
- `blog_ideas` (12 niches)
- `keyword_inventory` (15,145 keywords)
- `seo_keyword_targets` (672 competitor targets)
- `content_briefs` (auto-generated)
- `content_optimizer_queue` (task queue)
- `v_campaigns_blog_dependency` (view)
- `v_funnels_blog_dependency` (view)