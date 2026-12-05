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

**The flow this spec implements:** `tools/content/BLOGGING_FLOW.md` (compiled 2026-11-28) — the canonical blogging flow statement every seat works from; strategy of record: `tools/content/BRIAN_BLOGGING_SOCIAL_STRATEGY.md`.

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

---

## Research Addendum — 2026-11-28: best-way findings folded in as design inputs (RESEARCH, not rulings)

**Source:** deep research commissioned by Brian's order (2026-11-28 13:28 CST:
"dig deep to find out how to do all this in the best way possible") —
`research_notes/integrated-content-system-best-way-20261128-1928/report.md`
(read 2026-11-28; per-source notes in the same folder). Everything in this
addendum is RESEARCH — web-derived design input for the build steps. It is
not Brian's ruling on anything. Where research and a recorded ruling of
Brian's conflict, the ruling stands and the conflict is flagged, never
silently resolved (the one such conflict is filed on PM step 14321 and on
the Dec 2 sheet under D3a — it does not appear in this spec as a change).
Where this addendum conflicts with the sections above, this addendum
governs as the later design input; the earlier text stands as history.

### R1. Operating model — one canonical pillar, platform-native derivatives, human gate

- **One canonical pillar per blog per week on the owned site** (the Wix blog
  is the canonical home), published first and allowed to index, then
  atomized into platform-NATIVE derivatives — never verbatim cross-posts.
  2026 evidence: platforms actively penalize detected reposting (Instagram
  deprioritizes reposts; LinkedIn buries copy-paste-feeling posts); the
  working pattern is "one strong core idea, then transform it into
  platform-native formats" (report §1). Adaptation depth by surface is in
  the report's §1 table (Substack ~30–50% rewrite; social = single-claim
  splinters, rewritten not excerpted; audio scripted from the pillar
  outline; video one insight per short).
- **Mandatory human voice/fact/example gate before publish.** The pillar
  passes a core-sheet test first — claim in one sentence, steps in order,
  one concrete first-hand example — and a human pass adds the example,
  checks every fact/stat, and owns the voice before anything downstream is
  made. Derivatives inherit the gate (a human approves each derivative's
  hook + CTA). **This aligns with and strengthens this spec's existing QA
  design** (§5's template rules and §10's checks): the gate is the
  human-ownership half of those checks, now named as an explicit
  pre-publish step in the workflow rather than only a template property.
- **Cadence floors (research):** consistency across weeks beats volume
  within a week (Buffer 26-week study of >100,000 users: posting in 20+
  weeks earned ~450% more engagement per post than posting in ≤4 weeks).
  Floors: 1 pillar/week; Substack 1 issue + 3–5 Notes/week (R4); Medium
  1–2 imports/week max (R3); social 3–5 posts/week drawn from the pillar;
  1 planned week off per quarter, pre-banked.

### R2. Prioritization — adapted RICE (RESEARCH PROPOSAL for s3)

- Candidate ranker formula: **(Reach × Impact × Confidence) ÷ Effort**
  (Intercom RICE model, report §1). For this fleet: Reach = real demand
  signals (Search Console queries, audience questions, Notes/email
  engagement — never invented volumes); **Impact = revenue proximity**
  (1 = pure awareness … 3 = directly feeds an enrollment/recruiting step);
  Confidence = evidence (a prior adjacent piece produced contacts; direct
  audience requests); Effort = person-hours including per-surface
  adaptation. ICE (Impact × Confidence × Ease) as the fast backlog triage.
