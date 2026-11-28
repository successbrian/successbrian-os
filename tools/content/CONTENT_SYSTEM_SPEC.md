# One Integrated Content System — Spec

**Status:** SPEC ONLY (Brian's order, 2026-11-28 12:59 CST; staged into the PM
queue the same day, registration only — nothing in this document is built yet,
and this staging published nothing). The build proceeds through the chained PM
steps listed at the end.
**Home when built:** `successbrian-os/tools/content/` on alpha (the machinery
extends CampaignsDesk's existing content spine — see §1 — it does not replace
it and is never a parallel system).
**Goal of record:** `successbrian_os.sbos_goals` row "One Integrated Content
System" (slug `content-system`).
**Extends:** the blog ramp staged earlier the same day (PM steps
blog-ramp-s1…s7, ids 14288–14294; QA checks 830–832). Where a ramp step and a
content-system step overlap, §8 states the join. The ramp is the blog slice of
this system, already moving; this spec is the whole surface set.

## The order (Brian, 2026-11-28 12:59 CST)

> "medium and substack should also be ready to go. we need a fully integrated
> system to manage content ideas, prioritization, scheduling, posting,
> analytics... this works with campaigns, Intel, and revenue"

## 1. The spine that already exists (inventory, verified live 2026-11-28)

The integrated system is an EXTENSION of machinery that already runs. Verified
on alpha (ecosystem_central) during this staging unless labeled ON RECORD:

- **Publications registry** — `campaignsdesk.publications`, 39 rows:
  wix_blog ×27, social ×5, medium ×1, substack ×1, hiro ×1, video ×1,
  email ×1, capture ×1, own_app ×1. Each row carries ref / platform / url /
  niche / serves / band / cadence_per_week / asset_kind / markets_ref /
  status. (Assets ≠ programs: a Medium publication or Substack is a
  marketing_asset node joined to what it markets by typed edges, never the
  program itself.)
- **Renditions** — `campaignsdesk.renditions`, 47 rows. One publication fans
  out into per-surface renditions (formats: article, audio_version, image_set,
  social_post; pipelines: article, audio, image_set, social_post). Rendition
  rows already carry the join fields: `campaign`, `audience`, `band`,
  `calendar_event_id`, `event_anchor`, `asset_refs`, assignee, due/target
  dates, and a state log (`rendition_state_log`). States in use: published
  (26, all Wix articles), idea (6), planned (3), briefed (3), drafted (9).
- **The 21 parked renditions** are items 153/154/155 — three SBOS posts of
  2026-10-28 — each fanned out to 8 surfaces. The Wix article published; the
  other 7 per item have sat parked since 2026-10-28: Substack article (idea),
  Medium article (idea), Hiro audio_version (planned), Facebook-personal +
  Facebook-AI-Profits + Threads social_posts (drafted), Instagram image_set
  (briefed). The fan-out pattern works; nothing ever moved it.
- **The one existing slot** — `campaignsdesk.article_slots` (0 rows, ever) and
  `assign_slot()` in `campaignsdesk/code/article_ideas.py`: ONE weekly slot,
  SuccessBrian OS audience → Brian's Medium blog ("one SBOS article per
  week"). It refuses non-SBOS-audience ideas, refuses a filled week, refuses
  double-slotting. This is the seed pattern §4 generalizes — and its target
  surface is Medium, which is why Medium already has cadence_per_week = 1 in
  the registry while Substack's is NULL.
- **A second planner surface** — `successbrian_os.publication_planner`
  (17 rows: raw_idea / format / angle / stage / origin / source_system /
  source_id) exists beside `campaignsdesk.article_ideas` (125 rows after the
  ramp tranche). Two intake surfaces is a known inconsistency; s1 decides the
  reconciliation (the desk planner is the operative one per the ramp; the
  SBOS planner is either its intake tributary or retired into it — decided in
  s1, not assumed here).
