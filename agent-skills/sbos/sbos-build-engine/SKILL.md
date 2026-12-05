---
name: sbos-build-engine
description: "Use when building the SBOS build engine (prompt -> module)."
version: 1.0.0
tags: [sbos, build-engine, modules, kilocode, architecture, lyra, altair]
---

# SBOS Build Engine

The self-building platform: SBOS/Lyra turns a user's plain-language prompt into a working 24/7
business-automation module. This is the north-star product. Design doc:
`~/memory/altair-two-box-architecture.md`. Plan:
`~/.hermes/plans/2026-09-17_013500-seo-build-engine-dogfood.md`.

## Three-tier architecture
- **Altair** = translator/guide/PM — interviews the NON-TECHNICAL user in plain language -> `module_spec`.
- **Lyra** = build ORCHESTRATOR (a real Hermes agent, NOT a script) — reads the spec, plans Kilo Code
  prompts, waits, reviews the output, QAs it, re-prompts Kilo Code until it passes.
- **Kilo Code** = code generator (writes the actual code).

## Public vs private (recipe vs restaurant)
- PUBLIC free "recipe" (3 repos): Altair, SBOS/Lyra, CEO — generic capability, NO business-specific code.
- PRIVATE paid "restaurant-specific" modules: DealsDesk, SEO, etc. — integrate into SBOS, not free/public.

## module_spec — core + optional capability blocks
- core: `id`, `name`, `purpose`, `inputs`, `outputs`, `sbos_integration`.
- optional blocks: `agent` (full/worker/none + AI), `database` (own DB / own schema / tables on main),
  `cron`, `dashboard` (own / widgets / none), `anythingllm` (own / shared / none), `marketing`,
  `content_social`, `email_outreach`.
- A module = a FULL AGENT (DealsDesk/Oliabo-Lead depth): ~10 subsystems (grading, pricing, financial
  loop, vendor discovery, comms, monitoring) — NOT thin scripts. Reverse-engineer `module_spec` from
  DealsDesk + Oliabo-Lead; do not invent it thin.

## Clarification loop (core UX)
Underspecified spec -> SBOS routes the gap to Altair -> Altair asks the user in plain language ->
answer feeds back. The target user cannot code, so this loop is the primary interface, not an edge case.

## Recipe
SBOS carries generic "how to build each block" knowledge (a cron, a dashboard widget, an email
pipeline, an agent). A spec selects which blocks. Each module TYPE has a recipe — e.g. the
`dealsdesk-ecosystem` skill is the DealsDesk-type recipe.

## Loop
build -> run -> observe -> refine. Maps to initiatives 29 (Consulting), 31 (ClickStaff), 28 (Vibe
Coding), 24 (Content Factory), 26 (Affiliate), 35 (SEO Research).

## SEO dogfood module (first build)
- seo-scout agent (ecosystem.agents id 12) + Initiative #35 (6 goals).
- Data layer: SearXNG -> autocomplete + People Also Ask + related searches; proxy difficulty from SERP
  signals (domain count, featured snippet, PAA density). Exact volume/KD is PAID (Ahrefs/Semrush) —
  reserve nullable `search_volume`/`keyword_difficulty` columns in `seo_keyword_targets`.

## Support files
- `references/ecosystem-central-schema.md` — concrete schema pitfalls for creating a module's
  initiative + goals (goal_slug NOT NULL, category CHECK constraint, explicit initiative id, DB location).
