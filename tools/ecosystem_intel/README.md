# ecosystem_intel — stop re-deriving the world

Brian's law: no agent should spend precious time figuring out the same thing
over and over. Learn once, record here, serve cheaply forever.

## The three kinds

- **facts** — stable truths: IPs, API shapes, ports, credential locations.
- **howtos** — procedures that worked: deploy a bridge, push a repo, edit nginx.
- **gotchas** — traps that bit someone, with the fix.

## For agents (before discovery work)

```python
from intel import get_digest, find
digest = get_digest('brian')              # everything
digest = get_digest('brian', 'network')   # one category
hits = find('brian', 'nginx')             # keyword search
```

```bash
python3 intel.py --tenant brian --digest --category network
python3 intel.py --tenant brian --find "webhook"
```

## Recording (when you learn something hard-won)

```python
from intel import record_fact, record_howto, record_gotcha
record_fact('brian', 'x.api_auth', 'Bearer token', 'x', source='docs')
record_howto('brian', 'do the thing', 'summary', 'step 1\nstep 2')
record_gotcha('brian', 'the trap', 'why it bites', 'the fix')
```

Rule of thumb: if you spent >10 minutes discovering it and another agent
will need it, record it. Facts get `verified` confidence by default; mark
`unverified` when it's a guess.

## Multi-tenant

Same schema + code for every successbrian-os user; data isolated per
`tenant_id`. Sibling to `business_core` (which holds the BUSINESS); this
holds the ECOSYSTEM (how the machines and integrations work).

## Social Intelligence & Engagement System

Brian ruled on 2026-10-31 that a social-media-wide intelligence
engagement system belongs in SuccessBrian OS core. It lives here:

- `social_engagement_intel.py` — the umbrella registry: platform
  coverage, shared objects, workflow, rules, consumers, and the
  next build for every platform.
- `linkedin_intel.py` — the first completed platform module
  (category `linkedin-intel`).
- Umbrella facts seed under category `social-intel`.

CampaignsDesk consumes this system; it does not own it. A listed
platform is not automatically a built platform module — its status
says whether intelligence is active, pending, reported, or unknown.
Platform evidence never transfers to another platform without a
platform-specific check, and no registration here authorizes an
outward social action.

## Voice Tracker — SBOS core

Brian ruled on 2026-11-28 that the voice tracker belongs in
SuccessBrian OS core — every SBOS user needs this feature. It
lives here:

- `voice_tracker.py` — versioned voice traits per (tenant,
  business, band), one active version, in
  `successbrian_os.voice_profiles`. `voice` prints an
  injectable block for drafting steps.
- Provenance is mandatory: traits come only from the operator's
  documented words, `set` refuses without a `--source`, and
  unknown stays UNKNOWN — traits are never invented.
- Positions layer (2026-11-28): `successbrian_os.voice_positions`
  holds the operator's beliefs/arguments, each carried by a
  verbatim quote + source. `position-add` refuses without
  `--quote` or `--source`. Tenant brian's first position is
  seeded (2026-11-28 heart/support distinction).
- Brian's v2 (2026-11-28): base profile at v2 (plain-names +
  measuring-words traits added), with bands `public-social`,
  `one-to-one`, and `blog` seeded at v1 from his record.

Desks consume the tracker; CampaignsDesk is a consumer, not the
owner. Its `brand_voice.py` prototype stays as the
consumer-side record — Brian's core v1 migrated from its
from-record 2026-10-27 seed. This is voice as positions, style,
and language, distinct from the audio voice clone.

## Agent Knowledge Gateway — agents know or can learn everything

Brian's ruling (2026-10-31): "I want my agents to know or be able
to learn everything." The one door is `agent_knowledge.py`:

- `--ask "<question>"` — one search across nine stores: the
  second brain (active entries), Brian's decisions, Brian's
  learnings, this intel collection, the Atlas graph, Intel
  Bridge captures, AnythingLLM workspaces/documents, the ONE
  companies table, and the project/QA record.
- `--briefing "<topic>"` — everything on one topic, assembled
  for an agent to load before working (rehydration).
- `--stores` — the map of every store, with live counts.

Write-back keeps the verification gates: unverified findings go
to the Intel Bridge, verified working knowledge lands here in
ecosystem_intel, and durable verified knowledge goes to the
second brain through its owning writer. Credential values are
not knowledge and are never served by the gateway.
