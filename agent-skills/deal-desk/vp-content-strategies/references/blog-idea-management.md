# Blog Idea Management System
## Reference for vp-content-strategies

### Overview
The blog idea management system (`blog_manager` schema on `ecosystem_central`) manages SEO blog topics, scoring, validation, and the publishing pipeline for the DealsDesk and Oliabo blog networks.

### Database Schema
- **Schema:** `blog_manager` on `ecosystem_central`
- **9 tables:** ideas, keywords, content_calendar, topic_clusters, cluster_ideas, idea_sources, idea_source_map, performance, management_log
- **5 views:** idea_dashboard, top_traffic, status_summary, category_breakdown, publish_queue_view

### Management Script
- **Location:** `/home/successbrian/.local/bin/blog_manager.py`
- **Wrapper:** `/home/successbrian/.local/bin/blogmanager`
- **Commands:** list, add, score, dashboard, queue, report, top, status, categories, next, validate, gemini-validate, perf, migrate

### Current State (Aug 2026)
- **100 blog clusters** created in `blog_manager.topic_clusters` (14 original + 86 generated)
- **235 total ideas** in `blog_manager.ideas` (including 100 SEO topics, Oliabo content topics, and 99 new blog ideas)
- **6,381+ SEO phrases** generated across all blogs (20-75 per blog)
- **68 categories** across all blogs
- Each blog targets 150K monthly visitors
- $100K/month Oliabo commission goal
- blog_manager.py updated with `clusters` command (`blog_manager.py clusters`)
- blog-hosting-plan.md written at `/home/successbrian/blog-hosting-plan.md`

### AegeanVedaFlow.com — Single Community Site
AegeanVedaFlow.com is ONE site focused on glutathione. It's a community website for Oliabo/Neumi/Got Backup members who are "all in":
- Oliabo: prima autoship + 2 bottles EVOO monthly
- Neumi: 2 bottles nutriswish monthly
- Got Backup: subscribed
- $30/mo membership to promote these 3 businesses with Le-Val My Fresh Meals
- Members also hear about Google Pixel phones/watches and other affiliate businesses

### Management Commands
```bash
blog_manager.py clusters     # List all 100 blog clusters
blog_manager.py list         # List all ideas with scores
blog_manager.py score        # Score and rank ideas using 100-point matrix
blog_manager.py dashboard    # Show dashboard
blog_manager.py add "Title" --category <cat> --keyword <kw> --traffic <n> --revenue <n> --type <type> --priority <n> --phase <n> --svi <n> --sdv <n> --aeoi <n> --map <n> --cluster <n>
blog_manager.py next         # Show next idea to work on
blog_manager.py validate     # Validate ideas
blog_manager.py perf         # Performance metrics
```