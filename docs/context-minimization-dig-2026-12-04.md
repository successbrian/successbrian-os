# Deep dig 2 — minimizing context needs + supporting the models (2026-12-04)

Continuation of docs/cron-engines-deep-dig-2026-12-04.md. Brian's asks:
(1) "look at all ways we can minimize context needs; and provide better
coding or other support for the models" → (2) his ruling the same
evening: "instead of sonic working so hard and chewing a lot of stuff,
i'd prefer it hand morpheus and penny a task list."

## Part 1 — Every context-minimization lever found

### Measured floors for one framework agent turn (Meghan/OpenClaw)
| Configuration | Prompt floor | Source |
|---|---|---|
| Full isolated cron turn | ~22–25k tokens | trajectory e5862a10: system 49,076 chars + 32 tool schemas 38,451 chars + job msg |
| + lightContext | 16,721 tokens | live Penny slot reading, test job 2026-12-04 |
| + minimal tool profile (chores agent test) | NOT CAPTURED — the test agent was pruned before its trajectory was read; the run also first failed on delivery-channel config. Recorded as not measured, not estimated. | — |
| SBOS-native queue task | a few hundred tokens | morpheus_queue / penny_queue job shapes on record (515 + 1,046 done) |

Hermes/Altair: fresh cron session first call in=21,601–21,710 tokens
(2026-10-25 measurement). His injected files: SOUL.md 25,896 chars
(~7k tokens) rides every run; MEMORY.md 2,069; USER.md 406. Hermes
compression exists (threshold_tokens 26000, micro_compact on,
protect_last_n 6) but the threshold sits ABOVE the starting size, so
cron sessions start fat; auxiliary compression is itself done by Sonic.

### The levers, by layer
**Framework config (OpenClaw)**
1. lightContext per cron job (measured above).
2. Per-agent tool profiles: agents.list[].tools.profile =
   minimal|coding|messaging|full, plus allow/deny lists, plus
   byProvider overrides (schema-verified). A chores agent is a config
   feature; the test agent was created, tested, and deleted cleanly
   (agents.list back to main only).
3. bootstrapMaxChars / bootstrapTotalMaxChars caps for full-mode jobs.
4. contextPruning (agents.defaults) — prunes stale tool results in
   long sessions; has its own tool allow/deny.
5. Tool-result size discipline — single tool outputs of ~13k tokens
   are on record blowing sessions (2026-10-25); cap what tools return
   (digests, not dumps).
6. Compaction settings — reserveTokensFloor still default 20k;
   compaction timeout now 900s (2026-12-04). Reserve is a real slice
   of every window budget on small contexts.

**Framework config (Hermes)**
7. enabled_toolsets per job — 17 of Altair's 21 agent jobs are
   unrestricted today; the field exists and 4 jobs already use it.
8. Skills diet — 14 of 21 agent jobs load skills; his skills tree is
   136 MB on disk and loaded skill text rides prompts.
9. SOUL.md diet or per-job variants — 25,896 chars is the single
   biggest standing injection in his profile.
10. Compression threshold below the starting size, and auxiliary
    compression delegated OFF Sonic (it is a configurable provider —
    Morpheus can compress for the fleet instead of Sonic chewing it).

**Job/prompt design**
11. Stable prefix first, volatile content last — llama.cpp prompt
    cache (cache-reuse already 256; cache_n hits observed) only pays
    when the shared prefix is byte-stable and first.
12. Evidence slices, not haystacks — code fetches and shapes the exact
    rows/files the decision needs (SQL with LIMIT and named columns;
    file excerpts, not files).
13. State in tables, not in sessions — Brian's standing rule (dated
    second-brain entries, not long sessions/.md files). Short sessions
    are a consequence, not a goal.
14. Output budgets — max_tokens per job + format instructions
    ("answer in N lines", strict schema) shrink both decode time and
    the NEXT turn's input.
15. budget_prompt() already exists in sbos_common (Brian's KV tiers:
    chat 96K, automated 16K standard / 32K deep) — framework callers
    mostly don't pass through it; queue callers do.

**Engine layer**
16. Honest contextWindow declarations per provider model drive the
    precheck/compaction math — declare what the engine actually runs.
17. KV cache types: q8_0 K/V today; V at q4_0 is the documented
    next halving if windows grow.
18. Slot/cache stickiness for repeated identical prefixes (see 11).

## Part 2 — Better coding/support so small models succeed