- **Status: RESEARCH PROPOSAL.** s3 implements this formula under §3's
  DEFAULT basis (visits → contacts → revenue) — the formula operationalizes
  the default chain (Impact IS the chain's revenue-proximity read); it
  does not replace the basis. When Brian's ranking ruling lands, the basis
  changes by configuration as §3 already provides. No source endorses
  ranking on search volume alone — that is the scaled-abuse pattern in R5.

### R3. Medium rendition rules (hard template rules)

- **API: dead for new integrations — manual only, permanently.** New
  integration tokens closed 2025-01-01; the API repo is archived; plan for
  manual import/publish forever and never build on unofficial APIs or
  browser automation (Medium blocks automated browsers). This confirms
  §1/§5's draft-prep + assisted level as the permanent honest level
  (absent §9.2 resolving yes on a legacy token).
- **AI policy (Medium Help, updated 2026-11-11, verified live by the
  researcher):** AI-generated writing (majority AI, little/no editing)
  **may not be paywalled — disclosed or not**; penalty is paywall removal
  and/or Partner Program revocation. Undisclosed AI-generated **or**
  AI-assisted text is limited to **Network-Only distribution**. Where
  AI-generated text is kept, disclosure must appear **in the first 2
  paragraphs**. No disclosure is required for outlining, spell/grammar, or
  fact-checking help. AI images must be captioned. AI SEO/affiliate spam
  and AI rewrites of others' work are prohibited. **These are hard rules
  in the Medium rendition template** (s4 carries them), alongside §5's
  existing AI-disclosure line and educational-not-offer framing.
- **Partner Program is a sideline, not the business:** it pays on
  paying-member reading time (a read counts after 30 seconds) +
  engagement; Medium publishes no per-read rate, and anyone quoting a
  reliable RPM is guessing. The money is in the owned offer the story
  links to (first-party promotion of your own business/list is allowed).
  Medium's job in this system is distribution + capture routing to
  owned/Substack surfaces — already §5's design; this is its evidence note.

### R4. Substack rendition rules (folds into s5)

- **No publishing API — confirmed.** Developer API = public profile data
  only (approval-gated); official MCP = read-only, Bestseller-gated
  (launched 2026-07-06); Buffer/Typefully schedule Notes only.
  Cookie-based tools stay rejected (§1). Editor-native scheduling is the
  posting path.
- **Cadence: 1 long-form post/week + 3–5 Notes/week** (playbook
  convergence, report §2) — s5 sets the registry cadence to 1/wk per §4
  and adds Notes as a rendition type with its own weekly count, since
  Notes/restacks/comments are the discovery mechanic, not the posts alone.
- **Restart playbook for successbrianhub** (2 posts, dormant ~8 months;
  this sequence is s5's work plan):
  1. Update the About page first — restate what the publication now is
     (focus has shifted since the dormant posts).
  2. First post back = **re-permission / acknowledgment post**: acknowledge
     the absence, remind readers how they subscribed, restate the
     publication's purpose, make unsubscribe easy and explicit, include
     real value, and ask a reply-eliciting question (replies signal Gmail
     the mail is wanted). Expect a wave of unsubscribes — that is healthy
     list hygiene, not failure.
  3. **Seed 3–5 strong posts** published/staggered over 1–2 weeks before
     any promotion push, so arrivals from recommendations/Notes land on a
     live publication (this also satisfies §1's digest unlock: ≥3 posts +
     a post within 30 days).
  4. **Recommendations on** — recommend 5–10 genuinely aligned publications
     first; reciprocity is the largest free growth source.
  5. **Prune after 4–6 sends** with Substack's Prune inactive subscribers
     tool (export first; paying subscribers and native signups are never
     pruned); manually remove imported readers who never engage.
- **Network share evidence (dated):** recommendations + the app drive
  **50% of all new subscriptions and 25% of new paid subscriptions** —
  Substack's own figure, **February 2024**, the latest official number
  (report §2). 2026 practitioner claims (~half of subscriptions via
  app/feed) are consistent but unofficial; treat 50/25 as the sourced
  baseline, not a current measurement.
- **Canonical: UNVERIFIED — sources conflict.** Two sources state Substack
  offers no canonical-URL setting; a third claims a Settings → SEO
  override exists. The design therefore KEEPS §1's rule (Substack
  rendition = genuine shorter rewrite, different title/intro/structure,
  published after the owned post, linking to Wix), and s5 carries a
  one-time verification item: check the publication's own dashboard
  settings once and record what is actually there.

### R5. Failure-mode guardrails — scaled content abuse and the fleet's standing defense

- **The policy:** Google's scaled content abuse policy (introduced
  **2024-03-05** with the March 2024 core update; enforced through the
  2025–2026 spam/core updates) targets "large amounts of unoriginal
  content that provides little to no value, **no matter how it's
  created**," and its examples explicitly include **"spreading output
  across multiple sites to hide its scale"** and generating separate pages
  for every query-variant. Enforcement is SpamBrain algorithmic demotion
  (silent) plus manual actions (Search Console notice + reconsideration);
  a manual action can also kill Google Ads/AdSense eligibility for the
  destination. No volume threshold is published — volume + low value +
  manipulative intent is the test.
