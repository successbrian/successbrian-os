# SBOS Initiative Taxonomy (2026-09-12)

Brian introduced the **Initiative** as the top level of SBOS, above Goal. This
documents the shape as of 2026-09-12. It was defined incrementally (Brian walked
it one idea at a time — "tell me these ideas one at a time"), so treat this as
the working structure, not finished.

## Hierarchy

```
INITIATIVE → GOAL → PROJECT → TASK
```

- `public.initiatives` — top level (11 rows seeded 2026-09-12; "Infrastructure
  Builds" added as id 12, priority `critical`). Columns: name, type
  (ongoing|finite), status, priority, lead_agent, stream_name, budget_amount,
  budget_spent, budget_period.
- `public.goals.initiative_id` — links a goal up to its initiative.
- `successbrian_os.sbos_projects` → `successbrian_os.tasks` — the work body.

## Top-level buckets

Three confirmed, and Brian said "there may be more than 3":

1. **Revenue** — the money.
2. **Operations** — the work that makes the money possible.
3. **Life** — personal / finite (Rice Creek move).

## Revenue items (under Revenue)

Each is a *separate* revenue item, siblings — not nested one inside another:

- **Network marketing** → Oliabo, GotBackup, GottaHaveTraffic, Le-Vel, Neumi,
  and the skins (TrafficStreemz / CryptoStreemz / AegeanVedaFlow).
- **Affiliate marketing** → systeme.io.
- **Pallet flipping** and **deal flipping** → outputs of DealsDesk.

## Operations items (under Operations)

- **Lead generation** — social media promotion, blogging, video creation, email
  outreach. Brian: it's still "something we do that makes the money", so it
  lives under Operations, not Revenue.
- **Infrastructure Builds** — daily capacity planning driven by measured
  LLM token/model usage (Chuck/Penny/Morpheus/etc).
- **DealsDesk** (the operation) — scouting, grading, pricing, sourcing.

## The DealsDesk dual-role (this caused repeated confusion)

DealsDesk is ONE name for TWO things:

1. An **Operation** — the machinery (scouts/grades/prices/sources hardware).
2. **Two revenue items** — "pallet flipping" and "deal flipping" — which
   monetize what the operation produces.

Do NOT flatten these into a single "DealsDesk revenue stream". The operation
feeds two revenue items. This same pattern (operation produces → revenue item
monetizes) is why Lead Generation sits under Operations, not Revenue.

## Three parallel taxonomies (reconciliation needed)

At 2026-09-12 three taxonomies described the same world and were NOT connected:

1. `public.initiatives` → `public.goals` (new, created this day).
2. `successbrian_os.sbos_goals` → `sbos_projects` → `tasks` (original SBOS).
3. `money_flow_systems` (12) → `money_flow_stream_groups` (39) → `money_flow`
   streams (103) — the most mature revenue taxonomy.

`money_flow_systems` already has `affiliate_partnerships` (= "affiliate
marketing") and the MLM systems (`gotbackup_mlm`, `oliabo_mlm`,
`cryptostreemz_platform`, `trafficstreemz_platform`), but NO "network
marketing" grouping. "Infrastructure Builds" exists only in #1/#2, not #3.
Reconciling these three into one hierarchy is an open project, not done.
