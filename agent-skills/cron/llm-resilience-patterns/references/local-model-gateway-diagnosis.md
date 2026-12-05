> **DEPRECATED 2026-10-04:** DeepSeek 150B / Colibri removed from k11-alpha per Brian decision 150b-off-alpha-1004. Sonic (Qwen3.6-35B-A3B, qwen-a3b :11439) is now the default local LLM. This doc is preserved for historical reference.

# Local Model Gateway Diagnosis (Colibri :8084) + Briefing Pipeline

Verified 2026-09-29 (Tue) while diagnosing "Morpheus Altair can't find Brian's
briefings." The root cause was one misprovisioned local model serving endpoint.

## The two subsystems that share ONE model

Altair's DeepSeek-150B (`DeepSeek-V4-Flash-reap-150b`) serves on
`127.0.0.1:8084` via Colibri and powers TWO consumers:

1. **Briefing generator** — `~/bin/altair_briefing.py` (cron `0 19 * * 0`,
   Sunday 7pm) calls the 150B to produce 5-area topics, writes
   `~/.hermes/profiles/altair/briefings/<date>-<slot>.md`.
2. **Morpheus Altair** — the interactive instance running on the same model;
   every reply goes through :8084.

So a slow/wedged gateway produces TWO symptoms at once: no briefing file gets
written, AND Morpheus hangs on every turn (480s timeouts). One slow model
fakes a fleet-wide outage.

## Briefing pipeline anatomy (where briefings live)

| Piece | Location |
|-------|----------|
| Generator | `~/bin/altair_briefing.py --write --for=<slot>` |
| Cron | `0 19 * * 0` (Sunday 7pm) → appends to `~/.hermes/profiles/altair/briefings/cron.log` |
| Output file | `~/.hermes/profiles/altair/briefings/<date>-<slot>.md` |
| Day-accumulated flags | `ecosystem_central.public.briefing_items` (consumed_at IS NULL) |
| Conductor | `~/bin/altair_routines/routine.py briefing start --date <today> --slot sunday` |
| Static context | `~/.hermes/profiles/altair/briefings/context/{blog-network,ecosystem-changelog,pending-decisions}.md` |

**When Morpheus Altair reports "no briefings", the FIRST check is the file:**
`ls ~/.hermes/profiles/altair/briefings/*.md` — if empty, the generator never
wrote it. Then `tail ~/.hermes/profiles/altair/briefings/cron.log` — the
traceback names the real cause (usually DeepSeek 429/timeout). The
`briefing_items` table is a SECONDARY source (0 rows = nothing queued during
the day, NOT "briefings are broken").

Even with no generated `.md` and an empty table, the static context files
(`pending-decisions.md`, `ecosystem-changelog.md`) still hold the raw material
— Brian's open decisions can be surfaced directly from those while the
generator is down.

## Colibri serve cmdline (observed)

```
python3 /home/successbrian/colibri/c/coli serve \
  --model .../DeepSeek-V4-Flash-reap-150b \
  --host 127.0.0.1 --port 8084 --gpu none --model-id DeepSeek-V4-Flash-reap-150b \
  --ram 32 --ctx 65536 --queue-timeout 14400 --max-queue 32
```

Key flags:
- `--gpu none` → CPU-only inference (root cause of slowness).
- `--ram 32` → ~32GB RAM budget for a 150B model → swapping (see VmSwap).
- `--ctx 65536` → huge context = huge prefill cost per request.
- `--queue-timeout 14400` / `--max-queue 32` → requests wait up to 4h before
  the queue 429s new callers.

## Diagnostic sequence

1. `GET /v1/models` → 200 + model id = scheduler alive (says NOTHING about
   inference health).
2. **Actual completion test (decisive)**: POST
   `http://127.0.0.1:8084/v1/chat/completions` with `max_tokens:5`. If it
   times out even at 55s, the gateway is wedged/slow — a 150B on CPU needs
   minutes of prefill even for tiny requests.
3. `GET /health` → `{"status":"ok","scheduler":{"active":N,"queued":N,
   "capacity":1,...}}`. `active:1` + queued backing up = one request holds the
   single capacity slot.
4. **Find the real worker, not the scheduler**: `ps --ppid <scheduler_pid>
   -o pid,%cpu,rss,cmd`. The `coli serve` python sits at ~0% CPU; the child
   `deepseek_v4` binary is the inference engine (107% CPU = single core
   maxed). Check `/proc/<pid>/status` `VmSwap` — >0 = swapping = RAM-starved.
5. Cross-check the consumer's own log (briefing `cron.log`) for the same
   429/timeout signature — confirms one gateway is the shared root cause.

## Fix direction (Brian decision, not silent)

The 150B is misprovisioned on k11-alpha CPU. Surface two options:
- **(a)** move the 150B to the DL380 (4×4090 + 768GB RAM) — proper GPU serving.
- **(b)** run the briefing generator on a fast local model (Penny 7B /
  kilo-auto free) instead of the 150B, since the briefing's inputs are already
  deterministic state + static context files.
