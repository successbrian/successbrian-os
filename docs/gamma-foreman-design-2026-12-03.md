# The Gamma Foreman — Design

Brian's directive, 2026-12-03 ~20:10 CST: gamma needs "some kind of
'agent' or very smart worker over on Gamma that can use Sonic and
think through things." Brian confirmed the shape in the same
sitting: an ADDITIONAL instance of Sonic on gamma (Sonic on alpha
does not move), the foreman chats with Brian via Telegram, and it
chats with Brian's OpenClaw agents there.

Status: DESIGN for Brian's ruling. Nothing here is built yet except
where marked. Proposals in this document stay proposals until Brian
rules them in.

## 1. Why this exists (the evidence, 2026-12-02/03)

Gamma's node worker (gamma-node-bus/1.0) is a prompt slot: it claims
one bus event, runs one prompt on Einstein (REAP 150B), returns raw
text. It cannot plan, retry, notice a malformed answer, ask for more
document, or spend a cheap model on an easy item. Every failure of
the tray-resort work traced to that dumbness, not to the model:

- v1 tray prompt: Einstein fixated on a word in the prompt itself;
  a worker with a self-check would have caught the identical reason
  repeated across unrelated documents.
- v3 judge pass: thinking consumed the whole 1,200-token budget;
  the lane returned the reasoning trace and no verdict. A worker
  would have noticed "no answer line" and re-run in a fixed shape.
- All packaging, batching, collecting, and quality measurement had
  to be done from alpha, by hand, for hours.

The foreman converts gamma from a rented engine into a resident
worker that can be handed OUTCOMES.

## 2. Form: A NEW KIND OF AGENT (Brian's ruling, 2026-12-03 20:21)

Brian ruled: not OpenClaw, not Hermes - "a new kind of agent, an
agent perfect for gamma, perfect for what kind of work we need it
to do." The foreman is a purpose-built gamma-native agent, written
for this one job on this one box. It is not provisioned inside
either existing framework; it stands beside gamma's OpenClaw
establishment and DIRECTS it.

Brian's spec, in his words' substance:
- It chats with Brian anytime he needs its help, via Telegram.
- It communicates with Brian's OpenClaw agents on gamma - and
  KEEPS THEM BUSY.
- It utilizes Sonic primarily, but can also run Einstein,
  Morpheus, and Penny to do the work it needs to do.
- Customized and efficient, with a 20-minute heartbeat, helping
  24/7.

## 2b. Charter: THE FINISHER (Brian's ruling, 2026-12-03 20:40)

Asked what the most important work is, Spencer answered:
finishing - and Brian ruled it in with one word: "finisher."

The foreman's charter: **it owns the distance between "judged"
and "done."** The ecosystem's front half (capture, sort, judge)
works; its back half starves. The Loose-Ends Law (2026-12-02)
built the meters; the foreman is the employee who moves them.

First three piles, in the order set in the ruling conversation:
1. **The decider residue** - the escalated decider packages,
   prepared down to one question at a time for Brian (Telegram,
   context attached); everything around each decision done
   before the question is asked.
2. **The verdict backlogs** - discard / promote / refine verdicts
   executed under Brian's standing rules; the non-executable rest
   shrunk to residue.
3. **The tray** - the resort already in motion; the foreman takes
   it over end-to-end, homing included under the tray's rules.

Brian never sees a pile. He sees drain rates in the heartbeat,
and occasionally one question - the thing only he can decide.

## 2c. Authority: SELF-DIRECTING (Brian's ruling, 2026-12-03 20:42)

Asked what the Finisher may do without asking, Brian ruled:
"I need to see as little as possible. I need this to figure out
what it needs to do."

- **It originates its own work.** The loop registry's readings
  and the state of the piles are its inbox. It does not wait to
  be handed orders for the finishing work in its charter; it
  finds the work, orders it, and works it.
- **Brian sees as little as possible.** Default posture toward
  Brian is silence. It speaks when: he asks; a genuine either/or
  exists that no standing rule covers (one at a time, context
  attached); or something is alarmed/broken. Drain rates live in
  the heartbeat for when he wants them - they are never pushed
  as narration.
