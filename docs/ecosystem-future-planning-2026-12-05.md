# Ecosystem future planning — discussion record (filed 2026-12-05)

Status: FUTURE PLANNING. These are OPEN items for discussion, recorded
from Brian's working session on 2026-12-05 (the agent strip-down, the
running-everything queue, the skills consolidation, and the snappy
intake build). Nothing in this document is decided or authorized;
each item names what it needs from Brian. The standing frame for all
of it (Brian, 2026-12-05): Altair must be a strong Sr VP agent who is
a daily talker, Meghan must be a strong CEO agent — the two seats are
the keepers, and everything else is judged against them.

## 1. Agent architecture

- **Specialist agents (plan later).** Spin-up-and-die profile agents
  are wanted, but the roster (which specialists exist — named so far:
  blogging, voice, social media, one Oliabo specialist for everything
  Oliabo-specific, GotBackup), each one's run cadence, and their Sonic
  capacity (spun Sonic, not Altair's chat slot) all still have to be
  figured out. Needs: a roster-and-cadence design pass with Brian.
  The names of the profiles deleted in the strip-down are kept as
  roster candidates (second brain entry 109780).
- **Spin-up/kill runner.** The SBOS-owned machinery that instantiates
  a specialist profile for a task set, collects its output into the
  second brain/queues, and kills the process. To be built as part of
  the strip-down program. Needs: its place in the build order.
- **OpenClaw thinning.** Staged path toward the CEO seat running on
  SBOS machinery: harden now, move Meghan's functions onto SBOS piece
  by piece, end at a small SBOS-native runtime for the seat. The
  direction was affirmed 2026-12-05 (the two seats are the keepers);
  the staged plan itself is to be discussed.
- **Altair Telegram adapter hang.** His gateway wiring is complete
  and verified piece by piece, but the Hermes telegram adapter stalls
  in its connection bootstrap (raw TCP and getMe succeed from the
  same box). Needs: a fork-level investigation — Brian's call on
  scheduling it.
- **Meghan second-brain wiring.** Her full Telegram work (beyond
  snappy intakes) flowing into the second brain — the open build from
  2026-12-04. To be built as shared SBOS machinery. Needs: build
  scheduling.

## 2. Reliability and capacity

- **Sonic memory lever.** Stop the idle worker Sonic when unused
  (~29 GB freed; loses the wake-queue valve). Undecided. It now
  directly taxes snappy planning latency — a worker plan call timed
  out at 300s on 2026-12-05 and the designed fallback covered it.
  Needs: Brian's call on the lever.
- **OpenClaw control UI.** Admin/recovery surface flagged in the
  surface reduction: allowInsecureAuth and dangerouslyDisableDeviceAuth
  are ON, and the gateway itself warns about it. Needs: Brian's
  separate call — harden, restrict, or remove.
- **Altair state.db bloat.** His live state database is 17 GB, the
  largest single file in either agent tree. Needs: a hygiene approach
  that does not touch live operation.

## 3. Strip-down remainders (from the 2026-12-05 digs)

- **Running-everything queue.** Items 2 and 4–18 still to rule on one
  at a time: the huddle executor service (next), the A2A mesh, the
  Mavity fleet, Altair's enabled huddle/roster cron jobs, the browser
  fleet's re-form as queue work, agent_wake's conversion, and the
  unknowns — including an unidentified live Ollama embed caller and
  the altair-model-guard failing every minute. Items 1 (v4pro) and 3
  (retired-roster gateways) are closed.
- **Dead-code register remainders.** A5–A11 (dead entries inside
  live areas); B-class keep-one calls (the four deck-name profiles
  have no documented winner); D-class unknowns; 8 orphaned oliabo
  config backups in the profiles root; and the dead leftovers
  altair_heartbeat_v4pro.py, the automate engine's v4pro rules, and
  the agents-workspace v4pro_state_checker.py copy. Needs: rulings
  as the queue reaches them.

## 4. Skills and lanes

- **Held bannered-skills group.** ~41 skills whose DeepSeek material
  was bannered during the consolidation; the skills themselves
  include live ones. Needs: Brian's separate call on the group.
- **Salvaged skills review.** 446 SKILL.md salvaged from the deleted
  profiles, parked non-discoverably at
  agent-skills/loose/salvaged-2026-12-05/ — ~8 clearly Brian-specific.
  Needs: a keep/retire pass over the set.
- **Cloud lanes in skills.** Groq appears as a working lane in 15
  skills and b.ai in 5 (flagged, untouched). The Groq key on file
  returned 401 on 2026-12-04. Needs: a fresh Groq key from Brian's
  account if that lane is to work, and a call on the lanes' status.

## 5. Snappy follow-ups

- **Ack wording.** The coded snappy ack is literally "Ready."
  (Brian's shipped design), while the snappy skill bans standalone
  filler. Needs: Brian's word — it is a one-line change if he wants
  it reworded.
- **RoadChat on the road.** Add port 8012 to the travel laptop's
  link_up tunnel set, next to 8011 (laptop-side config, one line).
  Needs: the edit on the laptop, next time it is in hand.
- **Snappy monitoring.** Review the first day's snappy_intakes rows
  for any cron turn that got planner-dispatched unintentionally (the
  hook skips display-kind turns, but not every cron path was
  individually verified). Needs: a first-day review pass.

## 6. From the deleted profiles — items to discuss in planning

The extract-then-delete pass over the A-class dead profiles
(2026-12-05; second-brain entries 109765–109781) recovered intel
that raises its own discussion items. All open; nothing decided.

- **The four warm Edina leads** (from oliabo-lead, SB 109767) —
  recovered, never contacted. To discuss: their place in the January
  Oliabo/Edina planning.
- **DealsDesk intel** (SB 109765) — the flip/AI-score formulas and a
  T4 pricing discrepancy. To discuss: whether the discrepancy changes
  DealsDesk pricing practice.
- **real-estate-lead's scoreboard** (SB 109770) — 225 buyers
  identified Sep 1, zero ever contacted. To discuss: whether real
  estate is a line to plan (its name sits on the spin-up candidate
  list) or closed history.
- **monetizationmgr's goal structure** (SB 109776) — Brian's recorded
  $5K/$300K structure. To discuss: whether it still stands in current
  planning.
- **oliabo-lead's deliverability diagnosis** (SB 109766) — an input
  to discuss in email-system planning.
- **The extraction bundles** (on alpha at ~/extraction-2026-12-05/
  and in the report folder beside the Muse-side extraction report) —
  the preserved residue of the deleted profiles, including Vera's
  huddle-loop-noise memory (bundled, deliberately not promoted —
  SB 109769). To discuss: retention of the bundles, and whether a
  deeper pass over the sampled material is ever wanted — 1.66M
  messages and 25,531 session transcripts were sampled, not
  exhaustively transcribed; memory files were extracted in full.
- **Candidate names** — the deleted-profile names kept as spin-up
  roster candidates (SB 109780) are covered in section 1 (agent
  architecture); noted here as the cross-reference, not duplicated.
