# Ecosystem Events System — Spec

**Status:** SPEC ONLY (Brian's order, 2026-11-28 14:43 CST; staged into the PM
queue the same day, registration only — nothing in this document is built yet,
and this staging published nothing and shared nothing).
**Home when built:** `successbrian-os/tools/events/` on alpha.
**Goal of record:** `successbrian_os.sbos_goals` row "Ecosystem Events System"
(slug `events-system`).
**Public face:** `events.successbrian.com` (naming-map assignment, 2026-11-28 —
see §7 for the domain dependency).
**Sits beside:** the One Integrated Content System
(`tools/content/CONTENT_SYSTEM_SPEC.md`) — events are a content/campaign
surface the content system schedules and measures, not a parallel calendar.

## The order (Brian, 2026-11-28 14:43 CST)

> "I need an ecosystem wide events system that all my blogs, websites, and
> tools can point to. that then shares events I'm trying to share"

> "my personal calendar is separate... this is what I'm trying to promote
> for new sales, nuture, ongoing training and support, etc..."
> (Brian, 2026-11-28 14:45 CST — "nuture" as he wrote it = nurture)

**Purpose.** The events in this system each have a funnel job: **NEW SALES,
NURTURE, ONGOING TRAINING, or SUPPORT**. The system exists to promote those
events — the selling, warming, teaching, and supporting encounters of the
business — and his personal calendar is a separate thing (§6). Brian promotes public events — the weekly Tuesday Dr. Jerry Zoom
(Oliabo), Lidy Flom's biweekly Edina Oliabo opportunity nights, launch
warm-ups (e.g., the Mindell book funnel, January 2027), trainings and webinars
he promotes. Today each event lives wherever it was announced, so a change or
cancellation has to be hunted down surface by surface, and most surfaces never
carry the event at all. This system is the ONE place an event is entered; every
blog, website, and tool points at that single record; and the system prepares
the shares that put the event in front of each audience.

## Constraint — no platform machinery is assumed; Brian's systems do everything (Brian, 2026-11-28 15:19 CST)

> "remember, I don't use zoom, so I won't be getting any zoom tools. my
> systems need to do everything zoom would normally do for me. we are still
> researching our exact webinar tool"

**The constraint in this system's terms.** Brian does not use Zoom and will
not have any webinar host's native tooling. No design in this spec may assume
platform-provided registration, reminders, attendance records, or follow-up
emails from a webinar host — none of that exists for him. **Brian's own
systems supply everything a webinar platform would normally supply:**
registration capture (§7), the ruled reminder sequence (email T-2d / T-1d /
T-1h — 15:10 addendum), **attendance capture** (attendance is a first-class
record this system takes itself; this closes part of the known G-1
no-attendance-truth gap), replay handling, and segmented follow-up
(attendee / no-show / partial). **The exact webinar tool is STILL BEING
RESEARCHED — an open item, unruled; every design in this spec stays
tool-agnostic until Brian picks one.** Note for the record: the Tuesday
event's name in Brian's materials is "Dr. Jerry Zoom" — that is an event
NAME, not a tooling fact, and it stays as-is in the record.

## 1. The model: ONE registry

An event is entered **once** in a single registry (new schema `events` in
ecosystem_central — see §2 for why it is not the calendar schema). Each event
record carries:

- title; what it is (plain-language description);
- when: start/end with an explicit timezone (recurrence rule where the event
  repeats, e.g. weekly Tuesday, biweekly);
- where: join link / venue / address, as applicable;
- host and speaker (e.g. host of record Brian Lathe; speaker e.g. Lidy Flom —
  the record keeps inviter/host/speaker as separate fields, per the Edina
  record where Lidy presents and Brian invites);
