# Deep dig — getting cron work onto Morpheus/Penny (2026-12-04)

Brian's order: "we need to get these on morpheus if possible (if morpheus
can handle them) or even penny if penny can handle them" → then "dig deep
into this and find many ways to improve this."

Method per Brian's definition: review what exists and is documented
(live alpha measurements + ecosystem record), review discrepancies,
external look, then suggestions. Nothing below is a plan until Brian
rules on it.

## What exists — measured facts

### The framework tax (why the pilot failed)
- An isolated OpenClaw cron turn starts at ~22–25k tokens before the
  job's own work. Measured from the failed Penny run's trajectory
  (session e5862a10): system prompt 49,076 chars, 32 tool schemas
  38,451 chars (~9.6k tokens), job message 685 chars.
- Hermes has the same disease: a fresh Hermes cron session's first API
  call measured in=21,601–21,710 tokens (2026-10-25 record), and single
  tool outputs added ~13k tokens each in observed failures.
- Morpheus (:11437, Qwen2.5-14B Q6, 6 slots) and Penny (:11438,
  Qwen2.5-7B Q6, 4 slots) run -c 32768. The precheck rejects the full
  prompt; pilot job agentmail-vault-forward → penny died in 7s with
  context_overflow (2026-12-04 15:25 CST). Pins were cleared back to
  Sonic the same pass.