- **The compliant difference (Google's own guidance, Feb 2023,
  unchanged):** AI is not banned; helpful, original content is rewarded
  however produced. Compliant operation = **original information gain per
  page** (first-hand experience, data, examples) + **human editorial
  ownership** + fewer pages + no near-duplicate pages across the portfolio
  for keyword variants + noindex/delete thin pages rather than leaving
  them.
- **Standing defense note for the fleet:** Brian's existing gates ARE
  this defense — a unique data source per blog (planning item pp03), the
  full planning package before launch, competitor scan + readership
  analysis per blog, and the human gate (R1). The portfolio must behave
  as ONE editorial operation with distinct, genuinely-served niches, each
  carrying its own demand evidence — never filler volume across many
  front doors. This binds the ranker (s3) and the intel feeds
  (blog-ramp-s4/s5) in particular: ranker or feed output that would
  produce near-duplicate cross-blog pages for query variants is a gate
  failure, not a slot fill. (The same note is filed in the blog-ramp
  summary, §5.)

### R6. Where the rest of this research landed

- Registry design inputs (email-keyed master registry held outside any
  sender, systeme.io API/webhook sync, Substack batch sync, export
  hazards, consent rules, exactly-once send plan) + the one flagged
  research-vs-ruling conflict (global vs per-campaign opt-out
  suppression): recorded as decision notes on **PM step 14321**
  (content-system-s2b-subscription-registry), 2026-11-28. The conflict is
  flagged, not resolved — Brian's per-campaign ruling stands.
- Attribution stack (UTM discipline, promo codes, self-report field, GA4
  + systeme.io first-touch fields, sale-webhook join, first-touch vs
  last-touch reads, clicks-only decisions under Apple MPP): recorded as a
  decision note on **PM step 14317** (content-system-s7-analytics-joins),
  2026-11-28.

---

## Addendum — 2026-11-28 13:43 CST: Medium and Substack are free-content surfaces; paid content lives in courses and tools (Brian's ruling)

**Brian's ruling (2026-11-28 13:43 CST, verbatim):** "I am not trying to build paid medium or paid substack. my intent with both is free content. I will put paid content as courses and other tools (saas)"

Where this addendum conflicts with the sections above — including the Research Addendum — this addendum governs. The earlier text stands as history.

### C1. What this settles

Medium and Substack are **FREE-content surfaces only**. There is no Medium Partner Program paywall strategy and there are no paid Substack subscriptions in this system. Both surfaces' job is audience-building and flow into Brian's own offers; paid content lives in courses and other tools (SaaS) on his own platforms. Rendition design for both surfaces points enrollment at those courses/SaaS offers.

### C2. Consequences for the Research Addendum's framing (R3/R4)

