# Session 2026-09-01 — Round 13 (Small Blog-Adjacent Repos Fallback)

## Run result
- **9 net-new clean** inserted from 4 fresh small blog-adjacent repos.
- Source `blog-scout`, tags `['blogger']`, status `new`.
- 2 HN profile prospects also inserted (Benjamin James, Ken Shirriff).

## Method
When major curated lists are saturated, search GitHub for small `awesome <blog-topic>` or blog-platform adjacent repos:
- `jsolly/awesome-django-blog` — 3 authors → 1 net-new
- `99x/articles-of-the-week` — 18 authors → 8 net-new
- `brandonhimpfen/awesome-blogging` — 1 author (dup)
- `Bhupesh-V/awesome-dev.to` — 2 authors (1 company email filtered)

Clone at depth 50, extract `git log --format='%an|%ae' | sort -u`, filter company domains, dedup by email/name, insert.

## Filter additions
- Company domains to add to COMPANY_EMAIL: `@99x.lk`, `@quantiphi.com`

## Key finding
Small blog-adjacent repos that haven't been harvested yet can yield net-new prospects even after the major curated lists are exhausted. The search query `awesome <blog-related-topic>` on GitHub surfaces these. This is a viable fallback when Workflow E (topic-based theme/starter repos) and Workflow B (major curated lists) are both saturated.