What exists in the ecosystem already:
- Engine queues with claim protocol (sbos_common.engine_job_enqueue),
  creator scope enforced in code (Sonic creates only Morpheus/Penny
  jobs; overflow passes UP only) — Brian's 2026-11-08 rulings, coded.
- The deliberation flow (Brian, 2026-11-12): Penny/Morpheus sweep
  low-thinking first + FLAG; planning model triages with stated
  reasons; deep passes only where flagged; disagreements file as
  CONTESTED. Encoded in the thinking-tiers dig + capture #1515.
- The checker pattern (docs/checker-pattern.md): deterministic code
  probes and writes raw values; models read results, never raw
  systems. "A stale value beats a false one."
- Packet heads by Morpheus (2026-10-26): prompts constrained to
  restating the packet's own facts; spot-checks faithful.
- **Strict JSON-schema output VERIFIED live on Morpheus**
  (2026-12-04): response_format json_schema strict returned exactly
  {"name":"Jane Doe","age":34,"city":"Chaska","tickets":2} for an
  extraction prompt. Code can guarantee parseable small-model output
  instead of hoping for it.

Support patterns to build/use (proposals):
S1. **Prefetch briefs** — deterministic code assembles one compact
    evidence pack per task (the model never browses, lists, or dumps).
S2. **Schema-first tasks** — every queue task carries its output
    schema; the runner requests strict schema output; invalid output
    is a failed task, not a conversation.
S3. **Validator + repair loop** — code checks output against schema
    and ground facts (counts, sums, IDs exist); on failure, ONE repair
    retry with the error attached; then escalate up the ladder.
S4. **Code does arithmetic and enumeration; models do judgment** —
    counts, totals, dedupe, sorting, diffing in code; the model sees
    the summary and decides.
S5. **Purpose-built digest tools** — where a model does need a tool,
    one fat tool returning a 300-token brief beats exec+psql raw dumps.
S6. **Golden-task gates** — before a job moves down a tier, run its
    last N real inputs through the smaller engine and diff against
    the recorded results (the ecosystem QA pattern applied to routing).
S7. **Few-shot anchors** — 1–2 worked examples inside the task prompt
    for format-sensitive jobs; costs ~200 tokens, saves repair loops.
S8. **Escalation as data** — a task the small engine flags low-
    confidence returns with its evidence pack attached, so the up-tier
    pass starts from the pack, not from zero.

## Part 3 — Brian's task-list ruling, as the architecture

Sonic plans; Morpheus and Penny execute; Sonic does not chew.

- A scheduled planner pass (per job family, or hourly) has Sonic do
  ONE bounded pass: read state, emit a task list into morpheus_queue /
  penny_queue via engine_job_enqueue (creator scope already enforces
  Sonic → Morpheus/Penny only). Sonic's cost becomes the list, not
  the work.
- Tasks are small (Part 1, last row), schema-first (S2), prefetch-
  briefed (S1), validated on return (S3).
- Results land in tables; triage follows the deliberation flow —
  flags and low-confidence items rise to Sonic/Altair/Meghan in their
  normal sessions; the bulk never touches Sonic at all.
- Cron conversion order (from dig 1's classification): forwarders and
  scouts first (agentmail-vault-forward, bus-report-forwarder,
  ram-price-check, a2000-daily-hunt, govdeals + people scouts), then
  checks and refreshes; judgment-in-conversation stays in the
  frameworks (Meghan's Telegram, Altair's chat).
- The unified cron registry (built 2026-12-04) is the dispatcher's
  source of truth: which jobs are task-list jobs, which engine, which
  schema, last result.

## Open items / not verified
- Minimal-profile prompt floor: not captured (see table).
- Altair per-job model honoring by the Hermes framework scheduler:
  still a one-job test, not yet run.
- Whether Meghan's heartbeat survives as a task list (its steps are
  DB-mechanical; the CEO judgment residue stays with her) — a design
  question for the pilot family pick.

— Spencer, 2026-12-04. Companion to docs/cron-engines-deep-dig-2026-12-04.md.

## Addendum — context routing rule (Brian, 2026-12-04 22:15 CST)

"things that need 65K context run on sonic — we keep lower context
things on penny and morpheus."

Routing is by context need. In the task-list architecture the planner
sizes each task when it writes the list, and the size picks the
engine: 65K-class tasks run on Sonic (98,304 window); lower-context
tasks stay on Penny/Morpheus (32,768 windows). Sonic's own lane in
the list is reserved for the 65K class — everything else is written
for the small engines. Companion to the 2026-11-08 KV tiers (chat
96K; automated 16K standard / 32K deep).