- **Medium (R3):** the research's paywall rule — AI-generated writing may not be paywalled — is a **NON-ISSUE for Brian's use**: nothing goes behind Medium's paywall, so the rule never binds. The AI **disclosure** rule still governs in full, because it sets the distribution tier (undisclosed AI-generated or AI-assisted text is limited to Network-Only distribution), paywall or no paywall. R3's "Partner Program is a sideline" note is superseded in one respect: the Partner Program is not a sideline — it is **out of scope entirely**.
- **Substack (R4):** Substack metrics are **free subscriber growth + nurture flow, never paid conversion**. Of the network-share figure in R4 (50% of new subscriptions / 25% of new paid subscriptions — Substack's own figure, February 2024), the paid half is **irrelevant to Brian's model** and is marked so; the free-subscription half remains the growth evidence. The restart playbook in R4 targets free growth only.
- **Build scope removed:** s4 (14314) carries no Partner Program or paywall work; s5 (14315) carries no paid-tier work. Recorded as PM decisions on both steps the same day.

### C3. The objective — maximize free growth and readership

**Brian's objective (2026-11-28 13:44 CST, verbatim):** "yes, I'm trying to maximize free growth and readership through medium and substack"

The success measure for both surfaces is **maximized free growth and readership** — free subscribers, readers, and reach. The growth machinery in this spec is aimed at that measure and judged by it: the Substack restart playbook and recommendations engine (R4), the Notes cadence, and the platform-native rendition design on both surfaces. No metric from a paid model (Partner Program earnings, paid subscription conversion) counts toward success on either surface.

---

## Addendum — 2026-11-28 13:48 CST: Substack comes first and is the deep home; Medium is the teaser layer (Brian's ruling)

**Brian's ruling (2026-11-28 13:48 CST, verbatim):** "medium is for shorter teaser articles that drive all attention toy substack blog. that means substack articles come first. substack is deeper, longer,... and connectes to other deeper nurture tools. substack interlinks articles. substack wants SEO and AOE attention"

Glosses: "toy" = "to my"; "connectes" = connects; AOE = AEO (answer-engine optimization).

Where this addendum conflicts with the sections above — including the Research Addendum — this addendum governs **for the Medium/Substack pair**. The earlier text stands as history.

### D1. The architecture for the pair

- **Production order: SUBSTACK FIRST.** The deep article is written for Substack first; the Medium teaser derives from it. For this pair the pipeline runs Substack → Medium, never the reverse.
- **Substack is the deep home.** Articles are longer and deeper. Articles **interlink** with each other inside the publication — an internal link web, not isolated posts. Substack pieces are built for **SEO and AEO attention** (search engines and answer engines). From Substack, articles connect onward to the **deeper nurture tools** — the nurture stack (the Hiro / Adilo / systeme.io legs of the one nurture phase).
- **Medium is the teaser layer.** Medium pieces are shorter teaser articles whose job is to drive attention to the Substack piece. For this pair, Medium is a feeder, not a destination.

### D2. Supersession of the Research Addendum framing (R1/R4) — for the pair only

The Research Addendum's operating model (R1: one canonical pillar on the owned Wix site, atomized into platform-native derivatives) and its Substack framing (R4, carried into §5: the Substack rendition is a rewritten shorter newsletter version linking back to the Wix piece) are **superseded for the Medium/Substack pair** by this ruling. For the pair: the canonical piece lives on **Substack**; the Substack version is the **longest, deepest** version, not a shorter rewrite; and **Medium** carries the shorter version — a teaser pointing at Substack, not a full piece canonicalled to Wix. The R1 model otherwise stands for the other surfaces. The research sections are not rewritten; they stand as history.

### D3. Open join — how Substack relates to the Wix blog fleet (UNDECIDED)

Brian has **not** ruled on how the Substack deep pieces relate to the Wix blog fleet: whether the same piece also runs on a blog, whether the blogs act as another teaser layer for Substack, or whether the two run as separate lines. This is recorded as a named **open join**. Nothing in this addendum, and no build step under it, may presume a resolution; s5 designs the Substack publication on its own terms and leaves the Wix join open until Brian rules. The same open join is noted on the PM umbrella step (14309).

---

## Addendum — 2026-11-28 14:50 CST: Visitor identity — tool-page and rendition interactions resolve to people.people where signalled (Brian's requirement)

**Brian's requirement (2026-11-28 14:50 CST, verbatim):** "tools pages should seek to determine who the visitor is, if possible and integrate it to a people.people record, if possible"

### The requirement in this system's terms

- **Scope.** The successbrian.com tool pages (join, events, ask, get, book, me) and ecosystem public pages generally — wherever a visitor interacts with a surface this system manages.
- **Signal-based resolution.** Where an identity signal exists — a tracked link the person clicked (linktrack already carries identity for enrollment clicks; Brian's 2026-11-18 ruling: "we are really watching clicks to the 'enrollment' button links -- and who did it"), a registration or join action, a submitted form — the interaction resolves through the existing SBOS Identity Resolution machinery (`tools/ecosystem_intel/identity_resolution.py`, ~3,948 profiles on record) and attaches to that person's `people.people` record in `people_unified`.
- **Analytics consequence (s7).** The readership and attribution joins are **per-person where signalled**, not only per-surface aggregates: a rendition's readers and a tool page's actors join to `people.people`, which is what makes the visits → contacts → revenue chain attributable to people rather than only to surfaces. This strengthens s7; the requirement is recorded on step `content-system-s7-analytics-joins` as a PM decision.
- **The hedge is the scope.** "If possible" governs: a cold anonymous visit with no signal stays anonymous. No identification is promised without a signal, and no cross-site fingerprinting or similar tricks are used to manufacture one. Identification is signal-based only.
- **New people enter by the ruled doors only** (the opt-in and system-enrolled doors, ruled 2026-11-18) — never as silently-created records from a bare page view.
- **Known join, not resolved here.** The identity machinery's documented anchor is `people.identity_people` (social-profile resolution). How visitor signals enter that machinery, and how `identity_people` relates to `people.people`, is design work for s2/s7 — labeled so no build step presumes it.

---

## Addendum — 2026-11-29 12:45 CST: Content Review Item 1 answered — many articles on Substack; the selection is fluid (Brian's answer)

**Brian's answer (2026-11-29 12:45 CST, verbatim):** "many articles will be on substack. and what goes there may change over time."

This answers Item 1 of the combined discrepancy review (Substack library/search hub vs owned-site search hub). Recorded in its own shape — it is **not** a hub ruling:

- **Settled:** many articles will live on Substack — it is a real home for a large part of the collection, not merely a newsletter copy of the owned site. s5 designs the Substack publication as that home (deep pieces first, interlinked, per the 2026-11-28 13:48 ruling), at real scale.
- **Settled:** what goes there is NOT fixed — the assignment of articles to Substack may change over time (fluid, revisable; the system manages the selection as things evolve). No step may freeze a permanent article-to-Substack assignment rule from this answer.
- **Not ruled:** an exclusive search-hub designation for either Substack or the owned site. The binary framing is superseded by this answer. The **open join in §D3** (how Substack deep pieces relate to the Wix blog fleet) remains open, but in this fluid sense — a selection the system manages and revises — not as a pending binary awaiting a hub verdict. Nothing in this addendum, and no build step under it, may presume an exclusive-hub resolution in either direction.

## Series template

Document-driven series (hubs + flow + outliers) follow  (codified 2026-12-05, Brian's order). First worked example: the Upline series.

## Series-format content ideas — agent-built clusters (Brian, 2026-12-05 02:43 CST)

The series format (`tools/content/SERIES_TEMPLATE.md`) is a TYPE of content idea in this
system, not a one-off production. The ecosystem builds these itself:

1. **Intel in.** Material arrives through the standing intake (Inteldesk collectors, the
   clerk, captures) as it does for every content idea.
2. **Connection pass (Sonic).** Sonic — the wide-context lane, per the context-routing rule
   (work needing ~65K context runs on Sonic; lower-context work rides Penny/Morpheus task
   lists) — sweeps new and existing intel for connections: shared people, companies,
   dates, documents, money flows. A connection is recorded only with its evidence attached.
3. **Cluster proposal.** When connections, primary documents, and an unpublished joined
   analysis exist together, an agent assembles a cluster proposal in the one intake,
   typed as a series cluster and shaped by the template: candidate Hub 1/2/3, a flow
   order, outliers. Proposers: Altair, Meghan, the Board, or other spun-up agents.
4. **Research tasks.** The proposing agent creates tasks (PM steps / board items) that
   other workers add research to; the cluster fills in collaboratively rather than being
   researched by one agent alone.
5. **Verification (Einstein).** Einstein, the judge tier, checks the load-bearing
   connections and claims before a cluster is called ready. Unverified connections stay
   labeled as unverified.
6. **Residue to Brian.** Only what the system cannot settle surfaces: the go to draft in
   full, and the publish go. All standing gates (draft gate, approval law) are unchanged.

First worked example: the Upline series (December 2026), assembled by hand in chat — the
pipeline above is that assembly, mechanized.
