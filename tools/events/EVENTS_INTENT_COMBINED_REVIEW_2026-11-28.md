# Combined Discrepancy / Suggestion Review — Ecosystem Events + Intent System

**Date:** 2026-11-28 · **Stage:** the REVIEW stage of Brian's sequence — deep dig → **review discrepancies** → plan. (Brian's sequence, 2026-11-28 13:53–13:57 CST: a deep dig reviews what exists and what is documented; after the dig, discrepancies are reviewed before a better plan is finalized.) Both digs and the reminders research are done; this review is the gate before the utilization plan. **Nothing in this list decides or redesigns anything.**

**Sources merged in this list:**
- **Internal dig** — `~/workspace/builds/events-intent-utilization-dig-2026-11-28.md`, Parts 1–3 (discrepancies D-1–D-5, gaps G-1–G-5, constraints C-1–C-8). **Its CORRECTION BANNER governs:** identical `people_unified` queries returned two mutually exclusive result sets during the dig; the stable re-check set supersedes the affected Part 1 numbers, and dig item D-2 is REVERSED by it. Every people-side number below is labeled with which set it came from.
- **External benchmark** — `~/workspace/research_notes/events-intent-system-best-utilization-20261128-2103/report.md` (+ `notes/key-sources.md`): verdicts on the design (6 supported / 2 improvable / 2 contradicted), the missing-pieces list, and failure-mode limits. All external material was read via web index, not live dashboards; vendor/platform figures are labeled as such and their hedges are carried into every item below.
- **Reminders research** — `~/workspace/research_notes/events-reminders-subscription-system-20261128-2111/report.md`: calendar-subscription mechanics and refresh limits, reminder-sequence evidence, per-topic subscription patterns, build-vs-buy, and consent/compliance rules.
- **Brian's rulings after the digs** — `~/memory/2026-11-28.md` and `tools/events/EVENTS_SYSTEM_SPEC.md` on alpha (commits through `48c27cc`). What those rulings already settle is listed first and marked **SETTLED BY RULING** — it is not re-opened here.

## Rules of this review

- **Brian's rulings stand until Brian changes them.** Nothing in this list moves a ruling, a number, or a design by itself.
- **Research is evidence, not authority.** External findings are weighed here; they do not outrank Brian's documented words.
- **Each open item closes only by Brian's ruling** — keep, change, or park — one item at a time. Items are ordered by consequence: database truth and foundations first, utilization refinements last.
- **After this review, the plan stage begins.** No utilization plan is finalized off the back of the digs or the research alone.
- **Triage (Brian, 2026-11-28 18:28 CST):** Brian rejected Item 1 as a question for him — "this is something the ecosystem itself needs to figure out." Every item below is therefore classified: **SYSTEM-SOLVABLE** (investigation/design/engineering the ecosystem works out itself under the ecosystem-decides doctrine — the item states what the system will do; it does not ask Brian) or **BRIAN-LEVEL** (the item genuinely touches his rulings, his intent, or reader-facing behavior — only he can settle it; only these items carry options addressed to him). **Only the BRIAN-LEVEL items will be presented to Brian, one at a time.**
- Evidence strength is labeled per finding: **his record** (Brian's documented words or a verified ecosystem fact) · **independent external** (practitioner/academic/regulator sources not selling the thing) · **vendor** (a platform's own data or marketing claim about itself).

---

## Settled by ruling since the digs (not open — recorded so the plan builds on them)

- **S-1. A reminders subscription system is REQUIRED** (Brian, 2026-11-28 15:10 CST: "events page needs a reminders subscription system which we need to research and plan out"). Scopes: per program, per series, per single event; calendar subscription + reminder messages; subscriptions join the one subscription picture (content-system s2b); a reminder subscription is itself a high-weight intent signal. Staged as events step **s3b (14343)**. Spec commit `893f88f`; PM decision 265465. *What remains open from this ruling is Item 8 below.*
- **S-2. Email reminder timing is RULED** (Brian, 2026-11-28 15:17 CST: "email reminders... two days prior, one day prior, one hour prior..."). The email leg is three emails — **T-2 days, T-1 day, T-1 hour** — for events a person is registered for / subscribed to. Brian's 2-day email replaces the reminders research template's 7-day slot; the 1-hour email matches that research's best-performing single reminder timing. Spec commit `040dcfc`; PM decision 265467. *Email leg only — SMS/WhatsApp and post-event legs remain unruled (Item 8).*
- **S-3. The events page is a hub, not a bare list** (Brian, 2026-11-28 15:13 CST: "events page should also reference... recent blog posts, recent social media posts, recent tag cloud, links to courses, link to a support desk,"). Spec §3B, commit `ef1b228`; PM decision 265466 on s3. The support-desk destination is OPEN (none documented, none invented), and referenced content following the program filter is a labeled design default, not Brian's words.
- **S-4. No Zoom tooling exists; Brian's systems do everything** (Brian, 2026-11-28 15:19 CST: "remember, I don't use zoom, so I won't be getting any zoom tools. my systems need to do everything zoom would normally do for me. we are still researching our exact webinar tool"). No design may assume platform-provided registration, reminders, attendance records, or follow-up; Brian's systems supply registration capture, the ruled reminder sequence, **attendance capture as a first-class record**, replay handling, and segmented follow-up. The exact webinar tool is an open research item; designs stay tool-agnostic. Spec commit `48c27cc`; PM decisions 265468 (s1) + 265469 (s3b). *This ruling closes the forward half of the attendance gap — see Item 10 for what remains.*

---

## Triage summary

