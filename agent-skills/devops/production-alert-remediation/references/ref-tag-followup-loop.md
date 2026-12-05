# Ref-Tag Follow-Up Loop — implementation reference (2026-09-02)

Built to satisfy Brian's requirement: "track Brian's replies to reference tags, so that if a
reference tag is very important and Brian doesn't respond to it, Altair brings it up during a
TUI conversation."

## The requirement chain

1. Every message to Brian: max 4 sentences, ONE topic per message, and a `[ref:xxxx]` tag so a
   reply carries context.
2. Track whether Brian replies to each ref tag.
3. If an important ref goes unanswered, Altair re-surfaces it at the next interactive session.

## `public.ref_tags` table (ecosystem_central)

```sql
CREATE TABLE public.ref_tags (
    id                  BIGSERIAL PRIMARY KEY,
    ref_id              TEXT NOT NULL UNIQUE,
    agent               TEXT NOT NULL DEFAULT 'altair',
    topic               TEXT NOT NULL,
    message_text        TEXT,
    importance          TEXT NOT NULL DEFAULT 'normal',   -- critical | important | normal
    priority            INTEGER DEFAULT 2,
    status              TEXT NOT NULL DEFAULT 'pending_response',
      -- pending_response | responded | surfaced | dismissed | resolved
    telegram_message_id BIGINT,
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    responded_at        TIMESTAMPTZ,
    response_text       TEXT,
    surfaced_count      INTEGER DEFAULT 0,
    last_surfaced_at    TIMESTAMPTZ
);
CREATE INDEX idx_ref_tags_status ON public.ref_tags(status, importance, created_at);
CREATE INDEX idx_ref_tags_tg     ON public.ref_tags(telegram_message_id);
```

## Functions (all in `/home/successbrian/.local/bin/successbrian-svc`)

- `gen_ref_id(agent, text)` → `sha256(f"{agent}:{text}:{date.isoformat()}")[:6]`
  6-char hex, deterministic per agent+text+day. A retry of the same message reuses the same ref,
  so `ON CONFLICT (ref_id) DO NOTHING` prevents duplicate rows.
- `determine_importance(msg)` → priority-to-importance mapping:
  - explicit `msg["importance"]` wins if it's `critical`/`important`/`normal`
  - `msg["needs_reply"]` truthy → `important`
  - `int(msg["priority"]) <= 1` → `critical`
  - fallback → `normal` (tracked for reply context, NEVER nagged)
- `insert_ref_tag(ref_id, agent, text, importance, priority, tg_msg_id)` — INSERTs after each
  successful send.
- `mark_ref_responded(tg_reply_msg_id, reply_text)` — on reply, UPDATEs to `responded`. Matches
  by `telegram_message_id` OR a `[ref:...]` pasted in the reply text (regex
  `\[ref:([a-zA-Z0-9]+)\]`).

## fmt() stamping

`fmt(msg, ref_id=None)` appends `\n[ref:{ref_id}]` to the body — plain ASCII, NOT passed through
`_md_escape()` (escaping `[` would break the literal tag). The ref is added BEFORE the
"_Reply to this or @agent to respond_" hint.

## CLI — `/home/agents/workspace/ref_tags.py`

Subcommands: `list [--important] [--days N]`, `surface --important`, `mark <ref> [--text]`,
`create --agent --topic --text --importance --priority`.

Altair's TUI pre-flight calls `ref_tags.py surface --important` and raises any unanswered
`critical`/`important` ref in conversation.

## Verification (2026-09-02)

20/20 ad-hoc checks passed via `tempfile.mkstemp(prefix="hermes-verify-", dir="/tmp")`:
- gen_ref_id deterministic / content-sensitive / 6 chars
- importance mapping for all 5 branches
- live DB round-trip: insert writes `pending_response`; reply flips to `responded` + captures text

Caveat: a real Telegram reply flipping a row end-to-end needs a live message to Brian's phone,
not triggerable from the agent. The machinery is verified in isolation.
