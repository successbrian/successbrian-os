# Workspace Slug Reconciliation — 2026-09-11

Concrete audit result from a full ecosystem investigation. Snapshot — will drift as fixes land, but the *shape* of the mismatch is durable.

## Source of truth
- AnythingLLM SQLite: `/home/successbrian/anything-llm/storage/anythingllm.db`
  (also mirrored at `/home/successbrian/anything-llm/server/storage/anythingllm.db`)
- 22 real workspaces.

## Ghost slugs (referenced in money_flow, missing in SQLite)
| money_flow slug | should map to |
|---|---|
| cryptostreemz | cryptostreemz-mlm-skin |
| gotbackup | gotbackup-mlm-business |
| trafficstreemz | trafficstreemz-mlm-skin |
| affiliate-promotion | CREATE |
| muncheye | CREATE |

## Orphan workspaces (exist, no stream wired)
- aegeanvedaflow-mlm-skin
- ai-agency
- ai-appliances-coaching
- gotta-have-traffic-mlm-business  (GHT product — missing stream)
- rural-freeze-prep
- zilara-mlm-business  (Zilara product — missing stream)
- sbos-tools-services  (infra, intentional)
- ecosystem-archive  (intentional)

## Missing MLM products (have workspace or memory ref, NO money_flow stream)
- Zilara (alkaline water) → zilara-mlm-business
- Gotta Have Traffic (GHT) → gotta-have-traffic-mlm-business
- AegeanVedaFlow → aegeanvedaflow-mlm-skin

## Actual workspace slug list (22)
aegeanvedaflow-mlm-skin, agent-ecosystem, ai-agency, ai-appliances-coaching,
contactflowcrm, content-seo, cryptostreemz-mlm-skin, dealsdesk, ecosystem-archive,
gotbackup-mlm-business, gotta-have-traffic-mlm-business, hardware-fleet,
infrastructure-nodes, oliabo-campaign, people-pipeline, personal-finance,
real-estate, rural-freeze-prep, sbos-tools-services, trafficstreemz-mlm-skin,
zilara-mlm-business

## Content infrastructure state (ecosystem_central) — for context
- content_ideas: 110 (all 'suggested'), content_briefs: 27, content_publications: 0
- content_revenue: 0, seo_keyword_targets: 672 (0 performance rows)
- youtube_channels: 4 (all competitor placeholders), youtube_videos: 4
- content_platforms: 9 (YouTube, TikTok, IG Reels, YT Shorts, LinkedIn, X, Blog, Newsletter, FB Reels)
- content_monolith.pieces: 12 idea, 1 drafting, 0 published
- blog_posts: 9, blog_ideas: 6, blog_keywords: 98, blog_content_plan: 8

## DB access notes
- `money_flow` / registry tables: `psql -h 127.0.0.1 -U memory_writer -d ecosystem_central` (see ~/.pgpass)
- `content_monolith.*` schema: requires `sudo -u postgres psql -d ecosystem_central` (memory_writer lacks permission)
- money_flow streams: 103 total — 37 primary, 37 secondary, 23 support, 6 pre-revenue
