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
  to be done from alpha, by hand, all night.

The foreman converts gamma from a rented engine into a resident
worker that can be handed OUTCOMES.

## 2. Form: a resident agent on gamma - FRAMEWORK OPEN

DECISION POINT (Brian, 2026-12-03 20:16 CST - he asked whether it
needs to be OpenClaw rather than Hermes; Spencer's first draft
baked OpenClaw in, and that was Spencer's lean, not Brian's rule):

- For OpenClaw: gamma's existing establishment is OpenClaw - the
  bus machinery lives inside the lead OpenClaw agent's workspace,
  the gamma-local agents the foreman must work beside are OpenClaw
  agents, and the node regime there is OpenClaw-shaped.
- For Hermes: Brian's daily-driver agents (Altair, Lyra) and his
  fixer agent are Hermes; his serious agent use migrated toward
  Hermes from April 2026. If the foreman is to be chatted with and
  trusted like Altair, Hermes is where Brian's trust already sits.
- What does NOT decide it: interop. The commons (Telegram, the
  bus, the shared brain) are framework-neutral - a Hermes foreman
  can talk to OpenClaw agents exactly as well as an OpenClaw one.
  Colocation is a convenience, not a requirement.

Everything else in this design - the Sonic mind, the Telegram
door, the work orders, the scoped role - is framework-agnostic and
stands under either choice. Brian rules; the design records it.

Whichever framework: the foreman is provisioned as a new agent
instance on gamma, alongside the existing establishment, and runs
under the discipline Brian set 2026-11-14: gamma agents do not
spawn private chat sessions as memory; they write facts to the
common shared brain.

## 3. The two-tier mind

- **Working mind: a local Sonic instance ON gamma** (additional
  instance; alpha's Sonic is untouched and keeps the chat lane).
  Sonic (Qwen3.6-35B-A3B, 29 GB weights) is fast per token — its
  MoE wakes ~3B parameters per token — so the foreman can plan,
  converse, and do working steps without queueing behind Einstein
  and without strangling him.
- **Judge: Einstein (REAP 150B) via the existing reap lane.** The
  foreman submits judgment steps as reap_infer events and reads
  verdicts from the outbox, exactly as alpha's producers do today.
  Escalation rule of thumb: Sonic works, Einstein judges — the same
  split the alpha side uses.
- Memory budget: Einstein is budgeted 48 GB of gamma's 125 GB;
  Sonic's weights are 29 GB mmap'd. They fit together; CPU is the
  shared constraint, and Sonic's light per-token cost is why this
  pairing works.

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
