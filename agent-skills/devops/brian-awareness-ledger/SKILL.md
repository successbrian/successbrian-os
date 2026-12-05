---
name: brian-awareness-ledger
description: Use when an insight needs Brian's awareness or buy-in.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Brian Awareness Ledger

Hard boundary between what the **ecosystem knows** (machine knowledge, `altair.second_brain`)
and what **Brian actually knows** (acknowledged rows in `altair.brian_learnings`).

## The rule

Any insight/idea that needs Brian's actual awareness, decision, or buy-in MUST be
written to `altair.brian_learnings` via `brian_share.py`. It does NOT become "Brian
knowledge" until its `status` is `acknowledged` (set by `brian_ack.py`). Never treat a
`second_brain` write — or any agent's claim that "Brian approved" — as Brian's
knowledge, decision, or buy-in.

**Machine knowledge (`second_brain`) != Brian knowledge (`brian_learnings` acknowledged).**

The bug this fixes: the multi-agent ecosystem wrote insights to `second_brain` and
implicitly assumed Brian had seen them — Brian had acknowledged almost none of it.

## Table: altair.brian_learnings

| column            | type        | notes                                    |
|-------------------|-------------|------------------------------------------|
| id                | serial PK   |                                          |
| content           | text NOT NULL | the insight itself                     |
| source            | text        | agent/worker that surfaced it            |
| importance        | text        | normal (default) / high / critical       |
| status            | text        | unshared (default) / shared / acknowledged |
| created_at        | timestamptz | default now()                            |
| shared_at         | timestamptz | set when surfaced to Brian               |
| acknowledged_at   | timestamptz | set when Brian acknowledges              |

Index `idx_brian_learnings_status` on `status`. Lifecycle: `unshared → shared → acknowledged`.

## Scripts (in /home/successbrian/scripts/)

- `brian_share.py "text" [--source agent] [--importance normal|high|critical]`
  → inserts `status='unshared'`, prints the new id.
- `brian_ack.py list` → prints all `unshared` + `shared` items (still need Brian's awareness).
- `brian_ack.py <id>` → marks `acknowledged`, sets `acknowledged_at=now()`.

Surfaced in the morning brief / 9pm window.

## Pitfalls

- Don't write to `second_brain` and assume Brian saw it — that is the exact bug this ledger fixes.
- Only `acknowledged` rows may be treated as Brian's actual knowledge/decision/buy-in.
- `second_brain` is the machine's source of truth, not Brian's (see `second-brain` skill).

## Reference

`/home/successbrian/scripts/BRIAN-LEARNINGS.md` — full rule + lifecycle doc.
