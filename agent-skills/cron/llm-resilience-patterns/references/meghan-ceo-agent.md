# Meghan CEO agent — architecture reference

Machine identity: `meghan-ceo` (sender / source_agent / asked_by / read filters /
file names). Persona display name is "Meghan Alpha". Legacy `meghan-alpha` is
accepted in READ filters only during transition.

## Design intent (Brian, hard-coded)

Meghan does NOT chat. She **reads her inbox and has a heartbeat** — that is the
intent. Do NOT propose chat-style model routing (e.g. "flip her to V4 Pro with a
fallback chain") — that framing is wrong for her. When asked "is Meghan running
DeepSeek V4 Pro", answer from her actual config (below), and remember the intent
is inbox + heartbeat, not a chat loop.

## Three separate triggers — do NOT merge

1. **CEO wake (judgment)** — OpenClaw gateway cron `meghan-ceo-heartbeat`,
   schedule `7,37 * * * *` America/Chicago, in
   `/home/successbrian/.openclaw/cron/jobs.json.migrated`
   (job id `2de41e27-cf05-49af-9122-affcf506f840`). Reads
   `successbrian_os.intel_buffer`, writes decisions back. This is the actual
   LLM reasoning pass.
2. **Script heartbeat (deterministic snapshot)** — USER systemd timer
   `ceo-heartbeat.timer` every 30 min at :00/:30 → `ceo-heartbeat.service` →
   `/home/dealsdesk/scripts/ceo_heartbeat.py` (canonical copy:
   `successbrian-os/tools/dealsdesk/ceo_heartbeat.py`). Pure SQL snapshot, NO
   LLM. Writes `ceo_heartbeats` with `source='script'`.
3. **Daily Pipeline Report** — systemd timer `daily-pipeline-report.timer`,
   11:30 CDT → `daily_pipeline_report.py --channel knowledge_bridge`.

Verify the timer with `systemctl --user list-timers | grep ceo-heartbeat`
(it is a USER timer, not a system timer — a system timer would double-fire).

## Model config (source of truth)

`/home/successbrian/.openclaw/agents/meghan/agent/models.json`:

- `localqwen` — Ollama `http://localhost:11434`; models `qwen3.6:35b-a3b-q4_K_M`
  (ctx 65536) and `qwen2.5:7b` (ctx 32768).
- `kilo` — `http://localhost:11436/v1`; model `poolside/laguna-xs-2.1:free`
  (Laguna XS 2.1 free, ctx 128000).
- `groq` — `https://api.groq.com/openai/v1`; model `llama-3.3-70b-versatile`,
  but `apiKey` is `"PUT_GROQ_KEY_HERE"` — a DEAD placeholder, never configured.

**No DeepSeek V4 Pro anywhere.** The wake runs on the gateway default model
(Kilo). Known issue: gateway log shows repeated `FailoverError Unknown model
kilocode/kilo/auto`.

## Tier-1 ingestion processor

`meghan-processor.service` → `/root/meghan_processor.py` — "No LLM" ingestion.
Reads Redis `alpha:inbox` (100.118.196.66:6379) + A2A hub
(`http://100.118.196.66:18087/`), normalizes into PostgreSQL `intel_buffer`
(PG db `leads_db`, user `gamma_fleet`). Sends `agents/heartbeat` + `message/ack`
every ~60s (the heartbeat proves liveness only, NOT model routing).

## ceo_heartbeats semantics

`successbrian_os.ceo_heartbeats` has two source types:

- `source='wake'` — the OpenClaw judgment wake fired (liveness of the LLM pass).
- `source='script'` — the deterministic snapshot (counts of open questions,
  uncovered needs, stale work claims, intel waiting).

The snapshot's `notes` field reports `CEO wake alive (2h): yes/no` by checking
for a `source='wake'` row in the last 2h — use that to confirm the wake is
actually alive, separately from the deterministic timer.

## Also relevant

`/home/successbrian/successbrian-os/docs/meghan-ceo-scheduling.md` — the full
authoritative scheduling + identity doc (zombie-stop notes, reader fix, known
stale bits). Read it before touching anything Meghan-side.