- **Analytics today** — `successbrian_os.reach_daily_activity` (168 rows,
  2026-10-28 → 2026-11-27): blog post_views total + delta (from
  `campaignsdesk.publish_metric_snapshots`, filled by blog_metrics_fill.py's
  daily pull), contacts/captured, email sent/responses (Gmail connector),
  links/clicks (linktrack_ingest every 10 min from
  campaignsdesk.outbound_clicks). Levels are live; the daily flow-capture job
  is currently DISABLED (ON RECORD — Brian's on/off call is pending in chat
  today; this design assumes flows-on and names the dependency in §6).
- **Campaigns join today** — join FIELDS exist (renditions.campaign,
  publications.markets_ref / serves / band, article band routing in
  article_router.py where bands carry a campaign); every campaign value in
  the parked set is NULL. `successbrian_os.campaigns` holds 0 rows;
  `outreach_campaign_registry` holds 4. There is no mechanism today by which
  a campaign declares a content need.
- **Revenue join today** — `public.content_finance` EXISTS with exactly the
  right shape (content_idea_id, campaign_id, cost_category, amount, vendor,
  invoice, payment status) and **0 rows** — an attribution table designed and
  never used. Revenue and expenses are recorded in SuccessBrian OS
  (public.money_flow family, business_core.income_streams ×7). No per-content
  or per-rendition revenue attribution is in use.
- **Atlas asset nodes for the Medium/Substack publications:** UNVERIFIED in
  this pass (the publications registry rows above are verified; s1 confirms
  the Atlas nodes/edges and creates any that are missing).

### Medium — readiness truth (verified 2026-11-28)

- Account: medium.com/@successbrian (ON RECORD, 2026-11-09 restart research;
  dormant a long while, last post unverified). Registry row: ref `medium`,
  "Medium — Brian Lathe", status active, cadence 1/wk, **url NULL**.