- lightContext TEST (live, 2026-12-04 ~21:35 CST): a test job with
  --light-context on Penny passed the precheck and processed a
  **16,721-token** prompt (Penny slot reading). Light context empties
  the workspace bootstrap (OpenClaw docs: "lightweight bootstrap mode
  for jobs that do not need workspace bootstrap file injection"), so
  the remaining floor is core system prompt + tool schemas. It still
  took 5+ minutes of prompt processing under load. Test job deleted
  after the measurement.

### Engine capability and speed
- Morpheus tool-calling WORKS natively (live test: correct tool_calls
  response with correct arguments). Penny not tool-tested; 7B tool
  reliability is the known weak point, not context alone.
- Speeds under current load: Morpheus prompt processing 23.2 tok/s
  (43 ms/token, timings block of the tool-call test); decode ~1 tok/s
  in that loaded window; a clean small call took 37s; Penny small call
  23s. Alpha load ~35, RAM 89/90 GB. Morpheus process ~461% CPU, Penny
  ~282% — they are already busy with SBOS queue work (morpheus_queue
  515 done / penny_queue 1,046 done on record).
- Current engine flags: Morpheus -c 32768, --parallel 6, threads 6,
  threads-batch 12, batch 2048, KV q8_0/q8_0, flash-attn on,
  cache-reuse 256. ubatch is NOT set (default 512).

### The scheduling surface
- One registry (built today): 667 jobs; 145 active subdaily (117 of
  them alpha-crontab), 109 daily, 48 weekly. Meghan: 18 OpenClaw jobs,
  most in chronic error (several at 99+ consecutive failures,
  vault-watcher among them). Altair: 42 active Hermes jobs — 21
  script-only (no model at all), 21 agent jobs; 17 of the 21 agent
  jobs carry NO enabled_toolsets restriction (full tool catalog every
  run) and 14 load skills.
- Sonic saturation is documented since the 2026-11-08 efficiency audit
  (capture #990): slots saturated 44.8% of samples, contention is
  DIRECT callers, not queue backlog. Its ranked fixes (route via
  queue, prefill discipline, right-size KV, schedule into idle windows,
  coalesce duplicates, push extraction down-tier) are still the open
  list. Brian's KV ruling (2026-11-08): chat 96K, automated tasks
  16–32K by need — enforced as budgets, not physically split.

## Discrepancies found
1. Spencer's earlier claim "Altair's jobs can't be repointed without
   ticker code" was wrong in mechanism: cron_ticker.py is a loop over
   Hermes' own cron.scheduler.tick, and jobs.json carries per-job
   model/provider fields. The framework scheduler likely honors them;
   needs a one-job test to confirm, not a code build.
2. The 20k compaction-reserve explanation for the precheck does not
   fit the light-context result (16.7k prompt ran on a 32k window);
   the precheck tracks the assembled prompt estimate, not prompt +
   reserve. The full-prompt failure stands either way.
3. Penny /props reports 4 slots though its launch line shows no
   --parallel flag (build default). Noted, not chased.

## External look
- OpenClaw's own docs bless the two biggest levers: --light-context
  for "scheduled chores," and --command payloads — "deterministic
  shell-style jobs that run inside OpenClaw cron without starting an
  isolated agent/model run" (docs/cli/cron.md).
- llama.cpp tuning consensus: prompt processing scales strongly with
  ubatch size (a measured MoE sweep: 512→2048 ubatch = 345→836 tok/s
  prefill); threads = physical cores; KV q8_0 halves cache memory at
  near-identical quality; flash-attn speeds long-context prefill
  1.3–2×; prompt-cache reuse (--cache-prompt / --cache-reuse /
  --cache-ram) can collapse repeated-prefix cost (one documented case:
  125s → 0.35s on a repeated prompt).

## Ways to improve — grouped

### A. Shrink what the frameworks send (biggest lever, no new hardware)
1. **lightContext on every Meghan chore job** — measured: floor drops
   ~25k → ~16.7k tokens; makes 32k engines context-feasible.
2. **A restricted-tool "chores" agent in OpenClaw** — cron jobs accept
   an agent binding; a second agent with ~8 tools instead of 32 cuts
   tool-schema cost from ~9.6k to ~3k tokens. Combined with (1), the
   floor approaches ~10k: comfortable on Morpheus, possible on Penny.
3. **Hermes toolsets per job** — set enabled_toolsets on the 17
   unrestricted Altair agent jobs; same math, field already exists.
4. **Tool-output discipline** — cap tool result sizes (OpenClaw schema
   has maxToolResultChars; the October failures were single ~13k-token
   tool outputs blowing sessions).
5. **Skills diet** — 14 of Altair's 21 agent jobs load skills; audit
   which jobs actually need theirs (skill text rides every prompt).

### B. Make the engines faster at what they're fed
6. **ubatch 512 → 2048** on Morpheus and Penny (restart): prefill is
   the bottleneck for every cron turn; external evidence +24% or
   better, and every repeated run benefits.
7. **Prompt-cache exploitation** — the system prompt prefix is identical
   across runs; cache-reuse is set (256) but slot churn defeats it.
   Fewer, stickier slots for cron traffic (or --cache-ram) turns the
   16.7k prefill into mostly cache hits.
8. **Thread rebalance** — alpha has 16 cores; Morpheus threads 6 /
   threads-batch 12, Penny 4 / 8, Sonic on the iGPU. Rebalance batch
   threads toward Morpheus during cron-heavy windows.
9. **Morpheus context raise (the earlier Option A)** — 65,536 with
   slots 6→4 and V-cache q4_0: fits even full-context turns, at real
   prompt-processing cost. Weaker than A+B combined; still available.

### C. Move work to the shape the small engines already win at
10. **Command payloads in OpenClaw cron** — deterministic jobs (post-
    reboot-restore, parts of vault-watcher) become shell jobs: zero
    model tokens, zero queue.
11. **SBOS-native conversions (the earlier Option B)** — agentmail
    forwarding, bus-report forwarding, ram-price check, a2000 hunt,
    govdeals and people scouts become SBOS scripts calling
    Morpheus/Penny through the existing queues with small prompts —
    the pattern behind 515 + 1,046 completed queue jobs.
12. **Kill or fix the 99+-error jobs** — vault-watcher and others have
    failed 99+ times in a row; each failure still burns gateway and
    engine cycles and pollutes every report. Fix, convert, or disable
    — decide per job from the registry.

### D. Govern the whole surface (the unified registry now allows it)
13. **Stagger the subdaily herd** — 145 subdaily jobs; the scheduler
    governor's planner can spread them across all sources now, not
    just crontab.
14. **Route framework callers through the queues** (audit #990 rec 1,
    still open) — one governed door per engine instead of direct
    calls from every cron and heartbeat.
15. **Enforce Brian's KV budget ruling for automated callers** (16–32K)
    as prompt budgets in the agent configs, so a runaway session
    can't eat the chat window.

### E. Add capacity where Brian's rules already point
16. **Scale Morpheus horizontally** — Brian's rule: Penny/Morpheus
    scale by instance count (Proxmox on the DL380). A second Morpheus
    instance dedicated to cron traffic ends the queue-vs-cron fight.
    The gamma move was prepped 2026-11-05 and never executed; the
    Sonic-10 build plan is the standing vehicle for fleet capacity.
17. **Free alpha** — load anatomy: Morpheus + Penny ≈ 7.5 cores,
    a postgres at ~44%, a fleet of node processes ~18% each. Every
    core freed on alpha speeds up all three engines at once.

## Suggested order (proposal, not a ruling)
A1+A2 (prompt diet) → retest one heartbeat-class job on Morpheus →
B6/B7 (engine tuning) → C10/C11 (conversions, biggest Sonic relief) →
D13/D14 (governance) → E16 when hardware timing fits. Altair per-job
model test (discrepancy 1) slots in beside A1.

— Spencer, 2026-12-04. All measurements live on alpha this date;
sources: gateway trajectory files, llama-server /slots + timings,
successbrian_os.cron_jobs, OpenClaw docs (cron-jobs / cli/cron),
llama.cpp tuning literature cited in the dig notes.
