---
name: sbos-telegram-gateway
description: Filter outbox messages to Brian — fix-first, snip-only.
tags: [sbos, telegram, gateway, routing, self-healing]
category: devops
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS Telegram Gateway

## Purpose

Intercepts ALL agent messages before they reach Brian's Telegram. Classifies each, auto-fixes known problems, dedupes, snips to one-liners, and only sends what Brian needs to see.

**Brian's rule:** "The system is doing too much reporting problems and not fixing them. When these messages come in, the system should say back to itself: fix it."

## What Brian Wants to See (the ONLY surface)

Brian wants a **wins-and-insights feed**, not a status feed. Only three things are worth a message:

1. **Wins** — something the system accomplished successfully ("Closed a deal", "Enrichment hit 15K/day", "Restored a dead pipeline")
2. **New leads found** — awesome prospects the system surfaced (name + why they matter, one line)
3. **New ideas** — something the system thought about that's worth Brian's attention

**Everything else is silence.** Problems are fixed silently (fix-registry → self-healing). Idle/status/cycle reports are dropped. Even wins/leads/ideas should be RARE — a few per day, not a stream.

**Default posture: LESS, LESS, LESS.** A message must earn its way to Brian by being a genuine win, a genuinely great lead, or a genuinely novel idea. **When in doubt, do research on it** — verify against the live DB, source, or ground truth before deciding. Never guess whether it's worth sending; investigate, then decide on evidence. If research confirms it's a real win/lead/idea, send the one-liner. If research says it's noise, drop it silently.

## Architecture

```
All agents (meghan-alpha, altair, lyra, dealsdesk, logbeagle, ...)
    ↓  write to successbrian_outbox / Redis successbrian:outbox
    ↓
SBOS Telegram Gateway  ← THIS SKILL
    ↓
    ├── Deduplicate (content hash + Redis seen set)
    ├── Classify (fixable / needs-decision / routine / idle)
    ├── Auto-fix (via fix-registry + self-healing)
    └── Route (only BRIEF_BRIAN and ESCALATE reach Brian)
    ↓
Brian's Telegram
```

## Classification Logic

```
incoming message
    ↓
1. Dedup check — same content hash seen recently? → DROP silently
    ↓
2. Is it idle/routine? ("nominal", "no action", "cycle #", "standing by")
   → DROP silently (log, don't send)
    ↓
3. UNCERTAIN? → RESEARCH it (query live DB, check source, verify against ground truth)
   → resolves to WIN/LEAD/IDEA → SEND one-liner
   → resolves to noise/false-positive → DROP silently
   → still ambiguous after research → lean silent (never send a guess)
    ↓
4. Is it a WIN / LEAD / IDEA? (something accomplished, a great lead, a novel idea)
   → SEND as a one-line clip (this is the primary surface)
    ↓
5. Is it a known fixable problem? (match fix-registry)
   → AUTO-FIX silently → only send a win-line if the fix is genuinely notable
    ↓
6. Is it a decision Brian must make?
   → ESCALATE (short, with clear question) — rare
    ↓
7. Anything else → log only, don't send
```

## Message Categories

| Category | Action | Brian Sees? |
|----------|--------|-------------|
| **Win / accomplishment** | SEND (one line) | Yes — this is what he wants |
| **New lead found** | SEND (one line, name+why) | Yes — awesome prospects |
| **New idea** | SEND (one line) | Yes — novel thought |
| Idle cycle / "nominal" | DROP | No |
| Duplicate content | DROP | No |
| Known fixable problem | AUTO-FIX | Only a win-line if the fix itself is notable |
| Auto-fix failed | ESCALATE | Rare — only if needs him |
| Needs Brian's decision | ESCALATE | Yes (short + question) |
| Money movement | BRIEF_BRIAN | One line |
| Security / data loss | ESCALATE | Yes (immediate) |
| False-positive alert | DROP | No |

## Rate Limits

- Max **1 message per agent per 10 minutes** (unless priority=1)
- Max **1 priority=2 message per 5 minutes** globally
- Priority=1 (critical) always goes through immediately
- Idle/nominal content never goes through regardless

## Snip Format

Brian gets short clips, never full dumps. **His exact delivery spec:**

1. **Max 4 sentences** per message (can be more than one line, but never exceed 4 sentences)
2. **ONE topic per message** — never mix two topics in one message. This lets Brian delete/organize cleanly and keep his flow. A win + a lead = two separate messages.
3. **Include a reference tag** in every message (e.g. `[ref:abc123]` or `#lead-2041`) so that if Brian replies to that message, the system can look up the full original context and continue the thread.

**Bad (current):**
```
🔴 [meghan-alpha] ## Cycle #66468 — 15:05:27 UTC
### DECISIONS
- No actionable items this cycle...
### DIRECTIVES FOR GAMMA
- No directives issued...
(1996 chars, multiple topics, no ref)
```

**Good (after gateway):**
```
✅ Meghan approved $5K Oliabo budget increase. Budget went from $2K to $5K monthly for the enrichment pipeline. [ref:a91f3c]
```

or

