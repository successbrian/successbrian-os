---
name: successbrian-cms
description: "Use when working on successbrian-cms, the content engine."
version: 1.0.0
author: Altair
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [content-engine, cms, multi-tenant, postgres, blogging, launch-jacking, open-source]
    related_skills: [altair-operating-rhythm, open-source-visibility, content-monolith, anythingllm-workspace-management]
---

# successbrian-cms — Content Engine

**Trigger:** Use when building, extending, or deciding anything about
successbrian-cms, Brian's self-hosted multi-site content engine (his
open-source CMS for a 100+ blog-site portfolio, incl. the launch-jacking site).

## What it is
- Self-hosted multi-site content engine: ONE shared Postgres, many blog sites
  (tenant = `sites` table + `site_id` on every content row).
- Open-source: public GitHub repo `successbrian-cms` (sits next to
  successbrian-os). Footer credit "Powered by successbrian-cms" (default ON,
  removable per site via `sites.show_attribution`; target = CMS main site).
- "Share the recipe, never the restaurant": the generic engine is public; the
  launch-jacking intel (MunchEye scraping heuristics, bonus strategy, launch
  calendar data) stays private.

## Locked architecture decisions
- Multi-tenant via ONE shared schema + `site_id` — NOT schema-per-site /
  DB-per-site (that's the WordPress trap).
- Hybrid render: evergreen content cached/static; launch content + comments
  rendered fresh (ISR / on-demand revalidation). Postgres is the live source of
  truth; the render layer decides cache granularity. NOT fully static.
- Event-driven tool integration: CMS emits standard events
  (content.published, lead.captured, comment.posted, launch.live,
  commission.recorded) → n8n routes to tools. Do NOT bake vendor APIs into the
  CMS core (that's the SaaS-glue trap he already rejected).
- Comments: build-in (NOT Disqus/Isso) — threading (parent_id), reactions,
  email-notify = lead capture into people_unified, moderation queue, spam
  defense (honeypot + rate-limit + ip_hash). Spam is the ongoing cost.
- AI: agent-driven content generation + pgvector semantic search + AI moderation.

## Schema
- DRAFT at `/home/successbrian/content-engine/schema.sql` +
  `schema-notes.md`. Requires Brian's one-by-one approval — do NOT apply to any
  live DB (validated only via CREATE TEMP TABLE / scratch DB).
- 8 tables: sites, posts, keywords, assets, launches, affiliate_links,
  commissions, leads. 13 FKs; site_id tenant FK + index on all 7 content tables.
  sites has `attribution_url` + `show_attribution`.
- Open decisions (5): target DB name (recommend new `content_engine` DB, not
  ecosystem_central); blog_posts has no site_id today (migration mapping); leads
  vs people_unified.pipeline.leads scope; sites.status lifecycle wording;
  DealsDesk / Oliabo become sites or stay independent.

## Hosting — DO NOT assume (this caused a fight)
- NOT hosted on Node Zero (Node Zero = n8n orchestration only, Hostinger VPS
  srv1485029).
- Hosting location is UNDECIDED. Do NOT guess. Brian got angry when Altair
  assumed Node Zero, then shallowly guessed K11-Alpha ("you suggested k11 alpha.
  why?") — K11-Alpha is his compute/research box under heavy load; a public CMS
  may not belong there. ASK, don't assume.

## Tool integrations (his accounts)
systeme.io (funnel + email), hiro.fm (audio), flexifunnels (funnels), adilo
(video), livewebinar (webinars) — plus all other ecosystem tools. Wired via the
event → n8n pattern, never hardcoded into the CMS.

## AnythingLLM workspace
"Affiliate Launch Radar" (slug `affiliate-launch-radar`) — the launch-jacking
knowledge base (charter seeded).

## Working style for this project
Brian ideates in rapid terse bursts (name → comments → AI → integrations →
hosting). Capture each spec tersely, write it down, and move. Don't lecture his
own architecture back, don't assume infra facts, don't end replies with a
question.
