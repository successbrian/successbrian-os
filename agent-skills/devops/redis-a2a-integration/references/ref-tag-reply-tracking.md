# Ref-Tag Reply Tracking & record_sent Double-Row Fix (Sep 2, 2026)

Extends the reply-routing architecture in the parent SKILL.md. Two additions to
the `successbrian-svc` delivery path.

## 1. `record_sent` UPDATE-first (double-row bug)

**Bug:** `successbrian-svc`'s `record_sent()` INSERTed a NEW `successbrian_outbox`
row every time it delivered a message, on top of the row the producer had already
INSERTed. Every delivered message produced **two rows**: one with
`telegram_message_id = -1` (queued) and one with the positive delivered id. This
doubled outbox volume and inflated `dedup_log` copy counts.

**Fix:** `record_sent()` now UPDATEs the queued row (matches `agent` +
`message_text` + `telegram_message_id IS NULL OR = -1`, earliest first), and only
falls back to INSERT if no queued row exists. Invariant: **1 row per delivered
message, not 2.**

```python
def record_sent(agent, text, urls, priority, tg_msg_id):
    # UPDATE successbrian_outbox SET telegram_message_id = %s
    #   WHERE id = (SELECT id FROM successbrian_outbox
    #               WHERE agent=%s AND message_text=%s
    #                 AND (telegram_message_id IS NULL OR telegram_message_id = -1)
    #               ORDER BY created_at ASC LIMIT 1) RETURNING id
    # if no row returned -> fallback INSERT
```

## 2. Ref-Tag Reply Tracking (`mark_ref_responded`)

Brian's requirement: every outbound message carries a `[ref:xxxx]` tag so that if
he replies to it, the system has full context. The system must also track which
important refs Brian has NOT answered and re-surface them in a TUI session.

**Table `public.ref_tags` (ecosystem_central):**

```sql
CREATE TABLE public.ref_tags (
    id BIGSERIAL PRIMARY KEY,
    ref_id TEXT UNIQUE NOT NULL,          -- short hash 'a91f3c'
    agent TEXT DEFAULT 'altair',
    topic TEXT NOT NULL,                  -- one-line subject
    message_text TEXT,
    importance TEXT DEFAULT 'normal',     -- critical | important | normal
    priority INTEGER DEFAULT 2,
    status TEXT DEFAULT 'pending_response',  -- pending_response | responded | surfaced | dismissed | resolved
    telegram_message_id BIGINT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    responded_at TIMESTAMPTZ,
    response_text TEXT,
    surfaced_count INTEGER DEFAULT 0,
    last_surfaced_at TIMESTAMPTZ
);
```

**Reply detection** — `successbrian-svc` `mark_ref_responded(tg_reply_msg_id, reply_text)`:
1. Matches by the `telegram_message_id` Brian replied to.
2. Also matches a `[ref:xxxx]` pasted directly in the reply text.
3. Flips `status` → `responded`, records `response_text` + `responded_at`.

Wired into all three reply paths (`@agent`, reply-to-message, `[agent:]` fallback).

**TUI surfacing** — `/home/agents/workspace/ref_tags.py`:
- `ref_tags.py surface --important` → prints unanswered critical/important refs
- `list` / `mark` / `create` subcommands
- Altair's AGENTS.md pre-flight runs `surface --important` and raises any
  important-but-unanswered ref in conversation (≤4 sentences, one topic, with tag).

**Importance gating:** only `critical`/`important` refs are surfaced in TUI.
`normal` refs are tracked but never nagged.

## Delivery Spec (Brian's exact preference — belongs in any outbound-message skill)

1. Max **4 sentences** per message.
2. **ONE topic** per message — never mix. (win + lead = two messages)
3. **Reference tag** in every message (`[ref:xxxx]`) so a reply carries context.

This is a user style preference; embed it wherever outbound messaging is governed.
