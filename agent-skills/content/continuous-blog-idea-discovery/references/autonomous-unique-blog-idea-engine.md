# Autonomous Unique Blog Idea Engine — Implementation Reference

## Context

Created September 20, 2026, during Altair's discovery review of the continuous unique-blog-idea engine request. Brian asked whether the ecosystem is constantly looking for unique blog ideas coded into `successbrian-os`.

## What the system already has

- `blog_manager` schema in `ecosystem_central`: tables `ideas`, `blog_keywords`, `blog_content_plan`, `blog_posts`, `affiliate_programs`
- `/home/successbrian/scripts/blog_ideation.py`: daily ideation script that generates 5 ideas per blog from competitor weaknesses + generic templates
- `public.blog_ideas` (120 seeded rows), `blog_keywords`, `blog_content_plan`, `blog_posts`
- `altair.content_ideas` (all-agent idea funnel)
- `altair.content_queue` (5 items in `blog_lead_review`)
- `ecosystem_central.keyword_inventory` (15,145 entries — 98% MLM/wellness, 0 crypto/forex/tech/RAM/NVMe)
- `people_unified.content_ideas` (13 tech-angle posts, all status=submitted, never published)
- SBOS Initiative 24 (Content Factory Deployment), goals including 100 Blog Clusters, AEO Structured Data, Blog Specialist Agent
- SBOS goal #2145 + task #15605: "SEO phrase integration: crypto/forex/tech/hardware topics" (active, high priority)
- SBOS goal #2154: "Crypto/Forex Trading Desk: SEO & Blog Authority" (active, critical)

## What is MISSING (the gap)

The existing `blog_ideation.py` is a **narrow, single-source component** that:
1. Only generates ideas from `competitor_weaknesses` (MLM/wellness focused)
2. Uses hardcoded templates with Oliabo Prima as the switch product
3. Does NOT do ecosystem-wide discovery
4. Does NOT cover crypto, forex, AI, tech, RAM, NVMe as first-class topics
5. Does NOT normalize/deduplicate across the full idea inventory
6. Does NOT run as a continuous scheduled engine writing to SBOS
7. Does NOT score candidates for uniqueness, demand, competition, freshness
8. Does NOT produce structured briefs with source URLs and confidence scores

The requested `successbrian-os` continuous discovery engine does not yet exist as a distinct module.

## Verification queries used

```sql
-- Check keyword inventory breadth
SELECT COUNT(*) FROM ecosystem_central.keyword_inventory; -- 15,145
-- Check source seed terms
SELECT seed_term, category FROM seed_terms ORDER BY category;
-- Find tech-angle content ideas
SELECT id, title, status FROM people_unified.content_ideas WHERE title ILIKE '%ddr%' OR title ILIKE '%crypto%' OR title ILIKE '%ai%' OR title ILIKE '%ram%' OR title ILIKE '%nvme%' ORDER BY id DESC;
-- Check existing SBOS goals for the topic
SELECT id, title, status, priority FROM public.goals WHERE title ILIKE '%blog%' OR title ILIKE '%seo%' OR title ILIKE '%unique idea%' OR title ILIKE '%discovery%' ORDER BY id DESC;
-- Check blog_ideation.py existence
SELECT * FROM pg_catalog.pg_stat_user_functions WHERE funcname = 'blog_ideation';
```

## Action items created

- SBOS goal #2145: "SEO phrase integration: crypto/forex/tech/hardware topics" (active, high)
- SBOS task #15605: "SEO phrase integration: crypto/forex/tech/hardware topics" (pending, altair)

## Key decision recorded

The `blog_ideation.py` script is NOT a substitute for the requested continuous ecosystem-wide discovery engine. It covers a narrow slice (competitor weakness templating for MLM blogs). The requested end state requires: multi-source harvesting, normalization, deduplication, scoring, structured brief generation, SBOS write-back, and a continuous scheduled operation covering crypto/forex/AI/tech/RAM/NVMe.