**SYSTEM-SOLVABLE — the ecosystem works these out itself; no question goes to Brian:**
- Item 1 (D-5, people-database instability) — investigation: establish the canonical state, explain the other, recover or confirm Set 1. *Brian ruled this explicitly, 2026-11-28 18:28 CST.*
- Item 2 (D-2, identity join) — s1 designs the join semantics and link population under Brian's already-ruled signal-based behavior, sequenced after Item 1.
- Item 3 (G-2, where intent strength lives) — store choice is engineering; s1 picks in the data model (working default: the s6-owned store the spec already assigns), the dossier template gains a behavioral-signal field; the choice is reported, not asked.
- Item 4 (D-3, two `engagement_events` tables) — s1 picks one signal-event store and documents it; no third table appears.
- Item 9 (D-1, empty linktrack table) — diagnose and fix the writer under the fix-at-95% clause; s6 assumes no click feed until it is verified flowing.
- Item 10 (G-1/G-4, attendance baseline + Edina) — attendance starts from a labeled zero baseline at launch; Edina's real-world status is Brian's own stated check with Lidy Flom, not a design question from this review.
- Item 11 (D-4, Vera parallel store) — consumer-or-pause is already a system-decided intel follow-through; the plan names a consumer or pauses legs.
- Item 12 (solo-scale signal discipline) — the plan starts from a small signal set and two thresholds; recalibration rides the QA desk's weekly review.
- Item 13 (G-3, readership doesn't name this feed) — content s7 documents the join so the feed has a named consumer; the flow-capture on/off switch stays Brian's already-open call, not re-asked here.
- Item 14 (G-5, ContactFlowCRM signal intake) — filed as a documented design question in the CRM's own build chain; nothing built now.

**BRIAN-LEVEL — presented to Brian one at a time, in this order:**
- Item 5 — Signal arithmetic: decay and caps vs. his accumulate-and-strengthen design, and the Qwen-3.6 scores caveat. **RULED 2026-11-28 (see Item 5).**
- Item 6 — Absence questions: lookup first, Resolution System route, or annotation only. **RULED 2026-11-28 (see Item 6).**
- Item 7 — The help-deciding flag: what conditions raise it, and whether a visible "help me choose" path joins it.
- Item 8 — Reminders: which gate reminder messages pass through, and whether the text-message and replay legs get built.

---

## Item 1 — Which state of the people database is real? (dig D-5)

**Triage: SYSTEM-SOLVABLE.** Brian (2026-11-28 18:28 CST): "this is something the ecosystem itself needs to figure out." The system will: investigate which state is canonical and what produced the other (bulk load/restore is the standing hypothesis), recover Set 1's curated records or confirm them gone, and report through the QA desk. The utilization plan proceeds meanwhile on ecosystem_central and design-level material only. The options below are retained as the recorded postures the system weighed; they are not a question to Brian.

**The question in one sentence:** Two mutually exclusive states of `people_unified` were observed in a single working session — which one is canonical, and what explains the other?

**Brian's documented position**
- No ruling exists on this — it is a machine-state discrepancy, not a design question. Brian's own record was built on the first set's numbers (e.g., the email review's Day 2 contactable pool of 485,804, `people.people` ⋈ `people.emails`, 2026-11-19), so the documented record and the stable re-check set currently disagree with each other.

**The evidence**
- *His record (verified live during the dig, both sets re-openable in the dig's correction banner):* **Set 1** — `people.people` 485,804 rows; `identity_people` 3,948 with `people_person_id` populated on 3,948/3,948; `people.engagement_events` 4,021; `person_tags` 11; `vera_result` populated on 0; `invitation_tracking` 0; `interests` populated on 1,053. **Set 2 (stable on repeated deterministic re-check)** — `people.people` 211,340,062 rows; `identity_people` 441 with `people_person_id` populated on 0; `engagement_events` 3; `person_tags` 906 (edina_prospect ×423, oliabo ×474, wellness ×9); `vera_result` populated on 14,952; `invitation_tracking` 2,092; `interests` populated on 12,470. Tables agreeing in both sets: zoom_campaign_emails 256,971; email_tracking 656,217; link_clicks 7; contact_product_interest 0. ecosystem_central numbers are single-set and unaffected.
- *His record (mechanism):* NOT DETERMINED. A bulk load/restore swapping people-side tables mid-session is consistent with the evidence; alpha rebooted 2026-11-26 after the power loss. One cluster, one host, verified.
- *Consequence (dig's own headline):* no utilization decision should rest on people-side counts until this is explained — Items 2, 3, 4, 9, and 11 below all inherit it.

**What a decision would touch**
- Events chain: s1 inventory/data-model (14333) — every people-side join it designs; s6 measurement-join (14338) — every person-resolved number it would report.
- Content chain: s2b subscription registry (14321) and s7 analytics-joins (14317), which resolve people across tools.
- The investigation itself is ecosystem work (which state is canonical, what loaded/swapped, whether Set 1's curated data survives anywhere) — it precedes, and gates, the plan stage for anything people-keyed.

**The options**
- **A. Investigate first, plan after** — the people database's canonical state is established and explained (and Set 1's curated records recovered or confirmed gone) before the utilization plan touches any people-side number; the plan proceeds meanwhile only on ecosystem_central and design-level material.
- **B. Plan against the stable set, flagged** — treat Set 2 as the working truth (it is what re-checks return), label every Set-1-derived figure in the record as superseded, and let the investigation run as a parallel ecosystem item.
- **C. Park the people-keyed half** — build the plan only around the registry, pages, feeds, and reminders (none of which need people-side counts), and defer all intent/identity utilization until the database question is answered whenever it is answered.

---

## Item 2 — The identity join: in the stable set it is mechanically empty (dig D-2, as corrected)

**Triage: SYSTEM-SOLVABLE.** The behavior is already Brian's ruling (signal-based, "if possible," ruled intake doors); what remains — join semantics, how visitor signals enter the identity machinery, populating the link — is s1/s6 engineering, sequenced after Item 1 settles which set is canonical. The system will design it and report the design; the options below are the recorded alternatives, not a question to Brian.

**The question in one sentence:** Visitor identification is ruled to resolve into `people.people` — but the link that would carry it (`identity_people.people_person_id`) is populated on 0 of 441 rows in the stable set, so how do visitor signals actually attach to a person?

**Brian's documented position**
- "tools pages should seek to determine who the visitor is, if possible and integrate it to a people.people record, if possible" (2026-11-28 14:50 CST — events spec visitor-identity addendum, commit `5b86ee7`). Signal-based only: a tracked-link click, a registration, or a form; no signal means the visitor stays anonymous; new people enter only via the ruled opt-in / system-enrolled doors (2026-11-18).
- The measurement it feeds is also his: "we are really watching clicks to the 'enrollment' button links -- and who did it" (2026-11-18 11:33 CST).

**The evidence**
- *His record (dig, corrected):* the dig first reported the join mechanically complete (3,948/3,948 linked — Set 1); the correction banner REVERSES that: in the stable Set 2 the link column is populated on **0 of 441** identity rows. The events spec's own framing — the join is s1/s6 design work, its semantics undocumented — was the accurate one.
- *His record:* even in Set 1, what was missing was documented *semantics* (which side wins, how visitor signals enter the identity machinery), not the link. `identity_resolution.py` is documented as social-profile resolution anchored to `people.identity_people`; visitor signals are not among its documented inputs in either set.
- *Dependency:* this item sits directly under Item 1 — if Set 1 is recovered as canonical, the link exists and only semantics are missing; if Set 2 is canonical, the link itself must be built/populated before any visitor signal can land on a person.

**What a decision would touch**
- Events chain: s1 (14333) — the identity join's semantics and population path; s6 (14338) — measurement reports WHO came, which is impossible until signals resolve.
- Content chain: s2 (data model) and s7 (14317) — the same join carries readership/attribution per-person resolution.

**The options**
- **A. Keep Brian's position as-is** — signal-based resolution into `people.people` as ruled; s1 designs the join semantics AND the link population as first-class build work (the spec's current framing), sequenced after Item 1 settles which set is canonical.
- **B. Stage identification in two tiers** — Tier 1 ships with the registry: registrations and form submits create/attach person records directly at the ruled intake doors (no identity-machinery dependency); Tier 2 (tracked-link and cross-surface resolution through `identity_people`) waits for Item 1 + the join build.
- **C. Park person-resolution** — events measurement launches as counts-only (registrations, attendance, clicks as aggregates) and the WHO-came layer is added when the join exists.

---

## Item 3 — Where does intent strength live? (dig G-2)

**Triage: SYSTEM-SOLVABLE.** The store choice is engineering under Brian's ruled behavior (accumulate, potential-only). The system will pick the home in the s1 data model — working default is Option A, the s6-owned store the spec already assigns — add the behavioral-signal field to the dossier template, and report the choice through the QA desk. The options below are the recorded candidates, not a question to Brian.

**The question in one sentence:** Accumulated intent strength has four candidate homes in the existing record and no ruling picks one — where does it live?

**Brian's documented position**
- "on events, if a visitor selects 'Zilara', I want them tagged potentially for Zilara. if they visit another day and select it again, thrn it's stronger. each time they visit and select Zilara, the signal and intent is stronger for that selection." (2026-11-28 14:58 CST — events spec intent addendum, commit `46cc461`). Accumulation is ruled; the tag is POTENTIAL only, never a conclusion; the arithmetic and, by extension, the store are build-step design work (s1/s6), not specified by Brian.
- The destination fields exist in his record: the friend-dossier VETTED template *requires* "Sell-to fit — ASSESSMENT" and "Not-sell-to — ASSESSMENT" per person — today built only from profile/post evidence; no dossier cites a behavioral signal (dig §1A row 3).

**The evidence**
- *His record (dig §1C; set labels per the correction banner):* (1) `people.contact_product_interest` — purpose-built (lead_id, product_id, **interest_level integer**, contact_date, contact_method, response_text), **0 rows in both sets**, and its `lead_id` is a uuid against `people.people`'s integer id — a key mismatch to fix or route around. (2) `people.person_tags` — typed tag table (person_id, tag_type, org_id, notes): 11 rows in Set 1 (pipeline_prospect, inner_circle, inner_circle_candidate); 906 program-flavored rows in Set 2 (edina_prospect ×423, oliabo ×474, wellness ×9). (3) `people.people.interests[]` — populated on 1,053 rows (Set 1) / 12,470 rows (Set 2) of the whole table. (4) A new store owned by events s6 — the spec already assigns s6 "the signal store, the strength measure, the absence questions, and the help-deciding flag."
- *His record:* the dossier template has **no field for behavioral/intent signals** — whichever home is chosen, the consuming surface needs a field added before the feed has anywhere to land.
- *Constraint (his record, dig C-5):* labels are assessments, not facts; any strength *number* sits under Item 5's scores caveat.

**What a decision would touch**
- Events chain: s1 (14333) — data model picks the home; s6 (14338) — owns the signal store per the spec either way (as writer, or as owner of a new store); s4 (14336) — emits the selection signals that land there.
- The dossier template (`~/workspace/contacts-audit/dossiers/_TEMPLATE.md`) — a behavioral-signal field, if dossiers are to consume the feed.
- Item 4 (the event-level store) is this item's sibling: strength is the aggregate, signals are the events under it.

**The options**
- **A. New s6-owned store** — intent signals and strength live in a purpose-built store in the events system's own schema, keyed to `people.people` integer id, with the dossier/qualification consumers reading from it. Cleanest fit to the spec's existing assignment; one more store to keep honest (see Item 11).
- **B. Adopt `contact_product_interest`** — fix the uuid/integer key mismatch and use the purpose-built table that already exists; strength = its `interest_level`. Reuses a documented home; inherits a table nothing has ever written to.
- **C. `person_tags` + `interests[]`** — potential tags as typed rows in `person_tags`, strength carried as a tag attribute/notes convention. Least new machinery; weakest arithmetic support (no numeric strength column), and `person_tags`' contents differ between the two database sets (Item 1).

---

## Item 4 — Two tables named `engagement_events` (dig D-3)

**Triage: SYSTEM-SOLVABLE.** One store gets picked in the s1 data model and the pick is documented in the QA desk's intent records so no third table appears; the options below are the recorded candidates, not a question to Brian.

**The question in one sentence:** Signal events have to land somewhere — there are already two tables named `engagement_events` in two databases, and building the intent store without choosing creates a third.

**Brian's documented position**
- No ruling names a signal-event store. The intent addendum assigns ownership, not a table: "Step s6 owns the signal store" (2026-11-28, commit `46cc461`).

**The evidence**
- *His record (dig §1B, corrected):* `people.engagement_events` (people_unified) is person-keyed (`person_id`, `event_type`, `event_data` jsonb, `source_agent`) — 4,021 rows in Set 1, **3 rows in Set 2**. `successbrian_os.engagement_events` (ecosystem_central) holds **0 rows**. Same name, different databases, one effectively empty in the stable set.
- *His record:* the events system's own registry lives in a separate `events` schema by design (one wrong query must never leak the private calendar) — a signal store placed by the same logic would sit with the events system, not inside either existing table.
- *Dependency:* Item 1 again — which `people.engagement_events` is real (4,021 rows or 3) changes whether there is an existing person-keyed event history to build on at all.

**What a decision would touch**
- Events chain: s1 (14333) data model; s6 (14338) signal store build.
- The QA desk's intent records (named consumers, expected joins) — whichever table is chosen becomes a documented join other systems will rely on.

**The options**
- **A. One new store, events-owned** — signal events land in the events system's own schema (alongside Item 3's strength store, or as the same build); both existing `engagement_events` tables are left to their current owners and explicitly NOT used, with the choice documented so no third ambiguity appears.
- **B. Adopt `people.engagement_events`** — write signals into the existing person-keyed table in people_unified. Reuses the shape; couples the intent system to the database whose state Item 1 has open, and to whichever row-count turns out real.
- **C. Adopt `successbrian_os.engagement_events`** — the empty ecosystem_central table becomes the signal store. Same database family as the events registry's measurement joins; starts from zero rows in both sets, so nothing is inherited either way.

---

## Item 5 — Signal arithmetic: does strength decay, and is a strength number a "score"? (external verdict 7 + dig C-5)

**Triage: BRIAN-LEVEL.** Brian's design says strength only grows; documented scoring practice says strength that never fades goes stale and wrong. Whether his accumulate-forever design gains decay is a change to *his* intent design, and whether a stored strength number falls under his Qwen-3.6 scores caveat is a reading of *his* ruling. Only he settles either.

**RULED (Brian, 2026-11-28).** Brian settled this item the same evening, in his own words: (18:32 CST) "if someone clicks once returns again a second day, I don't think that signal should fade"; (18:33 CST) "one visit after a year... then a slow fade ... if they aren't opening emails, clicking other links, inactive everywhere we watch"; final clarification (18:38 CST): "the signal fades ONLY when it's a single visit and then, only after a year". The rule: **a signal built on repeated activity never fades** — returns keep it alive and growing. **Fading applies only to a signal resting on a single visit, and only after a year has passed since that visit,** the person inactive everywhere watched in the meantime; the fade is **slow** (exact arithmetic is s1/s6 build-step work, bounded by "slow" and the one-year gate). Strength stays a **plain count + recency measurement, not a graded score** — so it is not a "score" under the Qwen-3.6 caveat. Encoded: EVENTS_SYSTEM_SPEC.md commit `fa252b1` (correcting the earlier same-day reading in commit `83552e0` at Brian's direction) and PM decision `270759` on events-system-s6-measurement-join (superseding the contested sentences in decision `270758`). The options below are superseded by this ruling.

**REFINEMENT (Brian, 2026-11-28 18:45 CST, verbatim):** "but there needs to be at least one year of nothing. no site visits, no emails, no calls, no email opens, no likes or comments on social media" — said while adopting the pattern drawn from his two ruled points: **each visit buys a year** — a signal starts its slow fade only after as many years of silence as it has visits. The refined model: the fade clock runs ONLY on total silence — at least one year of nothing across every watched channel (Brian's list: no site visits, no emails, no calls, no email opens, no likes or comments on social media); ANY activity on ANY watched channel means the clock is not running. Endurance = visits × 1 year of that total silence (1 visit → fade begins after 1 year; 2 visits → after 2 years, so Brian's 18-month case sits inside the endurance, unfaded); minimum endurance is one year regardless. The fade itself is slow, and any return of activity stops it and builds the signal again. This refines the ruling above: the single-visit case is the n=1 instance of the general pattern, not a special case; the earlier ruling's core (repeated activity never fades while active; slow fade; strength = plain count + recency, not a graded score) stands. Encoded: EVENTS_SYSTEM_SPEC.md commit `71b3650` and PM decision `270760` on events-system-s6-measurement-join, refining decision `270759`.

**ESCALATION (Brian, 2026-11-28 18:48 CST, verbatim):** "two recent visits needs to jump importance a lot. three visits, even more. important contacts researched harder" — the growth side of the model, beside the fade rulings above: RECENT repeat visits escalate a contact's IMPORTANCE steeply, not linearly (two recent visits = a big jump in importance; three visits = even more; the underlying count stays a plain count + recency measurement, while the importance weighting on recent repeats is deliberately steep — exact curve = s1/s6 build-step arithmetic, bounded by Brian's "jump a lot / even more"). Importance drives research depth: important contacts are researched harder — the importance ordering s6 produces is a documented input to enrichment/research prioritization (the dossier program researches the important harder); enrichment only, never outreach (standing enrichment ≠ reach-out rule). Same purpose as the fade model, in Brian's words (2026-11-28 18:46 CST): "Overall, I am trying to reduce noise" — importance concentrates research effort where the signal is real. Encoded: EVENTS_SYSTEM_SPEC.md commit `7428185` and PM decision `270762` on events-system-s6-measurement-join.

**INTENT QUALITY (Brian, 2026-11-28 18:51 CST, verbatim):** "and visits with strong intent need to really matter. Gary Champion is 'tribe'... not really buying .... does that make sense" — not all visits carry the same intent: the model separates TRIBE engagement (shows up, participates, likes, comments — belongs to the community; a real and valued RELATIONSHIP signal) from BUYING intent (moves toward a decision: selecting a program, moving along join/purchase paths, returning to decision points). Visits/actions with strong buying intent are the ones that "really matter" for importance — they carry the heavy weight in the escalation model above. Tribe engagement must not be weighted as buying interest: a frequent tribe visitor must not surface as a hot buying prospect on visit counts alone. Calibration example, in Brian's words: Gary Campion is "tribe" — present, engaged, part of the community — "not really buying" (Brian's message spells the name "Champion"; the people record's spelling Campion stands). Which actions count as strong-intent is s1/s6 build-step classification work; the distinction is Brian's assessment for calibration, not a character verdict on any person. Encoded: EVENTS_SYSTEM_SPEC.md commit `18a23be` and PM decision `270764` on events-system-s6-measurement-join.

**The question in one sentence:** Your design has intent strength grow with every repeat selection and never shrink — should strength also fade when selections stop, be capped, and count as a "score" under your rule that scores are irrelevant unless graded by Qwen 3.6?

**Brian's documented position**
- "each time they visit and select Zilara, the signal and intent is stronger for that selection" (2026-11-28 14:58 CST). Accumulation is the design; the spec addendum states the arithmetic — "raw counts, recency weighting, any decay — is build-step design work for s1/s6, labeled as such and NOT specified by this addendum." Decay is neither ruled in nor ruled out; it was left open.
- The scores caveat is his standing rule: lead scores are irrelevant unless graded by Qwen 3.6 (carried on the Prima slate and the dossier program). The dig's constraint C-5 records the consequence: any strength *number* sits under that caveat unless Brian rules it an exception.

**The evidence**
- *Independent external (benchmark verdict: contradicted if no decay):* every documented scoring system decays — a practitioner template runs −20% at 30 days inactive, −50% at 60, reset at 90 (percentages are illustrative templates everywhere found, *not* validated benchmarks). Caps so repeated behavior cannot inflate a score indefinitely, and negative scoring (existing customer removed from prospect scoring; unsubscribe negative; support-only browsing small negative) are standard parts of the same documented shape (HubSpot pattern).
- *Independent external:* signals are weighted by cost — a registration, attendance, or form outweighs clicks; a filter click is the weakest documented signal class, and fit (who they are) and engagement (what they did) are kept as separate axes rather than one collapsed number.
- *His record (constraint C-3, ruled 2026-11-18):* suppression is per-campaign — "a stop stops only that campaign" — so any negative-scoring element may route a person (e.g., to a customer track or a question) but may NOT build a global suppression or exclusion from signals alone.
- *His record:* the reminder subscription (S-1) is already recorded as a high-weight signal class — the weighting question is live in the design even before arithmetic is set.

**What a decision would touch**
- Events chain: s1 (14333) — the arithmetic is data-model work; s6 (14338) — owns the strength measure that implements it.
- Every consumer of strength (dossier assessments, Lead Intel qualification, Runners PREDICT) inherits whichever arithmetic and caveat-reading is ruled.

**The options**
- **A. Keep Brian's design as-is** — strength accumulates and never decays; no caps; the stored strength is a count of selections, labeled an assessment, and consumers are told it does not fade.
- **B. Accumulate, with decay and caps** — selections strengthen as ruled, but strength fades on a documented inactivity schedule (30/60/90-day shape, exact numbers set in the plan and recalibrated quarterly) and repeat selections within a window are capped; negative signals route only (customer track, question), never global suppression, per C-3.
- **C. B, plus the scores caveat applied in full** — no consumer may act on a strength *number* until the arithmetic is graded under the Qwen-3.6 rule; until then consumers see only the potential tag and the raw selection history, not a computed strength.

---

## Item 6 — Absence questions: look it up, file it, or just note it? (external verdict 8 + dig path 4)

**RULED — Brian, 2026-11-28 18:56 CST:** "we have to find ways to figure out if someone is in got backup or not.." — Brian's answer goes further than any single option below: the system actively FINDS WAYS to establish membership status (per program; GotBackup named). The ways, in order of trust: (1) Brian's own records — enrollment/downline data for people he sponsored, enrollment records through his links and join pages, the people record's own fields and tags; (2) asking directly at capture points — registration and join forms simply carry the question ("already a member?"); self-identification is the most reliable source; (3) documented public signals the person themselves publishes (their own posts/profiles), gathered by enrichment. Status is recorded as CONFIRMED (with its source) or UNKNOWN — absence of a record is UNKNOWN, never "not a member," and clicking behavior, including never selecting a program, is NEVER evidence of membership either way. What these ways still cannot settle routes to the Resolution System as a filed question — not to Brian, not to a guess. Encoded: events spec commit 3daad99; PM decisions 270766 (s6, membership resolution + Resolution routing) and 270767 (s1, membership status + source as first-class record fields).

**Triage: BRIAN-LEVEL.** Brian's design already rules that absence raises questions and never answers — what is unsettled is what the system *does* with the question, and that handling is part of his intent design ("we should now wonder..."). The route options below are his to pick; the lookup mechanics themselves are system work under whichever route he rules.

**The question in one sentence:** When a regular visitor never selects a program, should the system check the record for the answer first, file what's left to the Resolution System, or simply leave the question noted on the person's record?

**Brian's documented position**
- "if they've visited five times and never selected got backup we should now wonder... are they in n got backup, have they never heard of it." (2026-11-28 14:58 CST; "in n got backup" = "in GotBackup"). The spec addendum encodes it: absence raises a labeled QUESTION attached to the record; "the system records the question; it never infers the answer."
- His standing rule for questions (2026-11-15): questions go INTO the system to be worked out; only the residue the system cannot figure out surfaces to him.
- Not-knowing ≠ not (2026-10-23): absence records as UNKNOWN/question, never as a negative fact — already encoded as dig constraint C-6.

**The evidence**
- *Independent external (benchmark verdict: contradicted as an inference; supported as a lookup):* no source — vendor, academic, or practitioner — validates inferring "already a member" or "never heard of it" from non-selection; the benchmark searched directly and found none (absence of precedent, reported as such). Documented practice answers membership from the database record, and uses absence only as decay/routing. Non-selection is also produced by ordinary browsing, bookmarks/deep links, and choice overload.
- *His record:* membership is often checkable without asking anyone — `people.people` carries `mlm_companies[]` and `status`, and the sponsorship goals' counting is back-office truth on record (dig §1A row 8). What the record cannot settle is exactly the Resolution System's documented intake class — but no document names the events system as a producer to that intake (dig §1A row 6).
- *His record (constraint C-1):* whatever route is chosen, the question enriches the record only — it never triggers contact.

**What a decision would touch**
- Events chain: s6 (14338) — raises and routes the absence questions.
- Resolution System chain (13817–13821) — whether the events system is wired in as a named producer at its s4 (wire-producers step).

**The options**
- **A. Keep as-is** — the question is annotated on the person's record and stays there; nothing looks it up automatically and nothing routes it.
- **B. Lookup first, Resolution intake for the residue** — the system checks the people record (and back-office facts on record) when the question is raised; what the record answers is recorded as the answer with its source; what it cannot answer enters the Resolution System's one intake as a filed question — surfacing to Brian only if the system together cannot resolve it, per his 2026-11-15 rule.
- **C. Lookup only** — the record is checked and what it says is recorded; where the record is silent, the question is dropped rather than filed anywhere.

---

## Item 7 — The help-deciding flag: what should raise it? (external verdict 9)

**Triage: BRIAN-LEVEL.** The flag is Brian's design and its framing is reader-facing behavior — how a visitor gets treated because the system thinks they might need help. The conditions and the framing are his to settle; the instrumentation is system work under his ruling.

**The question in one sentence:** Should heavy browsing alone flag someone as possibly needing help deciding, or should the flag need the documented hesitation conditions — and should the events and join pages offer a visible "help me choose" path so people can say it themselves?

**Brian's documented position**
- "lots of visiting and clicking around might mean they need help and are trying to decide. this is display and intent discovery in one tool" (2026-11-28 14:58 CST). The spec encodes the flag as MAY NEED HELP DECIDING — a follow-up candidate surfaced only through the standing gates, prepared, never auto-outreach (also dig constraint C-1: enrichment ≠ reach-out).

**The evidence**
- *Independent external (benchmark verdict: improvable):* proactive-help practice exists but is conditioned — dwell of ~90 seconds or more on a decision page without acting, repeat visits, a stall at a commitment step, exit intent. Exit-intent prompts convert ~2.81% on average across large samples. Page count alone will mostly flag the most engaged readers — and the operator's own team and competitors.
- *Independent external:* the framing rule is explicit in practitioner scripts — offer help "without telling them you watched them" ("still comparing? happy to help you decide"), because follow-up that reveals cross-page surveillance is the documented creepiness trigger (vendor survey: 64% have experienced personalization that felt invasive; peer-reviewed work ties creepiness to ambiguity about how the data was got).
- *Independent external:* choice overload is a competing explanation for the same behavior — the classic study: 24 options → 3% bought; 6 options → 30% bought. Unsettled browsing across several programs may be an artifact of the menu's size; the documented fix order is to curate the choice set and add a guided path *first*, then treat what remains as a help signal. A "help me choose" path is the documented escape hatch and converts inference into self-identification.
- *His record:* his surfaces do list several programs side by side (the join page concept, approved 2026-11-28 14:40 CST, is a menu of the MLMs people can join him in) — the overload condition is present in his own design.

**What a decision would touch**
- Events chain: s6 (14338) — the flag's trigger conditions; s3 (14335) and s4 (14336) — a "help me choose" path on the public face and surface blocks, if adopted.
- Any prepared follow-up copy standards (soft framing, no surveillance reveal) wherever the flag is consumed.

**The options**
- **A. Keep Brian's design as-is** — visiting and clicking a lot raises the flag; follow-up stays a prepared candidate under the gates.
- **B. Condition the flag** — the flag requires hesitation evidence (dwell on decision pages + repeat visits + a stall), per documented practice, and any prepared follow-up uses the soft framing: an offer of help that never references the browsing.
- **C. B, plus a visible "help me choose" path** — the events page and join page carry a guided path for the undecided, so visitors can self-identify; the flag then covers only those who neither settle nor take the path.

---

## Item 8 — Reminders: which gate do reminder messages pass through, and do the text and replay legs get built? (S-1/S-2 remainder)

**Triage: BRIAN-LEVEL.** The gate question touches Brian's own master-switch and draft-gate rulings — no existing ruling names the treatment of opt-in reminder messages, and the spec explicitly reserves it: "the plan proposes, Brian rules." The SMS/WhatsApp and replay legs are reader-facing behavior he has not ruled on. (The same-day-change *mechanics* are system work under whichever gate treatment he rules.)

**The question in one sentence:** Email timing is ruled — but do reminder messages run under your campaign gates (master switch, draft gate), as their own opt-in class, and should the system also build the text-message leg and the replay/no-show legs the research describes?

**Brian's documented position**
- Ruled: the subscription system (S-1, 15:10 CST) and the email timing — T-2 days, T-1 day, T-1 hour (S-2, 15:17 CST). The spec addendum records the rest verbatim as open: reminder messages are "opt-in subscription messages — a person asked for them — NOT campaign sends. **OPEN QUESTION for the plan (labeled, not resolved here):** how reminder messages sit with the master outbound switch and the draft gate... no existing ruling names their treatment."
- His gates themselves are ruled: master outbound switch OFF and under his control; every campaign draft until he releases it (2026-11-18). Unsubscribe for reminders is topic-level by default per his per-campaign stop ruling (2026-11-18), with the global-opt-out refinement already filed for the Dec 2 sitting — not pre-decided here.
- No-Zoom constraint (S-4): no platform sends any of this for him; his system sends every leg it has.

**The evidence**
- *Vendor (reminders research):* calendar subscription alone cannot carry same-day changes — iCal feeds are pull-based and client-refreshed (Google ~12–24 hours, Apple ~15 minutes to a few hours, Outlook ~3–12 hours, per Luma's help documentation). A cancellation or time change inside 24 hours may reach calendar subscribers too late; the research's documented safety net is an active message push to registrants regardless of sequence position.
- *Vendor (reminders research):* the ruled email sequence sits inside the researched envelope — the template's cap is 3 pre-event emails; one dataset (WebinarGeek, vendor) found a second reminder can hurt and the 1-hour email the best single performer (50.7%), which Brian's T-1h matches. Small-host planning figure from the Demio dataset: ~22% live attendance for hosts under $1M revenue.
- *Independent-ish (reminders research):* SMS + email together beat either alone (Apptoto dataset, ~178k appointment reminders: SMS reply 30% vs email 12% — replies, not attendance). Compliance shape: informational reminders need prior express consent (number given in context); marketing texts need prior express *written* consent; mixing promotion into a reminder reclassifies the whole message (TCPA, $500–$1,500 per message); WhatsApp reminders need opt-in and pre-approved utility templates, zero promotional content.
- *Vendor (reminders research):* replay windows converge on 48–72 hours across funnel guides (the window is the usable evidence; attached revenue percentages are unverified vendor assertions), with separate follow-up for attendees vs no-shows, and the next occurrence of a series as a stronger no-show call-to-action than the replay alone.

**What a decision would touch**
- Events chain: s3b (14343) — the reminders step itself: gate treatment, the change-push rule, and whether SMS/WhatsApp and replay legs are in its scope; s5 (14337) — sharing preparation reuses the reminder plumbing either way.
- Content chain: s2b (14321) — the unified subscription registry carries reminder subscriptions and their consent state (channel consent stored separately from topic consent, per the research's sync design).
- The Dec 2 sheet's D3a/global-opt-out item — the reminder unsubscribe semantics inherit whatever lands there.

**The options**
- **A. Reminders under the campaign gates as-is** — reminder messages are treated like campaign sends: nothing goes out until released under the draft gate, master switch governing all of it; email leg only, as ruled; same-day changes wait for a released send like everything else.
- **B. Reminders as their own opt-in class** — because a subscriber asked for them, reminder messages run on subscription consent outside the campaign draft gate, still under the master switch as the single kill control; reminder copy is logistical-only by rule (any promotion reclassifies it — prohibited in reminders); same-day changes and cancellations are pushed immediately by message, never left to the calendar feed. Email leg only for now.
- **C. B, plus the remaining legs** — an SMS (and/or WhatsApp utility-template) leg built with its own captured opt-in, and the post-event legs built: no-show replay with a 48–72-hour deadline plus the next-occurrence invitation, attendee recap separately.

---

## Item 9 — The linktrack table is empty: the click feed the design leans on has almost no data (dig D-1)

**Triage: SYSTEM-SOLVABLE.** A writer that doesn't land rows is a defect to diagnose and fix, not a design question. The system will: trace why `public.link_click_events` holds 0 rows while the spec describes linktrack writing there, fix the writer at 95% under the self-healing clause (register, verify, roll back on harm, log), and report through the QA desk. Until clicks are verified flowing, s6 and every consumer treat the click feed as absent. No question goes to Brian.

**The question in one sentence:** The events spec says linktrack writes identified clicks to `public.link_click_events` — the table holds 0 rows, so where are clicks actually landing, if anywhere?

**Brian's documented position**
- The measurement ruling the machinery serves: "we are really watching clicks to the 'enrollment' button links -- and who did it" (2026-11-18 11:33 CST). The visitor-identity addendum leans on the same machinery: "linktrack already carries identity for enrollment clicks."

**The evidence**
- *His record (dig §1B, both sets agree):* `public.link_click_events` = **0 rows**; `people.link_clicks` = **7 rows** (6 with person_id). The tracked email machinery reads similarly thin: `public.email_recipients` 1,484 rows, 11 opens, **0 clicks ever**.
- *His record:* the identity-carrying click feed is ruled and designed, but as data it is near-zero today — any utilization plan that assumes a working click feed inherits this gap silently unless it is fixed and verified first.

**What the system will do / steps touched**
- Events chain: s2 (14334) registry-feeds and s6 (14338) — neither may presume click data until the writer is verified; the fix itself runs under the spencer cycle's fix-at-95% clause with a QA registration.

---

## Item 10 — Attendance truth: forward capture is ruled; the historical baseline is zero (dig G-1 + G-4)

**Triage: SYSTEM-SOLVABLE.** The forward half was settled by Brian's no-Zoom ruling (S-4): his machinery captures attendance as a first-class record. What remains is a fact to record honestly — there is no historical baseline — and one real-world status (Edina) that Brian has already said he will verify with Lidy Flom himself. Neither needs a ruling from this review.

**The question in one sentence:** Attendance was never recorded for the events that already ran — invites exist, attendance doesn't — so what does the system's "who came" start from?

**Brian's documented position**
- Settled forward (S-4, 2026-11-28 15:19 CST): attendance capture is his own machinery's job, a first-class record, since no platform does it for him.
- Edina: Brian is unsure whether the Edina opportunity nights still run and has said he will verify with Lidy Flom (2026-11-18). That check is his; the registry's job is to hold the series as status-unknown until it lands.

**The evidence**
- *His record (dig §1B/§1D):* `people.zoom_campaign_emails` holds 256,971 rows — an invite *send pool*, not attendance. Edina's playbook documents grades and a 24-hour reminder, in prose in a harvest doc; who actually attended any of the documented series (Dr. Jerry Zoom, Edina nights Jun 11 → Oct 1) is recorded nowhere. Edina has no record after Oct 1 — its current existence is UNKNOWN (G-4).

**What the system will do / steps touched**
- Events chain: s1 (14333) enters both anchor series with attendance baseline = zero, labeled as such — measurement starts at launch and no historical attendance is ever backfilled or implied; s6 (14338) reports attendance only from captured records. Edina's series record stays status-unknown until Brian's Lidy Flom check lands.

---

## Item 11 — Vera: a second person-signal system with no named consumer (dig D-4)

**Triage: SYSTEM-SOLVABLE.** Consumer-or-pause for Vera is already on the intel evaluation's follow-through list as a system-decided item under the ecosystem-decides doctrine. The system will: name a consumer for Vera's person-signals in the utilization plan or pause legs, and evaluate Vera's outputs as an *input* to the intent store (Items 3–4) rather than letting two person-signal systems run without consuming each other. Reported through the intel/QA channel; no question goes to Brian.

**The question in one sentence:** Vera's 11 relationship-intel legs run daily/weekly and no document names anything that consumes their output — if intent signals land in a new store while Vera stays siloed, the ecosystem holds two person-signal systems, neither consuming the other.

**Brian's documented position**
- No ruling names a Vera consumer or a Vera pause. His QA desk design is the standing guard: its intent records flag "a process with no consumer (Vera shape)" mechanically.

**The evidence**
- *His record (dig §1A row 10, as corrected):* the dig's first set reported `vera_result` populated on 0 rows; the stable Set 2 shows it populated on **14,952 rows** — so "Vera writes nowhere" is superseded. The half that stands on the intel evaluation's record: 11 legs run, and no consumer is named in any current surface.
- *His record:* this is the exact failure shape the QA desk was built to flag (Item: QA desk, dig §1A row 7).

**What the system will do / steps touched**
- Events chain: s6 (14338) — the intent store's design evaluates Vera outputs as an input class. Intel system: the Vera consumer-or-pause follow-through executes alongside the utilization plan, not after it.

---

## Item 12 — Solo-scale signal discipline: how much intent machinery can one operator actually run? (external §6)

**Triage: SYSTEM-SOLVABLE.** Signal count, thresholds, and recalibration cadence are design defaults the system sets, measures, and adjusts — surfaced to Brian as results in the QA desk's weekly review, not as questions. If measured precision stays poor, the system raises thresholds itself under the ecosystem-decides doctrine.

**The question in one sentence:** At a solo operator's volume, weak-signal flags are mostly false positives and burn follow-up hours — how small does the signal set stay for the intent layer to pay?

**Brian's documented position**
- No ruling sets a signal budget. His design names the signals themselves: filter selection, repeat selection, reminder subscription (high-weight), absence questions, the help flag — five classes already in the spec.

**The evidence**
- *Independent external (benchmark §6):* the sensible solo configuration is 5–8 signals total, two thresholds (automated nurture / personal follow-up), decay at 30/60/90 days, and a short periodic review of which flags actually converted; scoring models need quarterly recalibration against outcomes. Below the volume where thresholds fire, the registry + reminders carry all the value and the intent layer is overhead. By analogy to measured B2B rates (28–40% false positives, one self-published test), acting personally on every weak flag means most conversations are with non-buyers.
- *His record:* Brian's follow-up capacity is the scarce resource the whole ecosystem design already assumes (questions surface to him as residue only, 2026-11-15).

**What the system will do / steps touched**
- Events chain: s6 (14338) ships with the five designed signal classes and two thresholds (annotate / flag); precision of flags is a standing QA desk weekly-review input, and the signal set expands only on measured precision.

---

## Item 13 — Readership analysis doesn't name this feed — and its own input is off (dig G-3)

**Triage: SYSTEM-SOLVABLE (design half).** Naming event/intent aggregates as a readership input is a content-chain design join the system documents itself. The one Brian-owned switch underneath it — flow capture on/off — is already his open call from earlier today (presented, unanswered, deliberately not flipped); this review does not re-ask it, it only records the dependency.

**The question in one sentence:** Blog readership analysis is a documented consumer-shaped hole — but no document names event/intent data as one of its inputs, and the input it does run on (flow capture) is currently disabled.

**Brian's documented position**
- Readership analysis is a required planning-package item for every blog (done for 1 of 27). Flow capture's on/off is Brian's open call, pending since 2026-11-28 ~11:52 CST.

**The evidence**
- *His record (dig §1A row 5, Part 2 path 5):* the content system's attribution and the blogs' capture gate both run on flow-shaped data, and per-program event interest is a documented *kind* of demand signal for what to make — but event/intent data is named as a readership input nowhere.

**What the system will do / steps touched**
- Content chain: s7 (14317) documents event/intent aggregates as a named readership input, so the feed has a consumer on paper before it has data; utilization of that path stays blocked until flow capture's state is settled by Brian's existing open call.

---

## Item 14 — ContactFlowCRM has no documented intake for behavioral signals (dig G-5)

**Triage: SYSTEM-SOLVABLE.** Whether the CRM later consumes intent signals is a design question inside ContactFlowCRM's own build chain. The system will file it there as a documented open question — so a future CRM signal store is never built by accident as a second truth about a person — and build nothing now.

**The question in one sentence:** The product whose documented core is relationship detail has no documented way to receive page/event behavior — if it later builds its own signal store, that's a second truth about a person beside `people.people`.

**Brian's documented position**
- ContactFlowCRM's documented core includes relationship + collaboration-potential logging; its GOAL.md contains no call for intent/behavior signals (dig §1A row 9, grep-verified 2026-11-28).

**The evidence**
- *His record:* NOT DOCUMENTED as a consumer of this feed — recorded as a gap precisely so the plan stage decides it deliberately instead of the CRM improvising it later.

**What the system will do / steps touched**
- ContactFlowCRM build chain: the intake question is filed as a documented design question (consume from `people.people` / the Item 3–4 intent store, or stay relationship-only). Events chain: no step changes.

---

## After this review

Per Brian's sequence, the **plan stage** follows: the utilization plan is built from the SYSTEM-SOLVABLE items' stated system actions plus whatever Brian rules on Items 5–8, encoded into the events spec/PM chain (14333–14339 + s3b 14343) the way the 2026-11-28 rulings were. Nothing in this document has been decided or redesigned by being listed here.