- audience (which of Brian's audiences/bands the event is for);
- **funnel job** (per Brian's purpose statement above): `sales` / `nurture` /
  `training` / `support` — every event carries one; it drives the share plan
  (§4), the visibility default, and the measurement join (§5);
- **program** (per Brian's filter requirement, §3A): the company/program the
  event is for — Zilara, GotBackup, Oliabo, Vate Life, TrafficStreemz,
  SuccessBrian OS itself, etc. The value is a reference into
  `people.companies` in `people_unified` — the ONE companies table, where
  classification is a column; this system never keeps a parallel company
  list of its own. Every event carries a program reference; an event run
  jointly for two programs carries both and appears under each one's filter.
- visibility and attendance mode (per-event fields; defaults below);
- more-info destination (the blog post, Substack piece, or page that carries
  the depth);
- registration destination where the event takes RSVPs (see §7);
- status: scheduled / changed / cancelled / completed — a change or
  cancellation is an edit to the one record, never a new announcement hunt.

**DESIGN DEFAULTS (labeled: assistant design defaults for the build steps,
NOT Brian rulings — Brian rules otherwise at any step and the default yields):**

- **Visibility follows the funnel job.** Sales events are public — listed on
  `events.successbrian.com` and carried by blocks/feeds. Training and support
  events are link-only/unlisted by default (reachable by their direct link,
  shared to their audience through nurture/support channels, not listed
  publicly) unless an event is explicitly marked public. Nurture events
  default to public-listed like sales; the per-event field overrides the
  default in every case.
- **Attendance mode is per-event.** Open show-up link (the Zoom link is the
  door; no RSVP) vs registration capture (RSVP through the §7 capture home).
  No global default is assumed: the mode is chosen when the event is entered,
  because the weekly Zoom and a capped training behave differently by design.

**Single-source rule:** no surface ever holds its own copy of event facts. A
surface renders what the registry says at read time, or renders from the feeds
in §3. If a surface's event data cannot be traced to a registry row, that is a
defect (QA check, §8).

## 2. Inventory of existing machinery (verified live on alpha, 2026-11-28)

- **Private calendar (NOT reused as the store — boundary in §6).** Schema
  `calendar` holds `blocks` (Brian's recurring weekly schedule blocks),
  `overrides`, `systems`, `effective_day`; `life_calendar.events` holds his
  operational events (title, start/end, timezone, recurrence fields). These
  are the SBOS life calendar: private, operational, governed by the
  carry-forward law. **Decision: the public events registry is a SEPARATE
  schema (`events`).** Reasons: (a) the life calendar's rows are private by
  default and mixing public rows into it makes one wrong query a privacy
  incident; (b) the life calendar's semantics (carry-forward, planning
  sessions) are not event-promotion semantics; (c) separation keeps the
  publish path auditable — anything in `events` is intended public, anything
  in `calendar`/`life_calendar` is never published by this system. The field
  shape of `life_calendar.events` (timezone + recurrence) is the proven
  pattern the `events` schema mirrors. `successbrian_os.calendar_events` is a
  Google Calendar sync mirror (gcal_id, source) — also private-side, not
  reused.
- **Surface registry** — `campaignsdesk.publications` (39 rows: Wix blogs ×27,
  social ×5, Medium, Substack, Hiro, video, email, capture, own_app). This is
  the authoritative list of surfaces the events system must serve; surface
  blocks (§3) are built per publication row, never as a hand-kept list.
- **Link tracking** — the linktrack tracking server (port 8090) writes
  `public.link_click_events` (email_recipient_id, email_link_id, lead_id,
  clicked_at, event_type). Event links ride this machinery (§5).
  `campaignsdesk.outbound_links` is the outbound-link registry the tracked
  event links register in.
- **Reach/measurement** — `successbrian_os.reach_daily_activity` already joins
  blog views, contacts, email, and linktrack clicks; event measurement joins
  there (§5), it is not a new analytics island.
- **Intel Bridge** — captures (`successbrian_os.capture_ingest` and the
  bridge's capture route) are how new/corrected event facts enter the
  ecosystem before they are registry rows; the registry build keeps a capture
  → event intake path so an event found by any seat lands in one place.
- **No public-events table exists today.** The `*event*` tables found are all
  internal telemetry/logs (bus.events, harness_job_events, funnel_events,
  engagement_events, etc.) or the private calendar tables above. Nothing to
  migrate; the registry is greenfield. (Surprise worth naming: despite events
  being promoted since June 2026 — the Edina series — no structured public
  event record exists anywhere; the facts live in harvest docs and prose.)

## 3. How surfaces point and pull

- **Per-event pages** at `events.successbrian.com` — one stable URL per event
  (and a series page per recurring event), rendered from the registry. This is
  the address every surface links to; it is never a copy of the facts, it is a
  rendering of them.
- **Embeddable event blocks** for blogs and sites — a block a blog post or
  page embeds (next occurrence of a series, or one event) that renders
  registry data at read time. A changed time or a cancellation shows up in
  every embedded block without anyone editing the posts.
- **Machine feeds** — iCal (so any calendar tool can subscribe to a series),
  RSS and JSON (so Brian's own tools — the content system's scheduler, the
  desks, RoadChat surfaces — pull events programmatically). Feeds are
  generated from the registry; there is no second store behind them.
- **Change propagation is the point:** one edit in the registry → pages,
  blocks, and feeds all carry the new fact on their next read. The QA
  change-propagation check (§8) exists to prove this stays true.

## 3A. Filters — a reader can separate by program (Brian, 2026-11-28 14:48 CST)

> "events page/system should have filters so a reader can separate out
> Zilara from Got Backup, from all others..."

- **Program is the primary filter.** Every reader-facing surface can be
  narrowed to one program (the §1 program field): a reader on
  `events.successbrian.com` can view only Zilara events, only GotBackup
  events, only Oliabo events, and so on — each program's events separated
  out from all the others.
- **Funnel job is the second filter axis** (sales / nurture / training /
  support, §1), combinable with program — e.g. GotBackup events that are
  trainings.
- **Blocks inherit the filter.** An embeddable block (§3) is configured
  with a default program filter matching its surface — a Zilara blog's
  block shows Zilara events by default. The slice is the starting point,
  not a copy of the data.
- **Feeds are filterable too.** The §3 machine feeds (iCal / RSS / JSON)
  take the same filter parameters, so a tool can subscribe to one
  program's feed instead of the whole registry.
- **Filtered views are shareable addresses.** A filtered view has its own
  stable URL (e.g. the GotBackup-events view) that any blog, page, or tool
  can link to directly. The filter is how each surface points at *its*
  slice of the one registry.
- **The unfiltered view remains.** The default events page is the full
  ecosystem list across all programs; filters narrow from it, they do not
  replace it.

## 3B. Page composition — the events page is a hub, not a bare list (Brian, 2026-11-28 15:13 CST)

> "events page should also reference... recent blog posts, recent social
> media posts, recent tag cloud, links to courses, link to a support desk,"

The public face (s3) sits inside the circulation loop — blogs → courses →
nurture — not beside it. Alongside the events themselves, the page carries
five standing references:

- **Recent blog posts** — the blog fleet's newest published posts, pulled
  from the publications/renditions record, newest first. Rendered from the
  record at read time, like the events themselves — never a hand-kept list.
- **Recent social media posts** — Brian's recent posts from his connected
  social surfaces, newest first.
- **Recent tag cloud** — the tags and topics currently live across the
  fleet's content. Where the tags come from (the fleet's content tagging)
  is a build-step detail for s3; this section fixes that the cloud exists
  and stays current, not its source table.
- **Links to courses** — the Hiro courses layer of the loop: the page
  points onward to the courses the events feed into.
- **Link to a support desk** — a standing link to support. **Destination
  OPEN (labeled, not resolved here):** no public support-desk product is
  documented today, so this spec records the slot and does not invent a
  destination; the build steps and the plan name it.

- **References follow the filter — LABELED DESIGN DEFAULT (assistant
  default, not Brian's words).** When a reader narrows the page with the
  §3A program filter, the referenced content follows the filter where the
  content is program-tied: a Zilara-filtered view shows Zilara-relevant
  posts and courses beside the Zilara events. The unfiltered view shows
  ecosystem-wide recents. Items with no program tie stay as they are in
  both views.

## 4. Sharing out (prepared, never auto-sent)

Per event, the registry holds a **share plan**: which surfaces share it, in
what form, on what cadence (announce / remind / last-call, scaled to the
event). The system **generates the shares as prepared items**:

- social post drafts (per the surface registry's social publications);
- email/nurture inclusions (a block the campaign/nurture machinery can pick
  up for the event's audience);
- blog and Substack event mentions/blocks (§3 blocks inside posts the content
  system schedules).

**The standing gates are untouched and bind everything this system makes:**
shares are drafts until released under the existing draft/release rules; the
outbound master switch is not this system's to touch; nothing in this design
auto-posts, auto-sends, or auto-publishes. The system prepares; Brian's
release machinery decides.

## 5. Measurement

- Every event link (page, block, share) is a tracked linktrack link,
  registered per surface, so clicks attribute to event × surface.
- Registrations/RSVPs attribute the same way where the registration
  destination reports back (see §7 — the reporting-back path is an open item,
  not an assumption).
- Event rows join the visits → contacts → revenue chain through
  `reach_daily_activity`: event clicks are visits, registrations are
  contacts, and downstream enrollment/revenue attribution follows the content
  system's attribution design (first-touch = what to make, last-touch = what
  closes). The measurement step (s6) defines the event-side keys; it does not
  build a separate attribution model.

## 6. The private-calendar boundary (hard rule)

- This system publishes **public, promoted events only** — events Brian is
  trying to share with an audience.
- The SBOS life calendar (`calendar` schema, `life_calendar`) is private and
  operational. **Nothing from the life calendar is ever published, fed,
  embedded, or shared by this system** — no sync, no mirror, no "also show"
  flag. If a life-calendar item ever needs a public event, a human enters it
  into the events registry as a new, deliberate record.
- `successbrianvps.com` including the dashboard is private (Brian,
  2026-11-28) and is **never a surface** for this system: no event pages, no
  feeds, no blocks hosted there.
- Registry rows are public by design; personal data does not belong in them.
  Speaker/host facts are the public facts of the event (name, role), nothing
  more.

## 7. Dependencies — decided vs open

**Decided (on record):**
- Public face address: `events.successbrian.com` (naming map, 2026-11-28).
- Sharing gates: draft/release rules + master switch stand (§4).
- Private-calendar boundary (§6).
- One-registry model (§1); surfaces read, never copy.
- Program + funnel-job filters on pages, blocks, and feeds, with
  per-program shareable views (Brian, 2026-11-28 — §3A).

**Open (dependencies, not design choices):**
- **Domain registration:** `successbrian.com` is not yet registered
  (registry-verified unregistered 2026-11-28); registration awaits Brian's
  explicit go. The registry, feeds, and blocks are designed to work before
  the domain exists (internal addresses first); only the public face (s3)
  waits on it.
- **Registration capture:** where an event needs RSVPs, the capture home is
  undecided — candidates on record are FlexiFunnels (his capture host of
  record) and registry-native pages. s2 designs the interface; the choice is
  Brian's at build time, and the attribution reporting-back (§5) depends on
  it.

## 8. Staging (registration, 2026-11-28)

PM project `sbos-events-system` (priority 50, origin brian): umbrella
`events-system` (registration, DONE) → s1 `events-system-s1-inventory-data-model`
→ s2 `events-system-s2-registry-feeds` → s3 `events-system-s3-public-face` →
s4 `events-system-s4-surface-blocks` → s5 `events-system-s5-sharing-preparation`
→ s6 `events-system-s6-measurement-join` → s7 `events-system-s7-qa`.

QA checks registered PENDING BUILD, disabled, enabling at s7:
`events-system-single-source-current` (every public surface's event data
traces to a registry row) and `events-system-change-propagation-current` (a
registry change/cancellation appears on pages, blocks, and feeds).

## 9. Open questions for the build steps (labeled; none resolved here)

1. (s1) Recurrence model: how are series exceptions handled (one Edina night
   moved/cancelled inside a biweekly series) — exception rows vs split
   series? Design in s1.
2. (s1) Which audience vocabulary does the registry use — the publications
   registry's band/serves fields, or the campaign system's audience keys?
   Must join, not fork.
3. (s2) Registration capture home (§7) and its reporting-back contract.
4. (s3) Does the public face render on the content system's stack or stand
   alone behind events.successbrian.com? (Hosting gate applies: reliable
   hosting + finished code before anything counts as launched.)
5. (s4) Embed mechanism per surface family — Wix blogs cannot take arbitrary
   embeds the way owned pages can; what is the honest per-surface form (block,
   link card, feed-driven section)?
6. (s5) Share-plan cadence defaults per event kind (weekly Zoom vs one-off
   launch warm-up) — proposal material for Brian, never assumed.
7. (s6) Registration → contact identity join: how an RSVP becomes a known
   contact in the one subscription picture without duplicating it.

---

## Addendum — 2026-11-28 14:50 CST: Visitor identity — resolve to people.people where a signal exists (Brian's requirement)

**Brian's requirement (2026-11-28 14:50 CST, verbatim):** "tools pages should seek to determine who the visitor is, if possible and integrate it to a people.people record, if possible"

### The requirement in this system's terms

- **Signal-based resolution.** Where an identity signal exists on an events surface — a tracked link the person clicked (linktrack already carries identity for enrollment clicks; Brian's 2026-11-18 ruling: "we are really watching clicks to the 'enrollment' button links -- and who did it"), a registration, or a submitted form — the system resolves the visitor through the existing SBOS Identity Resolution machinery (`tools/ecosystem_intel/identity_resolution.py`, ~3,948 profiles on record) and attaches the visit/activity to that person's `people.people` record in `people_unified`.
- **Measurement consequence (s6).** Event measurement reports **who** came per event — registrations, clicks, and attendance resolved to named `people.people` records where signalled — not just counts. This requirement is recorded on step `events-system-s6-measurement-join` as a PM decision.
- **The hedge is the scope.** Brian's "if possible" governs: a cold anonymous visit with no signal stays anonymous. The design must not promise identification without a signal, and must not use cross-site fingerprinting or similar tricks to manufacture one. Identification is signal-based only.
- **New people enter by the ruled doors only.** A newly identified person enters through the existing intake rules (the opt-in and system-enrolled doors, ruled 2026-11-18) — never as a silently-created record from a bare page view.
- **Relation to open question 7 (§9).** This addendum settles the identity half of Q7: an RSVP becomes a known contact by signal-based resolution into `people.people` under the intake doors, joining the one subscription picture without a duplicate record. The reporting-back contract half stays with s2/s6.
- **Known join, not resolved here.** The identity machinery's documented anchor is `people.identity_people` (social-profile resolution). How visitor signals enter that machinery, and how `identity_people` relates to `people.people`, is s1/s6 design work — labeled here so no build step presumes it.

---

## Addendum — 2026-11-28 14:58 CST: Display and intent discovery (Brian's requirement)

**Brian's requirement (2026-11-28 14:58 CST, verbatim):** "on events, if a visitor selects 'Zilara', I want them tagged potentially for Zilara. if they visit another day and select it again, thrn it's stronger. each time they visit and select Zilara, the signal and intent is stronger for that selection. if they've visited five times and never selected got backup we should now wonder... are they in n got backup, have they never heard of it. lots of visiting and clicking around might mean they need help and are trying to decide. this is display and intent discovery in one tool" [thrn = then; "in n got backup" = "in GotBackup"]

### The requirement in this system's terms

- **A filter selection is an intent signal.** When a visitor selects a filter on an events surface — a program (Zilara, GotBackup, Oliabo, Vate Life, …) or a funnel job (sales / nurture / training / support) — that selection is recorded as a signal event against that visitor. Where the visitor is identified (per the Visitor Identity addendum above), the signal attaches to their `people.people` record; while the visitor is anonymous, the signal is kept aggregate-only.
- **Signals accumulate.** Each selection on a separate visit strengthens the signal for that program or job. Strength is a stored, growing measure. The exact arithmetic — raw counts, recency weighting, any decay — is **build-step design work for s1/s6, labeled as such and NOT specified by this addendum**.
- **FADE — ruled, CORRECTED (Brian, 2026-11-28; final clarification 18:38 CST, verbatim):** "the signal fades ONLY when it's a single visit and then, only after a year" — with his words earlier the same evening (18:32 CST): "if someone clicks once returns again a second day, I don't think that signal should fade"; (18:33 CST): "one visit after a year... then a slow fade ... if they aren't opening emails, clicking other links, inactive everywhere we watch". The model as ruled: (1) **A signal built on repeated activity never fades.** Returns keep it alive and growing — a person who keeps coming back has a signal that strengthens and never shrinks. (2) **Fading applies ONLY to a signal resting on a SINGLE visit, and ONLY after a year has passed since that visit,** the person inactive everywhere the ecosystem watches in the meantime — no visits, no email opens, no link clicks anywhere watched. There is no fade for multi-visit signals, and no fade before the one-year mark for any signal. (3) **The fade, when it applies, is SLOW** (Brian's word). The exact slow arithmetic remains s1/s6 build-step design work, bounded by "slow" and by the one-year gate. (4) **Strength stays a plain count + recency measurement, not a graded score** — which keeps it clear of Brian's standing caveat that scores are irrelevant unless graded by Qwen 3.6. **Amendment note (2026-11-28):** this bullet CORRECTS the earlier same-day reading encoded in commit 83552e0 — which claimed a return after a year reactivates the signal the same as a return on day two, and fade-on-total-inactivity with no one-year gate. Brian corrected that reading twice; the 18:38 clarification above is his final word and this corrected rule governs. The 83552e0 text stands in git history only.
- **FADE REFINEMENT — the silence floor and the endurance pattern (Brian, 2026-11-28 18:45 CST, verbatim):** "but there needs to be at least one year of nothing. no site visits, no emails, no calls, no email opens, no likes or comments on social media" — said while adopting the pattern drawn from his two ruled points (18:38-18:44 CST): **each visit buys a year** — a signal starts its slow fade only after as many years of silence as it has visits. The refined model: (1) **The fade clock runs ONLY on total silence** — at least ONE YEAR of nothing across every watched channel, Brian's list: no site visits, no emails, no calls, no email opens, no likes or comments on social media. ANY activity on ANY watched channel means the clock is not running. (2) **Endurance = visits x 1 year of that total silence** — 1 visit -> the slow fade begins after 1 year of silence; 2 visits -> after 2 years (Brian's 18-month case sits inside the endurance, unfaded). Minimum endurance is one year regardless. (3) **The fade itself is slow; any return of activity stops it and builds the signal again.** (4) This REFINES the FADE ruling directly above (commit fa252b1, PM decision 270759): the single-visit case is the n=1 instance of this general pattern, not a special case; the earlier ruling's core — repeated activity never fades while active, the fade is slow, strength stays a plain count + recency measurement, not a graded score — stands unchanged. **Purpose (Brian, 2026-11-28 18:46 CST, verbatim):** "Overall, I am trying to reduce noise" — the fade model exists to reduce noise: weak one-time signals expire so the intent picture carries signal, not noise.
- **IMPORTANCE ESCALATION — recent repeats jump importance steeply; importance drives research depth (Brian, 2026-11-28 18:48 CST, verbatim):** "two recent visits needs to jump importance a lot. three visits, even more. important contacts researched harder" — the growth side of the signal model, sitting beside the FADE and FADE REFINEMENT bullets above (which govern how signals expire on total silence): (1) **RECENT repeat visits escalate a contact's IMPORTANCE steeply, not linearly** — two recent visits = a big jump in importance; three visits = even more. The underlying selection count stays the plain count + recency measurement it has always been in this section; the IMPORTANCE weighting placed on recent repeats is deliberately steep. The exact curve is s1/s6 build-step arithmetic, bounded by Brian's "jump a lot / even more" — it is NOT specified here. (2) **Importance drives research depth.** Important contacts are researched harder: the importance ordering step s6 produces is a documented input to enrichment/research prioritization — the dossier program researches the important harder. This is enrichment only: importance never triggers outreach, which remains a separate system under Brian's approval law (standing rule: enrichment ≠ reach-out). - **SCALE RATIONALE — why the curve is steep (Brian, 2026-11-28 18:50 CST, verbatim):** "I'll have thousands of one click wonders. I need the two, three, four... to stand out big big big" — at Brian's scale the one-click visitors number in the thousands; they are the noise floor. The two halves of this model serve that directly: single-visit signals fade (after the ruled year of total silence) because singles are the noise, and repeat visits escalate importance STEEPLY because repeats are the signal. The steepness is not decoration — it is what makes a handful of repeat visitors (two, three, four visits) visible inside thousands of one-time ones. Research effort follows the standouts: important contacts are researched harder (see the escalation bullet above).
- **INTENT QUALITY — tribe engagement is not buying intent (Brian, 2026-11-28 18:51 CST, verbatim):** "and visits with strong intent need to really matter. Gary Champion is 'tribe'... not really buying .... does that make sense" — not all visits carry the same intent, and the model separates two kinds: (1) **TRIBE engagement** — a person shows up, participates, likes, comments; they belong to the community. That is a real and valued RELATIONSHIP signal. (2) **BUYING intent** — a person moves toward a decision: selecting a program, moving along join/purchase paths, returning to decision points. **Visits and actions with strong buying intent are the ones that "really matter" for importance** — they carry the heavy weight in the escalation model above. Tribe engagement must NOT be weighted as buying interest: a frequent tribe visitor must not surface as a hot buying prospect on visit counts alone. **Calibration example, in Brian's words:** Gary Campion is "tribe" — present, engaged, part of the community — "not really buying." (Brian's message spells the name "Champion"; the people record's spelling Campion stands.) This is a signal-classification rule for the model — which actions count as strong-intent is s1/s6 build-step work — recorded as Brian's assessment for calibration, not a character verdict on any person.
(3) **Same purpose as the fade model** — in Brian's words (2026-11-28 18:46 CST): "Overall, I am trying to reduce noise": importance concentrates research effort where the signal is real.
- **OPEN MEASUREMENT QUESTION — does tribe engagement convert to sales? (Brian, 2026-11-28 18:52 CST, verbatim):** "not sure all tribe eventually concerts to a sale or not" [concerts = converts] — Brian is explicitly UNSURE, and the question is filed here as an open question for the system to answer with data, not as an assumption in either direction. In measurable form: does tribe-classified engagement (per the INTENT QUALITY bullet above) convert to enrollment/sales — at what rate, and over what time? It is answerable only by Brian's own data over time: the s6 measurement join compares tribe-classified engagement against later enrollment records and reports the measured rate when the data exists. Until then the question stays OPEN — never assumed yes (tribe engagement is not buying intent) and never assumed no (tribe may convert at some rate over some horizon). The separation of tribe and buying signals ruled today exists precisely so this question can be measured honestly: if the two signal kinds were blended, the conversion rate could never be read cleanly.
- **The tag is POTENTIAL, always.** The result of accumulated selections is a "tagged potentially for Zilara" label — an assessment, never a conclusion about membership, enrollment, or settled preference. Brian's standing rule governs the whole section: not-knowing is not a negative, and a potential tag is not a fact about the person.
- **Absence is data — as questions, never answers.** Repeated visits with zero selection of a program raise a labeled QUESTION attached to the person's record, in Brian's own framing: are they already in GotBackup? Have they never heard of it? The system records the question; it never infers the answer.
- **MEMBERSHIP RESOLUTION — the system finds ways to establish membership; it never guesses it from clicking (Brian, 2026-11-28 18:56 CST, verbatim):** "we have to find ways to figure out if someone is in got backup or not.." — said on the absence-questions item directly above: a visitor who selects other programs repeatedly but never GotBackup raises the question "already in it, or never heard of it?", and Brian's answer is that the system ACTIVELY WORKS to establish membership status — it does not merely note the question, and it never infers an answer from clicking. Membership status (GotBackup named; the pattern applies per program) is a FACT the system establishes, by methods in this order of trust: **(1) Brian's own records** — enrollment/downline data for people he sponsored, enrollment records through his links and join pages, the people record's own fields and tags; **(2) asking directly at capture points** — registration and join forms can simply carry the question ("already a member?"); self-identification is the most reliable source; **(3) documented public signals the person themselves publishes** — their own posts and profiles, gathered by enrichment. Status is recorded as **CONFIRMED (with its source) or UNKNOWN** — absence of a record is UNKNOWN, never "not a member" (Brian's standing not-knowing ≠ not rule), and clicking behavior, including never selecting a program, is NEVER evidence of membership either way. What these ways still cannot settle routes to the Resolution System as a filed question — the standing path — not to Brian and not to a guess. This is a system duty owned by s6 (resolution work + Resolution routing), with membership status and its source as first-class record fields owned by s1.
- **Unsettled browsing flags MAY NEED HELP DECIDING.** Many visits and much clicking without a settling selection marks the visitor as possibly needing help deciding — a follow-up candidate surfaced only through the standing gates: prepared, never auto-outreach. Reach-out is a separate system under Brian's approval law; this system discovers intent, it does not act on it.
- **Dual purpose, stated once for the builders.** This addendum makes the §3A filters and the s4 surface blocks dual-purpose: display for the reader, discovery for Brian — "display and intent discovery in one tool." Step s6 owns the signal store, the strength measure, the absence questions, and the help-deciding flag; step s4 owns emitting a selection signal from every block and filter surface. Both are recorded as PM decisions on those steps.

---

## Addendum — 2026-11-28 15:10 CST: Reminders subscription (Brian's requirement)

**Brian's requirement (2026-11-28 15:10 CST, verbatim):** "events page needs a reminders subscription system which we need to research and plan out"

**Origin.** The external benchmark of this system (2026-11-28) found reminders its #1 gap: attendance runs ~35% with reminder emails against ~9% without (Demio, 800k+ webinars), and calendar subscription is the event platforms' growth unit — the reader's own calendar carries the event, its updates, and its cancellation. Brian ruled the system in; the research into timings, channels, and mechanics is commissioned separately. This addendum gives the requirement its home in the design so the plan lands on a prepared step.

### The requirement in this system's terms

- **Subscription scopes.** A reader subscribes to reminders at three scopes: per PROGRAM (every Zilara event), per SERIES (the Tuesday Dr. Jerry Zoom; the Edina opportunity nights), and per single EVENT. Subscribing happens on the public face (s3) and in place on the filtered views (§3A) — a reader looking at only Zilara events can subscribe to Zilara reminders right there.
- **Two mechanics, both to design.** (1) **Calendar subscription:** the reader's own calendar receives the events in the subscribed scope, and registry updates and cancellations propagate to it through the §3 feeds — when the single registry entry changes, every subscribed calendar changes with it. (2) **Reminder messages:** messages sent ahead of an event to the subscribers of its scope. Reminder messages are **opt-in subscription messages — a person asked for them — NOT campaign sends.** **OPEN QUESTION for the plan (labeled, not resolved here):** how reminder messages sit with the master outbound switch and the draft gate. They are neither cold campaigns nor one-off sends, and no existing ruling names their treatment; the plan proposes, Brian rules.
- **One subscription picture.** Reminder subscriptions live in the ONE SUBSCRIPTION PICTURE — the unified subscription registry (content-system step s2b): a person's reminder subscriptions are visible alongside their Substack and systeme.io subscriptions, so an important message reaches everyone on the surface they're subscribed to, with no duplicates and no misses (Brian, 2026-11-28 13:24 CST). **Unsubscribe semantics are a design constraint, stated here, not a new ruling:** a reminder unsubscribe is topic-level by default — stopping Zilara reminders stops Zilara reminders — per Brian's per-campaign stop ruling (2026-11-18: "i want a stop to stop only that campaign"). The external research's refinement (full opt-outs global, topic pauses scoped) is already filed for the Dec 2 sitting and will apply here when ruled; this addendum does **not** pre-decide it.
- **A reminder subscription is an intent signal — the strongest class.** Subscribing is a deliberate, self-declared act, stronger than a filter selection (Display and intent discovery addendum, 2026-11-28 14:58 CST): subscribing to Zilara reminders records a **high-weight signal** in the s6 signal model for that program. The arithmetic — how much stronger, decay, corroboration — remains s1/s6 build-step work, as with all signal arithmetic in that addendum.
- **Research inputs pending — not specified here.** Reminder timings (how far ahead, how many), channels (email, calendar-only, or other), message shape, and cadence defaults are **to be set by the research + plan**, not by this addendum. This addendum fixes the requirement, the scopes, the constraints, and the open question — it does not design the mechanics.
- **Staging.** New PM step `events-system-s3b-reminders-subscription`, depending on s3 (the public face is where subscribing happens), queued at registration. Interplay noted on the step: s5 sharing-preparation can reuse the reminder plumbing (per-scope subscriber lists, message preparation under the gates). The step's design waits on the research deliverable.
- **Email reminder timing — RULED (Brian, 2026-11-28 15:17 CST, verbatim):** "email reminders... two days prior, one day prior, one hour prior..." The email leg of the reminder sequence is THREE emails for an event a person is registered for / subscribed to: **T-2 days, T-1 day, T-1 hour**. This ruling sets the email timing that the paragraph above left to the research + plan; the reminders research's template had suggested 7d/1d/1h, and Brian's 2-day email replaces its 7-day slot. The 1-hour email aligns with the strongest single data point in that research: an email one hour before was the best-performing single reminder. This ruling covers the EMAIL leg only — other channels (SMS/WhatsApp short-notice) and the post-event legs (no-show replay, attendee recap) remain research-informed plan material, unruled.

## Addendum — 2026-11-29: DashNex face layer (Brian, via Spencer)

Brian (2026-11-29): the events face is built on the DashNex Business Platform, as one module of ONE DashNex business that serves the public face layer — blog events, blog search (with the published-articles store and the related-articles service), his business sign-up (join) page (the menu of MLMs a visitor can join him in; enrollment clicks measured WITH identity and reported back to alpha, per his standing measurement ruling), and the go link system. The go system entered as Brians maybe; under the MAYBE RULE (Brian, 2026-11-29) Spencer assessed it at 98% like and it is built in, with this guardrail: the canonical link map lives on alpha and the DashNex app serves a copy, so go. can be repointed by DNS if the vendor fails; every go click is captured at the edge and reported home to alpha.

Unchanged by this addendum: the events schema, intent accumulation, the people join, the one subscription picture, and reminder sending all remain on alpha Postgres under the standing gates (master switch, draft gate); the DashNex face reads and writes through the ecosystem API only. The events pages recent-posts block pulls from the blog-search published-articles store (see BLOG_SEARCH_SPEC.md addendum, same date). OPEN VERIFICATION (Spencers to run down): whether one DashNex WebApp can carry several custom domains (events. / search. / join. / go.) or the functions sit as paths under one domain; and the Business Platform agreement accepted at deploy time must be read before anything load-bearing ships.

## Addendum — 2026-11-29 (later): RoadChat web joins the same DashNex business

Brian (2026-11-29 13:50 CST): "ok, I should build a web based version of road chat with one account" — a web-based RoadChat is added to the SAME one DashNex business as the face layer above (events, search, join, go). Difference from the other four: RoadChat is Brians private road tool, not a public face — this module sits behind sign-in (his DashNex ID), never public. Shape: the chat face runs on the DashNex app (real-time messaging is the Durable Objects / WebSockets corner of the Workers platform); RoadChats people side stays on alpha — the existing people_api pattern (127.0.0.1:8011 at home) reached through the guarded API door, never exposed raw. Chat data does not accumulate at the edge; alpha remains the record.

## SUPERSESSION — 2026-11-29 (later still): RoadChat is OUT of this business

Brian ruled in another chat (2026-11-29 14:03 CST, verbatim): "one dashnex business account just for roadchat... lets plan that officially including necessary integrations (it will have Brians inbox)" — and at 14:08 CST he challenged RoadChats placement in the blogging-ecosystem tool directly. This supersedes the addendum immediately above (RoadChat web joins the same DashNex business, committed earlier today): RoadChat web does NOT belong to the shared face-layer business. It gets its OWN dedicated DashNex business — private, holding Brians inbox — for the same separation-by-construction reason as the published-articles store: what must never be exposed is never inside the public app at all. The shared business in the face-layer addendum (blog events, blog search, join page, go system) is UNTOUCHED by this supersession. Official plan: ~/workspace/goals/sbos-travel-kit-and-roadchat/files/roadchat-dashnex-business-plan-2026-11-29.md (RoadChat goal workspace), with its own GOAL.md section and MEMORY.md entry. No DashNex business has been bought or created; creation still needs Brians explicit go.

## Addendum — 2026-11-29 (16:51): email tracking endpoints join the face-layer business

Brian (2026-11-29 16:51 CST): "email tracking, endpoints can all go into the blog account if that works" — the public tracking endpoints for the alpha-run email campaigns (the open-pixel endpoint and the click-redirect endpoints of the tracked sender) are placed in the SAME DashNex business as the face layer (events / search / join / go — the business Brian calls the blog account). Placement checked against the record before filing: these endpoints are public capture doors, the same family as the go system — they serve anonymous recipient requests, record the open/click, and forward home to alpha; no campaign data, no sending, and no private data lives at the edge. Scope limits: SENDING never moves (alpha senders, master switch, draft gate untouched); the endpoints only serve and forward. Feasibility: the mechanism is the standard one (1x1 pixel + redirect-with-recording — the same mechanism DashNexs own email docs describe), exposed as module API routes in the face app, queue-forwarded to alpha.

## Addendum — 2026-11-29 (16:52): three more offloads filed into the face-layer business; project hosting as a per-project gate

Brian (2026-11-29 16:52 CST), approving the webhook-receiver candidate and the remaining offload list: "yes put these where needed." Filed into the SAME face-layer DashNex business (events / search / join / go / email tracking endpoints), each placement checked as public serve-or-capture work with no private data at rest at the edge:

1. WEBHOOK RECEIVERS — outside services (payment providers, delivery/status sources) call receiver routes in the face app; each call is signature-verified, queued, and forwarded home to alpha, which does all the acting. Alpha stops holding an always-open public door for rare callbacks.
2. PUBLIC FILE AND MEDIA SERVING — blog images, lead-magnet downloads, and public documents are served from the face apps storage at the edge instead of alphas disk and bandwidth. Private files never enter this store (separation by construction, as with the published-articles store).
3. INTAKE FRONT HALVES — the capture widgets on Brians sites (opt-in forms, support intake, surveys) land at the edge, queue, and drain into the clerk on alpha. The door moves; classification and filing stay home.

PROJECT HOSTING (different treatment, per the placement rule): DashNex is recorded as the CANDIDATE hosting home for small public web projects that currently have none (the launch laws hosting gate) — evaluated project by project at each projects own gate, never as a sweep. No specific project is placed by this addendum.

## Addendum — 2026-11-29 (16:58): Oliabo events are part of the events system

Brian (2026-11-29 16:58 CST), resolving discrepancy 1 of the alpha offload deep dig (~/workspace/builds/alpha-offload-deep-dig-2026-11-29.md on the Muse side): "Oliabo events would be part of the events system." Oliabo events carry program=Oliabo (people.companies) like any other program — no separate Oliabo event surface. Consequence for existing artifacts: the standalone event landing page currently served from alpha (Docker fresno-landing, public port 8081, "Dream Big Fresno - August 15, 2026 | Joe Morton COO") is EVENTS-SYSTEM CONTENT served early by hand; when the events system builds (s1/s2), that event is absorbed into the events registry and served by the events face — the standalone container is a pre-system artifact, not a parallel surface to maintain.