- **Posting path: there is no new automation.** Medium's Help Center (checked
  today): "Medium will not be issuing any new integration tokens for our API
  and will not allow any new integrations. All existing tokens will continue
  to work." New integrations closed 2025-01-01. Whether Brian holds a
  pre-2025 integration token is UNKNOWN — only checkable in his own Medium
  settings (BRIAN'S CALL, §9). Default design: **draft-prep + assisted**
  (desk prepares the finished piece; a human/agent session posts it through
  the web editor or the import tool).
- Canonical asymmetry (ON RECORD, 2026-11-09 research): Medium CAN canonical
  back to the Wix original (import tool or manual setting; import backdates,
  so paste-fresh + manual canonical is the freshness-preserving route).
  Medium is therefore the one syndication surface that takes the FULL piece.
- Medium content rules that bind templates (ON RECORD, same research):
  AI-generated writing cannot be paywalled; undisclosed AI text drops to
  Network-Only distribution; product/affiliate posts are the suspension
  danger zone — the educational version goes on Medium, offers live on
  Wix/Substack; Medium followers' emails are never obtainable, so every
  Medium piece routes readers to owned/Substack capture.

### Substack — readiness truth (verified 2026-11-28)

- Publication: **successbrianhub.substack.com** (handle successbrianhub),
  registry row active, url set, **cadence NULL**. ON RECORD: exactly 2 posts
  (2026-01-18 and 2026-03-04), dormant ~8 months.
- **Posting path: no official publishing API exists.** Substack's Developer
  API (terms updated 2026-01-08) covers public creator/profile data only;
  the official MCP server (2026-07) is read-only and gated to Bestseller
  publications. Community tools that post via session cookies and
  undocumented endpoints are unsanctioned and carry ToS/credential risk —
  **rejected by this design, not proposed.** Substack's own editor CAN
  schedule posts (up to ~3 months out). Design level: **draft-prep +
  assisted** — the desk prepares the newsletter version; posting/scheduling
  happens in Brian's logged-in editor session.
- Canonical: Substack has NO external canonical setting (ON RECORD) — so a
  Substack rendition is always a rewritten, shorter newsletter version
  linking to the Wix full piece, never a duplicate.
- Analytics split: the public archive API exposes per-post reaction_count /
  comment_count / restacks and subscriber counts; view counts and open rates
  are owner-dashboard only (ON RECORD). The analytics join (§6) is built on
  the public side; dashboard numbers enter by periodic owner-side capture.
- Restart mechanics (ON RECORD, 2026-11-09 research): Substack's
  recommendation digests require ≥3 published posts AND a post in the last
  30 days — Brian fails both today, so post #3 + a ≤30-day cadence is the
  mechanical unlock. A cold list restart should expect unsubscribes on the
  first sends. The list is exportable (CSV); billing runs through Brian's
  own Stripe.
- **The email-doctrine question (flagged, not settled — §9):** Substack IS
  an email surface — a post emails his subscribers. Brian's ruled doctrine
  gives email nurture of connected people to systeme.io, and the campaign
  design's channel model says blogging's stranger leg CONVERGES at opt-in
  into the one nurture phase (systeme.io + Hiro + Adilo). How Substack's own
  list fits that convergence is not settled by any ruling on record.

## 2. Function one — IDEAS (one intake)

- Every source files into the ONE planner (`campaignsdesk.article_ideas`):
  intel processes per the 2026-11-28 intel evaluation (price intel → deal
  candidates, MLM scout → scam-watch signals, bubble prints → bubble blog,
  RSS/Tier-2 content-worthy prints), Brian's captures, desk research
  (competitor scan / readership analysis outputs), and campaign content needs
  (§7). The meme idea box remains the social surface's receptacle, filed
  under the same rule.
- Every idea carries, before it counts as a plan: surface/publication,
  audience, target phrase (SERP-evidence per the blog_planning skill; never
  invented volumes), tier, angle, **source tag** (which process/person
  filed it — data-model extension, s2), and positioning status.
- Deduplication is a rule, not a hope: one record per topic per surface;
  a duplicate's material merges into the existing record (skill rule,
  enforced by the s2 machinery check on normalized topic + serves_ref).
- Statuses stay honest: idea → drafting → scheduled → published. Seeded or
  imported records start at idea.

## 3. Function two — PRIORITIZATION (the ranker)

- The ranker scores positioned ideas for slot-filling. Inputs: (a) expected
  position in Brian's chain — visits → contacts → revenue (phrase tier and
  SERP evidence, audience band fit, the surface's historical conversion);
  (b) ready-bank depth per surface (a surface below its bank floor outranks
  a surface at depth); (c) campaign calendar pull (§7 — a campaign with a
  dated need pulls its content up); (d) freshness (intel-sourced ideas
  decay; a price-drop idea is worth less next week).
- **Ranking basis: DEFAULT.** The default rank order follows the
  visits → contacts → revenue chain. A ranking-basis question is OPEN with
  Brian (money-first vs goals-first vs certainty-first, asked 2026-11-28);
  the ranker ships on the stated default, marked DEFAULT in its code and
  records, and the basis is a configuration value — when Brian rules, the
  basis changes by configuration, never by rebuild. Nothing in this spec
  invents his answer.
- Decision doctrine applies (Brian, 2026-11-28): the system ranks and does
  the best; only what multiple tries cannot solve surfaces to Brian. The
  ranker's output is the week's proposed slot fills (§4); ties, gate
  conflicts, and below-threshold weeks are the residue that surfaces.

## 4. Function three — SCHEDULING (slots on the one calendar)

- The Medium slot's pattern generalizes: `article_slots` extends from one
  hard-coded slot to per-publication weekly slots (publication_ref, week,
  idea_id) with the same refusal rules (wrong audience refuses, filled week
  refuses, double-slotting refuses).