```
🟡 Restarted stalled MSV pipeline, back online. [ref:7d2b1e]
```

The reference tag maps to a row in `successbrian_outbox` (or a dedicated context store) so `successbrian-svc`'s existing `lookup_agent_by_reply` path can retrieve the original `message_text` + agent + any stored context when Brian replies. Generate the ref as a short hash of `agent:topic:created_at` and store it alongside the message.

## Ref-Tag Follow-Up Loop (Brian's requirement)

Every `[ref:...]` tag is tracked in `public.ref_tags` (ecosystem_central) so important-but-ignored items get re-surfaced:

1. **Gateway stamps** each message with `[ref:xxxx]` and INSERTs a `ref_tags` row (`importance`, `priority`, `topic`, `status='pending_response'`).
2. **successbrian-svc** marks the row `responded` (with `response_text` + `responded_at`) when Brian replies to that message — via `mark_ref_responded()` (matches by `telegram_message_id` OR a `[ref:...]` pasted in the reply text).
3. **Altair TUI pre-flight** runs `ref_tags.py surface --important` at the start of the NEXT session. Any `important`/`critical` ref still `pending_response` gets brought up in conversation ("You haven't answered [ref:xxxx] — DealsDesk needs a $2K GPU budget decision"). **Surfacing is next-session only, NOT time-based** — no hourly nagging, no "after N hours" timer. If Brian didn't respond, it waits silently until the next session.
4. `surfaced_count` / `last_surfaced_at` track how many sessions a ref has been surfaced across — so Altair can tell whether this is a first reminder or a repeat. A ref that's been surfaced several sessions running without response is a signal to re-check importance rather than keep nagging.

**Key files:**
- `/home/agents/workspace/ref_tags.py` — `list` / `surface` / `mark` / `create` subcommands
- `public.ref_tags` table — tracking state machine: `pending_response` → `responded` | `surfaced` | `dismissed` | `resolved`
- `successbrian-svc` `mark_ref_responded()` — reply detection

**Importance levels:** `critical` (money/security/decision deadline) and `important` (genuinely needs Brian's attention) are surfaced in TUI. `normal` is tracked but never nagged — only the important ones warrant interrupting a conversation.

## Implementation

The gateway is a Python service that consumes `successbrian:outbox` (Redis list), applies the logic above, and sends to Telegram via the same bot token as `successbrian-svc`.

**Key files:**
- `/home/successbrian/.local/bin/successbrian-svc` — existing delivery service (Redis→Telegram)
- `/home/successbrian/scripts/meghan_intel_bridge.py` — Meghan intel_buffer → outbox (already has idle filtering)
- `/home/successbrian/scripts/pg_to_redis_outbox_bridge.py` — PG outbox → Redis (already has dedup)

## Integration Notes

1. **Meghan filtering deployed + verified** — `meghan_intel_bridge.py` has section-based idle filtering (is_real_decision). Result: meghan-alpha dropped ~100 msg/hr → ~6 msg/hr (94% reduction), verified 2026-09-02.

2. **PG→Redis dedup deployed** — `pg_to_redis_outbox_bridge.py` has content-hash dedup via Redis `pg2redis:seen_hashes` set.

3. **Duplicates tracked in DB** — `public.dedup_log` (ecosystem_central) records every duplicate group with root cause + resolution. 2,316 groups / 6,950 copies backfilled. Query it to confirm fixes stopped the growth.

4. **sbos-watcher dedup deployed** — `sbos_watcher.py` hashes the observation set and only re-broadcasts on CHANGE (was 285 msg/day re-reporting one dead worker).

5. **The [SILENT] convention** — LLM cron jobs that deliver to a channel must respond `[SILENT]` (nothing else) when no delta. This is how "all green" chatter is suppressed at the source. See report-by-exception skill.

## Remaining gap

`successbrian-svc` still delivers everything in Redis outbox without a classification layer — but the upstream filters (meghan bridge, sbos-watcher, [SILENT] crons) now remove most noise before it arrives. The gateway classification is the final backstop for the remaining volume.

## Building the Gateway

When building, the gateway should:
1. Replace `successbrian-svc`'s delivery logic OR run as a filter in front of it
2. Use `fix-registry` + `self-healing` for auto-fixes
3. Maintain a Redis seen-hash set (`sbos:seen_msgs`) with TTL for dedup
4. Log all drops to `ecosystem_central.self_healing_log`
5. Snip messages to < 200 chars before sending

## Verification Checklist

- [ ] Meghan idle cycles stopped reaching Telegram (already: is_real_decision filter)
- [ ] Duplicate messages dropped cross-batch (already: pg2redis seen set)
- [ ] Known problems auto-fixed instead of reported
- [ ] Only BRIEF_BRIAN + ESCALATE reach Brian
- [ ] Rate limits enforced
- [ ] self_healing_log recording all outcomes

## Related Skills

- `fix-registry` — problem → fix mapping
- `self-healing` — execution engine for auto-fixes
- `production-alert-remediation` — diagnostic sequences, false-positive handling
- `redis-a2a-integration` — the Redis + A2A messaging architecture this gateway sits inside
