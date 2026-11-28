# One Resolution System — Spec

**Status:** SPEC ONLY (Brian's ruling, 2026-11-28 11:05 CST; staged into the PM queue
the same day, registration only — nothing in this document is built yet). The build
proceeds through the chained PM steps listed at the end.
**Home when built:** `successbrian-os/tools/resolution/` on alpha (proposed; the
system's storage home is a design output of steps s1/s2 — see Unknowns).
**Goal of record:** `successbrian_os.sbos_goals` row "One Resolution System"
(slug `resolution-system`). Per Brian's standing ruling, builds live in
SuccessBrian OS; Muse-side records are interim only.

## The ruling (Brian, 2026-11-28 11:05 CST)

> "fix everything it is 95% sure of.... things it is unsure of but need fixed, we
> need an ecosystem way to resolve all these from multiple sources (one system to
> resolve all)"

The 95%-sure half is already standing law (below). This spec covers the other
half: **one system** that resolves the unsure-but-needs-fixing items — from
multiple sources — instead of each worker parking them, or surfacing them to
Brian one by one.

## The problem it answers

From the intent–restriction audit (2026-11-28, item 22 / mechanism M6): the
Spencer cycle holds Brian's explicit fix authority, yet its logs carry ~226
"no fix attempt" lines across nine days (Nov 20–28), with chronic failures
(QA 502, QA 598) riding unrepaired. The deferral is a classification habit, not
a clause: an unsure item gets labeled out of scope and parks. Every producer in
the ecosystem has the same hole in its own shape — QA failures, coverage-watch
exceptions, restriction-audit flags, clerk uncertainties — and each one either
parks the item in a side queue or escalates it raw to Brian. Brian's
questions-into-the-system ruling (below) already forbids the raw escalation;
what does not exist yet is the one place the question goes to be *worked*.

## Standing rulings this system carries (verbatim)

**The 95% rule** (Brian, 2026-10-26):

> "if you are 95% or more sure on anything, please do it do it do it. code things
> solve problems, optimize."

(Brian, 2026-11-11):

> "do not wait for my GO. when I initially tell you something, you do things you
> are 95% sure of."

**Questions go into the system** (Brian, 2026-11-15):

> "i want you to submit your questions into the system to work them out; and only
> surface to me the things that you and the system together cannot figure out"

**Carry-forward** (Brian's standing calendar law, applied here to resolution
items): a missed or unresolved item never vanishes and is never counted as
handled; it carries forward until it is resolved or Brian explicitly cancels it.

**Enrichment ≠ reach out** (Brian, 2026-11-28): internal work runs on its own;
outward actions stay gated. Consequence for this system: it resolves knowledge
and internal, reversible fixes. A resolution that would require an outward
action (send, buy, publish, contact, deploy) is NOT executed by this system —
it becomes residue for Brian, with the evidence attached.

## The design

1. **ONE intake.** Any ecosystem worker — Spencer cycle, the desks, QA, the
   coverage watch, the restriction audit, the clerk — files an unsure item
   ONCE into this system. Never a per-job side queue; never a chat question to
   Brian as first resort. An item is filed with: what is broken or unknown, the
   evidence in hand, what the filer already checked, and what "resolved" would
   look like.
2. **Multi-source resolution.** The system works each item against multiple
   sources: the full record (Postgres, Atlas, the memory files), other desks'
   and agents' knowledge, live checks against the machines, and public
   research. What the combined evidence settles is resolved, and the resolution
   is encoded back into the record **with citations** — a resolution that lives
   only in a chat transcript is a storage failure (Brian's standing rule).
3. **Residue only to Brian.** What the system and its sources together cannot
   resolve surfaces to Brian as a narrowed either/or with context attached,
   grouped — never as a raw findings list for him to rule item by item.
4. **Carry-forward.** Unresolved items persist in the system and age visibly.
   Nothing silently drops; an item leaves only by being resolved or by Brian
   explicitly cancelling it.
5. **The 95% boundary stays sharp.** This system never becomes a parking lot
   for sure work: a producer that is 95% sure fixes it itself under the 95%
   rule and never files it here. Filing an item the filer could have fixed is
   itself a reportable defect (the audit's deferral counter is the measure).

## Step 1 is an inventory, not a design

Brian's rule is ONE system — so the first build step maps the existing partial
machinery before anything is designed:

- **Intel Bridge captures** — what they already collect and resolve.
- **The decision queue + weekly-planning residue flow** (`tools/decision_queue.py`,
  `tools/weekly_planning.py`) — what already escalates, and how residue is
  currently carried.
- **The PM queue** (`tools/pm/`) — how work items already move and close.
- **Clerk packets** — what the clerk already works out before surfacing.
- **Coverage-watch exceptions** (`tools/pm/coverage_watch.py`) — what it files
  and what happens to those filings today.

Deliverable of s1: a findings note in this folder stating, for each piece, what
it already resolves, and whether the one system **absorbs** it or **connects
to** it. No parallel universe is designed before this inventory exists.

## Unknowns (honest — not assumed anywhere in this build)

- **Which existing store becomes the system's home** is a design OUTPUT of
  s1/s2, not an input to this spec. Candidates exist (the inventory names
  them); none is chosen here.
- **Resolution authority for structural or destructive fixes** is not granted
  by this spec: s2 must PROPOSE the boundary for Brian's ruling, in the same
  way the solid-runners s2 proposes its streak rule. Until he rules, the system
  resolves knowledge and internal reversible fixes only.
- **Working cadence and worker assignment** (which engine works the queue, how
  often) are s2 design outputs.
- **The residue grouping format** Brian sees is s2/s4 work; the constraint from
  his rulings is only: grouped, narrowed, context attached.

## Staging (PM queue, 2026-11-28)

Umbrella step `resolution-system` (marked done: spec filed + staging complete),
then a dependency chain, pri 50, origin brian, each unlocking only when the
previous completes:

1. `resolution-system-s1-existing-machinery-inventory` — map Intel Bridge
   captures, the decision queue + weekly-planning residue flow, the PM queue,
   clerk packets, and coverage-watch exceptions; findings note in this folder
   stating what each already resolves and whether the one system absorbs it or
   connects to it.
2. `resolution-system-s2-design` — design the one system on the s1 inventory:
   intake shape, multi-source working order, citation-encoding, carry-forward
   and aging, residue format; PROPOSED authority boundary for structural or
   destructive fixes filed for Brian's ruling (never assumed).
3. `resolution-system-s3-build-v1` — build v1 in `tools/resolution/` on the s2
   design: one intake, a working pass over the record's sources, resolutions
   encoded back with citations.
4. `resolution-system-s4-wire-producers` — wire the producers as intake
   sources: Spencer cycle unsure-fixes, restriction-audit flags, coverage-watch
   exceptions, QA failures, clerk uncertainties; each files once into the one
   system instead of parking or escalating raw.
5. `resolution-system-s5-qa` — QA checks registered: intake accepts from every
   wired producer, no item silently drops (carry-forward verified), residue
   reaches Brian grouped and narrowed only, no 95%-sure item found parked in
   the queue.

## What this build is not

- Not an escalation channel: raw lists never reach Brian from it; residue only,
  narrowed and grouped.
- Not a license to act outward: sends, buys, publishes, contacts, and deploys
  stay gated by Brian's rulings regardless of what the system resolves.
- Not a replacement for the 95% rule: sure work is fixed by whoever finds it,
  never filed here.
- Not built yet: this document is a registration. The chain above is the work.