- Slot set at v1: the 2 live Wix blogs (built by blog-ramp-s1 — §8), Medium
  1/wk (already the registry cadence), Substack 1/wk (proposed cadence —
  s5 sets it in the registry; the ≤30-day digest rule is the floor it
  protects), plus rendition slots fanning out from each filled publication
  slot (audio/social/video renditions inherit the parent slot's week with
  per-surface offsets).
- All slots land on the one ecosystem calendar through Atlas (skill rule).
  **Carry-forward law applies** (Brian's standing calendar law): a missed
  slot reschedules; it never vanishes and is never counted as handled.
- Wednesday sittings and campaign dates are calendar inputs, not
  competitors: scheduling reads them, it does not override them.

## 5. Function four — POSTING (honest automation levels)

Write once, render per surface: one positioned idea → one canonical
publication → renditions adapted per surface. Automation levels are stated
per surface from §1's verified reality — no surface is described as
automatable that is not:

| Surface | Level | Path |
|---|---|---|
| Wix blogs | Desk pipeline (existing) | The flow that published 26 posts; desk gates apply |
| Medium | Draft-prep + assisted | Editor/import posting; canonical to Wix; legacy-token upgrade ONLY if §9.2 resolves yes |
| Substack | Draft-prep + assisted | Desk prepares newsletter version; scheduled in Brian's editor session; no cookie tooling, ever |
| Hiro (audio) | Rendition prep + assisted | audio_version renditions; Hiro is a nurture leg (§7) as well as a surface |
| Social (FB/Threads/IG) | Drafted renditions → existing connectors/gates | The drafted social_post / briefed image_set pattern already exists |
| Video | Existing flagship pipeline | TV pipeline runs are the seed; derivatives inherit slots |

- Per-surface adaptation rules ride in the rendition templates:
  measurement-only language (no judgment words; "cheap" never appears);
  core articles (the funnel: statistics/images/charts/video, AEO, sell and
  share) carry NO judgment phrases anywhere including the draw; outlier
  articles may use a judgment phrase only as the drawing-in SEO phrase
  (Brian's blog-writing harness constraint, 2026-11-22).
- Medium template adds: AI-disclosure line, educational-not-offer framing,
  capture route to owned/Substack. Substack template adds: rewritten
  shorter form, link to the Wix full piece, no duplicate text.
- **Release gates are untouched by this design.** Posting machinery prepares
  and, where a desk gate already authorizes a flow, executes through it;
  anything outward still passes the desks' existing release gates and
  Brian's approval-scope law. This system manages and schedules; it does
  not widen what may be sent or published without the standing gates.

## 6. Function five — ANALYTICS (close the loop)

- Per-publication and per-rendition metrics land in
  `publish_metric_snapshots` generalized beyond blogs: Wix (existing daily
  fill), Medium (public post stats — claps/responses as publicly visible;
  limited and labeled as such), Substack (public archive API:
  reactions/comments/restacks + subscriber counts; opens/views by periodic
  owner-side dashboard capture, labeled owner-sourced).
- Snapshots roll into `reach_daily_activity` under platform rows for medium
  and substack beside the existing blog/contacts/email/links rows, so the
  Sunday reach snapshot and readership analysis read one table.
  DEPENDENCY: flows (clicks/views over time) require daily flow capture ON —
  currently disabled, Brian's call pending today. Levels work without it;
  flow-grade readership waits on it, and QA (§10) reports that state
  honestly rather than papering over it.
- Analytics feed three consumers: (a) each blog's readership_analysis
  planning item (evidence instead of one-off research); (b) the ranker —
  what performed earns more slots, what didn't is merged/expanded/improved
  per Brian's no-kill rule; (c) revenue attribution (§7).

## 7. The three integrations

**Campaigns.** A campaign declares content needs (audience, angle, dates,
enrollment target) into the planner as campaign-tagged ideas; the ranker
weighs the campaign's calendar pull; scheduled content carries the
campaign's enrollment links through the existing linktrack machinery, and
**enrollment-button clicks WITH identity** — Brian's ruled watched signal
(2026-11-18) — flow back attributed to campaign + publication + rendition.
This is the blogging channel of Brian's campaign architecture: stranger
(search/social) → campaign (the content's angle) → opt-in (capture doors)
→ the one nurture phase. Content is the stranger + campaign legs' machinery
for its channels; it does not build a second nurture system.

**Intel.** Intel processes file ideas with source tags (§2) under the
evaluation's one content-filing rule; analytics and readership results flow
BACK — reach/readership evidence is an input to intel processes that watch
audiences (blog competitor/readership intel, tier-3 ads→content feedback),
so the loop is two-way. Dead-end intel (a process whose prints file ideas
nobody's ranker ever picks) becomes visible in the ranker's residue report
instead of dying silently.

**Revenue.** Each publication/rendition carries campaign attribution
(renditions.campaign — exists, to be populated) and cost/revenue attribution
through `public.content_finance` (exists, 0 rows — s2 activates it: a
content row's costs and its attributed revenue land against content_idea_id
+ campaign_id). The visits → contacts → revenue chain becomes queryable
PER SURFACE: which surfaces produce contacts, which produce revenue, at
what content cost. Revenue itself is still recorded once, in SuccessBrian
OS (money_flow / income_streams) — content_finance is the attribution join,
never a second ledger.

## 8. Relation to the blog ramp (extends, never replaces)

- blog-ramp-s1 (per-blog weekly slots, 2 live blogs) is this system's §4
  machinery for the blog surfaces — the content-system scheduling step (s3)
  GENERALIZES s1's slot machinery to Medium/Substack/renditions; it does
  not build a second slot system, and s1 is not re-done.
- blog-ramp-s2 (Gamma drafting) is the production capacity §5 consumes.
- blog-ramp-s4/s5 (price-intel feed, MLM-death feed) are §2's first two
  intel feeds; the content-system data-model step (s2) generalizes their
  filing pattern (source tags, dedupe) instead of inventing a new one.
- blog-ramp-s3/s6/s7 (package completion, phrase digs, bubble package) stay
  ramp-owned; this system consumes their outputs as planner state.
- QA 830–832 (cadence / bank / stuck, blog-fleet) stay live; §10's checks
  add the cross-surface layer beside them, not over them.

## 9. BRIAN'S CALL items (flagged, never assumed)

1. **Substack's email role.** Substack posts email his subscriber list.
   Brian's doctrine: systeme.io holds email nurture for connected people,
   and channels converge at opt-in into the one nurture phase. Does the
   Substack list stand as its own opt-in door feeding that same nurture
   phase (this spec's working assumption for design purposes), or does
   Substack stay publish-only with all capture routed to systeme.io
   surfaces? The record does not settle it; s5 designs for the assumption
   and flags the divergence until he rules.
   **SETTLED 2026-11-28 13:24 CST by Brian's ruling — see the Addendum at the end of this spec.**
2. **Medium legacy token.** If Brian's Medium account holds a pre-2025
   integration token (checkable only in his own account settings), Medium
   posting upgrades from assisted to API draft creation. If not, assisted
   is the permanent honest level. Nobody creates or requests credentials
   in this build.
3. **Substack founding cluster.** Open with Brian since 2026-11-12: fold
   the founding article cluster into a candidate blog at launch, or keep
   Substack as the feeder with typed cross-links? It shapes Substack's
   slot content in s5; the restart (post #3) does not wait on it.

## 10. QA (registered pending-build with this staging)

Registered under PM project `sbos-content-system`, enabled=false until the
machinery exists (honest state, same pattern as QA 827/828):
- `content-system-cadence-current` — every slotted surface met its weekly
  cadence or carries a carried-forward slot (never a vanished one).
- `content-system-attribution-current` — published renditions carry
  campaign attribution + a content_finance join; enrollment clicks resolve
  to publication + rendition.
Checks enable at the QA step (s8) when their machinery exists.

## PM chain (staged with this spec; pri 50, origin brian)

Umbrella `content-system` (kind project, DONE as registration) →
s1 `content-system-s1-inventory-joins` → s2 `content-system-s2-data-model` →
s3 `content-system-s3-prioritization-scheduling` → s4
`content-system-s4-medium-readiness` → s5
`content-system-s5-substack-readiness` → s6 `content-system-s6-posting-paths`
→ s7 `content-system-s7-analytics-joins` → s8 `content-system-s8-qa`.

---

## Addendum — 2026-11-28 13:24 CST: Substack email is part of campaigns and nurture; a unified subscription registry is required (Brian's ruling)

**Brian's ruling (2026-11-28 13:24 CST, verbatim):** "substack's email features are part of the email campaigns and nurture. we should know who is subscribed to what through both substack, systeme.io, and others, so that we still go get the important things out to everyone"

Where this addendum conflicts with the sections above, this addendum governs. The earlier text stands as history.

### B1. §9 item 1 — SETTLED

§9 item 1 asked whether the Substack list stands as its own opt-in door feeding the one nurture phase (this spec's working assumption) or stays publish-only. **Brian's ruling settles it, and goes further than the assumption:** Substack's email features are part of the email campaigns and nurture system — Substack is an email surface of that system beside systeme.io, not publish-only and not a silo. The "own opt-in door" framing is superseded: the question is no longer which side of a wall Substack's list sits on, but one subscription picture across all the email surfaces (B3). Recorded as PM decisions on the umbrella step (14309) and on s5 (14315); s5 designs to this ruling, and the "flagged until Brian rules" clause in its title is discharged.

### B2. What this changes in the sections above (by reference)

- **§1 (Substack readiness):** the "email-doctrine question (flagged, not settled — §9)" is settled by this ruling. Substack's list is a campaign/nurture email list.
- **§5 (Posting):** a Substack rendition is an **email-capable campaign/nurture rendition** — publishing a Substack post IS an email send to its subscribers, inside the campaign/nurture system. The honest automation level is unchanged (draft-prep + assisted; editor scheduling), and the desks' release gates are unchanged.
- **§6 (Analytics):** Substack subscriber state joins the analytics picture through the registry (B3) — who is subscribed is a denominator beside reactions/comments/restacks.
- **§7 (Campaigns):** the nurture phase's email legs are systeme.io AND Substack (Hiro and Adilo remain the audio/video legs). The campaign-system design record (CAMPAIGN-SYSTEM-DESIGN.md) carries the same ruling in its nurture-phase section, added the same day.

### B3. Required component — the unified subscription registry

The requirement is Brian's ruling; the shape below is design, labeled as such.

- **What it is:** per-person × per-surface subscription state — who is subscribed to what, on which surface — across Substack, systeme.io, and others (Medium followers, Hiro, and future surfaces as they come).
- **Sources:** each surface's own subscriber/contact list — the Substack subscriber list, systeme.io contacts, and each further surface's list through its own route.
- **Purpose (Brian's words):** "so that we still go get the important things out to everyone" — routing reads the registry so an important message reaches each person through a surface they are subscribed on, without duplicates and without misses.
- **Honest note:** per-surface subscription export/API availability is verified in the registry build step, not assumed in this spec. Substack and systeme.io both expose subscriber/contact lists through their own routes; the exact routes are build-time verification, and nothing here invents them.
- **Build home:** PM step `content-system-s2b-subscription-registry`, added 2026-11-28 — inserted after s2 (data model) and before s3, so the people-side data foundation lands with the content-side one, ahead of the steps that consume it (s5 Substack readiness, s6 posting paths, s7 analytics joins). The placement rationale is recorded with the step.