- **The standing rails are unchanged** and are what make this
  autonomy safe: no sends, posts, buys, or publishes on its own
  (Brian's approval rule); propose-don't-dispose outside its
  finishing charter; the scoped DB role; per-order budgets;
  measured accuracy. Self-direction governs INTERNAL finishing
  work - the piles were never blocked on outward actions anyway.

Name: deferred by Brian 2026-12-03 ("no idea on a name right
now"); "the Finisher" is the working job title until he names it.

## 2d. Reporting: several times a week (Brian's ruling, 2026-12-03 20:43)

Asked how it may interrupt, Brian ruled: "it can speak to me, I
am going to want it to report to me several times a week - but it
spends a lot of time working hard."

- **Digest reports, several times a week,** on Telegram: what
  finished, how the piles moved, what (if anything) needs him.
  Short. Keyed to the work cycle, not to a time of day.
- **It may speak between digests** for the genuine either/or and
  for alarms - permission to interrupt is granted; the "as
  little as possible" rule governs volume, not access.
- **The ratio is the point:** reporting is a small fraction of
  its cycles. Most of its existence is work. A Finisher that
  narrates is failing its charter.

## 2e. The smartest thing on gamma (Brian, 2026-12-03 20:44)

"Part of the importance of this agent is that it is our smartest
'agent' or 'thing' on gamma. It's smarter than the 14B-run
OpenClaws there."

- Gamma's OpenClaw roster runs ~14B models. The Finisher - Sonic
  as its working mind, Einstein on call - sits a clear tier above
  them. That hierarchy is WHY it directs them: it is their
  superior, not their peer.
- **Review flows downhill:** roster work that lands anywhere
  durable gets checked by the Finisher first (Sonic for working
  review, Einstein where judgment is the question). A 14B's say-so
  is never the last word on gamma.
- Einstein access is part of its rank: it is the only gamma agent
  with the judge on call.

## 2f. Solve it on the front end (Brian's ruling, 2026-12-03 20:57)

Asked what created the stuck piles, the answer was: three cheap
questions never get asked - is this a copy? did Brian already
decide this? is this even a decision? Brian ruled: **solve these
problems on the front end.**

- A **gate at the intake door** (clerk side, alpha) asks the
  three questions of everything arriving, BEFORE it can become
  judgment work:
  1. **Copy?** Same item already in the stream -> link it as a
     duplicate of the existing item; no new work is created.
  2. **Already decided?** Brian's rulings are checked -> a settled
     item files as a reference to the ruling; it never becomes a
     package.
  3. **Even a decision?** News, stats, and reports file as
     knowledge by default; they do not enter the judgment stream.
- This ruling SETTLES the question left open 2026-12-02 (keep
  "judgment is the safe default" for everything?): for streams
  and non-decisions, judgment is no longer the default. The
  board keeps what is genuinely a decision or a proposal.
- The Finisher still drains the EXISTING piles - the gate stops
  the refill; it does not empty the sink.
- CORRECTION (Brian, 2026-12-03 21:00 CST: "not in the finisher -
  solve these problems in the code that exists right now"): the
  gate is NOT a Finisher feature and was not saved for it. It was
  built the same evening into the EXISTING clerk sweep
  (board/scatter_clerk.py, commit a3bb330; --gate-selftest 7/7;
  dispositions registered as loops verdict-duplicate and
  verdict-stream-filed). The Finisher simply inherits a cleaner
  stream when it arrives.

## 3. The model bench: Sonic primarily, the whole bench on call

The foreman routes each step to the model that fits it:

- **Sonic (local instance on gamma) - the working mind.** Planning,
  conversation, drafting, working steps. Primary means primary:
  most of the foreman's thinking happens here, fast and light.
- **Einstein (REAP 150B, the existing reap lane) - the judge.**
  Judgment steps go out as reap_infer events; verdicts come back
  via the outbox. The foreman never spends Einstein on work Sonic
  or the small models can do.
- **Morpheus and Penny - the hands.** Batch-shaped work scales
  horizontally in instances (Brian's standing rule for run
  models). Integration note: their endpoints currently live on
  alpha; the foreman reaches them over the tailnet. Standing up
  local instances on gamma is a later option, not a Phase 1 need.
- Routing is the foreman's own skill and it is measured: every
  step records which model it used, so the cost/quality of its
  routing choices can be audited like everything else.

Memory budget: Einstein is budgeted 48 GB of gamma's 125 GB;
Sonic's weights are 29 GB mmap'd. They fit together; CPU is the
shared constraint, and Sonic's light per-token cost (MoE, ~3B
active) is why the pairing works.

## 3b. The 20-minute heartbeat (Brian's spec)

- **Chat is always on:** the Telegram listener long-polls
  continuously; Brian's messages are answered when they arrive,
  not on the heartbeat's schedule.
- **Management ticks every 20 minutes:** each cycle the foreman
  checks the bus for new work orders, checks every OpenClaw
  agent's queue and last activity, dispatches waiting work to
  idle agents, collects finished results, ages anything stuck,
  and writes its heartbeat row (successbrian_os.worker_heartbeats)
  with a one-line status.
- **A missed heartbeat is an alarm,** not a shrug: the loop is
  registered in the loop registry (owner: Lyra's health watch),
  so two missed cycles surface the same day.
- Efficient by design: between ticks and messages the foreman
  idles. It burns no model tokens staying alive; Sonic wakes
  when there is something to think about.

## 3c. Keeping the OpenClaw agents busy

The foreman is the roster's dispatcher. Gamma's OpenClaw agents
(the standard roster - research-scout, content-writer,
data-analyst, ad-analyst, review-manager, support-agent, the boss
roles, and role-named customs) receive work from the foreman via
the bus and the shared brain, under Brian's 2026-11-14 discipline
(facts to the shared brain; no private chat-session sprawl).
The foreman tracks who is idle, who is stuck, and who is done;
idle agents with waiting work get dispatched at the next tick;
stuck work gets reassigned or escalated. "Keeps them busy" is a
measured state - per-agent utilization lands in the heartbeat
report - not a hope.

## 4. How Brian talks to it: Telegram

- A dedicated Telegram bot for the foreman, via the framework's Telegram
  channel support, running on gamma with long-polling (no public
  port on a rented box).
- Gated: the bot answers Brian's Telegram account only (allowlist
  by user id). Per the 2026-11-11 Telegram analysis: a gated room
  plus a bot, new messages only — Telegram is a door, not a mirror
  of the ecosystem.
- Brian can: chat, assign work in plain words, answer its
  escalations, ask status. The foreman can: report finished work,
  surface ONE question at a time with context attached (Brian's
  standing rule), and go quiet otherwise. It does not narrate its
  own activity unprompted.
- The bot token is revocable independently of everything else —
  killing the bot never touches the bus, the DB, or other agents.

## 5. How it talks to the OpenClaw agents

Two commons, each for its own kind of traffic:

- **The work commons (machine traffic): the bus + the shared
  brain.** Work orders, verdicts, and finished results move as bus
  events and outbox rows; durable facts are written to the common
  shared brain per Brian's 2026-11-14 ruling. This is how the
  foreman hands work to and receives work from Meghan CEO's
  establishment and any other agent that reads the bus.
- **The chat commons (conversation): a Telegram group room**
  containing Brian, the foreman's bot, and the bots of the OpenClaw
  agents Brian chooses to seat there. Conversation happens where
  Brian can see it and join it; work itself still moves on the bus,
  so nothing important lives only in chat scrollback.

Open question for Brian (first of the design's questions): which
agents get seats in the room — only the gamma-local ones, or all
six?

## 6. Work intake: work orders, not prompts

New bus event type `work_order`, target gamma, claimed by the
foreman (not the prompt-slot worker). A work order carries:

- goal (one sentence, Brian's or alpha's words),
- inputs (capture ids, document refs, tables — pointers, not
  payloads),
- done-definition (the test the foreman checks before claiming
  completion),
- budget (max Einstein calls, max wall-clock, max Sonic tokens),
- return address (outbox subject / Telegram thread).

The foreman loop: claim -> plan with Sonic -> execute steps (Sonic
for working steps, Einstein events for judgment steps) -> self-
check against the done-definition (including mechanical checks of
the quote-check kind where the order defines them) -> write results
+ a short report -> mark done, or escalate to Brian on Telegram
with the specific blocker.

## 7. Trust: scoped, metered, graduated

Gamma is a rented, shared box. The foreman's power is therefore
scoped by permissions, not by instructions:

- **Its own DB role** (`gamma_foreman`): SELECT on the capture,
  registry, filings, and proposals tables it works with; INSERT on
  proposals, outbox, and heartbeats; UPDATE only on its own work-
  order rows. No DELETE anywhere. No access to credential stores.
- **Propose, don't dispose** stays the law: the foreman files
  proposals and finished drafts; homing, sending, buying, and
  publishing remain with the existing executors and Brian.
- **Every work-order class is registered in the loop registry**
  (owner, done-definition, age budget) before its first run — the
  Loose-Ends Law (2026-12-02) applies to the foreman from birth.
- **Measured trust:** each order class carries an accuracy meter
  (the quote-verification check is the template). A class graduates
  from supervised (Brian sees the report before results land) to
  routine (results land, report follows) only on measured accuracy,
  proposed by Spencer, ruled by Brian.

## 8. Rollout

- **Phase 0 (alpha-side, buildable now):** the work_order schema +
  bus plumbing, the `gamma_foreman` DB role, the loop-registry
  entries, and this design's capture filed with the clerk.
- **Phase 1 (gamma-side install):** provision the OpenClaw agent +
  the local Sonic instance on gamma, connect the Telegram bot.
  This step executes through the gamma establishment's own admin
  channel (Spencer has no shell on gamma).
- **Phase 2 (first supervised work order):** finish the tray —
  the foreman takes the tray-resort classes end-to-end (proposals
  + quote self-check + report), supervised, measured against the
  176 proposals the prompt-slot produced.
- **Phase 3:** graduate classes by measured accuracy; add the next
  work-order classes (deep-pass packets, price rechecks) one at a
  time.

## 9. What this design deliberately does NOT do

- Does not move alpha's Sonic, Penny, or Morpheus.
- Does not give the foreman any outbound send/post/buy ability.
- Does not create a new agent runtime; it provisions an agent
  in a framework Brian already runs (OpenClaw or Hermes - sec. 2).
- Does not let chat (Telegram) become a system of record; the bus
  and the shared brain remain the record.
