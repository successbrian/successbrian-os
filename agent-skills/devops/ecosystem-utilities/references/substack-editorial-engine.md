# Substack Editorial Engine — Implementation Reference

## Architecture

Closed-loop Substack publisher with revenue-weighted content selection.

```
[ Contributor Agents ] ──► [ substack_draft_pool ] ──► [ OS Editorial Daemon ] ──► [ Substack Gateway ]
 (content-factory,          (Pending Drafts)            (Ranks by Offer EPC)         (UTM Injection & Post)
  oliabo-lead, etc.)                                             │                              │
                                                                 ▼                              ▼
[ Revenue Feedback ] ◄── [ Conversion Webhooks ] ◄────────────┴────────────────────── [ Single Substack ]
 (EPC / Lead Stats)       (FlexiFunnels/Systeme.io)
```

## Database Tables

### substack_draft_pool
```sql
CREATE TABLE IF NOT EXISTS public.substack_draft_pool (
    draft_id SERIAL PRIMARY KEY,
    submitting_agent VARCHAR(50) NOT NULL,
    target_offer VARCHAR(50) NOT NULL,
    title TEXT NOT NULL,
    subtitle TEXT,
    body_markdown TEXT NOT NULL,
    suggested_section VARCHAR(50) DEFAULT 'general',
    quality_score NUMERIC(3,2) DEFAULT 1.0,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

### offer_performance_matrix
```sql
CREATE TABLE IF NOT EXISTS public.offer_performance_matrix (
    offer_id VARCHAR(50) PRIMARY KEY,
    total_clicks INT DEFAULT 0,
    total_conversions INT DEFAULT 0,
    total_revenue NUMERIC(10,2) DEFAULT 0.00,
    epc NUMERIC(6,2) DEFAULT 0.00,
    conversion_rate NUMERIC(5,2) DEFAULT 0.00,
    weight_multiplier NUMERIC(3,2) DEFAULT 1.00,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

## Revenue-Weighted Scoring

```
Final Score = quality_score × weight_multiplier × recency_penalty
```

- `quality_score`: 0.0-1.0, set by verification layer
- `weight_multiplier`: EPC-based, auto-calculated from `total_revenue / total_clicks`
- `recency_penalty`: 1.0 for drafts within 72h, decays after

## UTM Injection Rules

Append to all external links:
```
?utm_source=substack&utm_medium=newsletter&utm_campaign={draft_id}&utm_content={offer_id}
```

Preserved (not tagged):
- Internal anchors (`#section`)
- mailto/tel links
- Non-HTTP URLs
- Already-UTM-tagged links (avoid double-tagging)

## Key Files

| File | Purpose |
|------|---------|
| `/home/dealsdesk/scripts/os_substack_editor.py` | Editorial daemon (scoring, staging, UTM injection) |
| `/home/dealsdesk/scripts/lib/substack_utm_injector.py` | UTM tag injection for Markdown links and bare URLs |
| `/home/dealsdesk/scripts/research_integration.py` | Routes conversion webhooks to offer performance matrix |
| `/home/dealsdesk/scripts/webhook_router.py` | `substack:conversion` route handler |
| `/home/dealsdesk/bin/dealsdesk` | CLI: `substack queue`, `force-publish`, `track-conversion`, `update-weight` |

## Common Pitfalls

### UTM Injector Regex Group Mismatch
The two regex patterns have different capture group counts:
- Markdown links `[text](url)` — 2 groups (group 1 = text, group 2 = url)
- Bare URLs `https?://...` — 1 group (group 1 = url)

Using a single `transform_link` function that references `match.group(2)` and `match.group(3)` crashes with `IndexError: no such group` for bare URLs.

**Fix:** Use separate transform functions (`transform_markdown_link` and `transform_bare_url`).

### Connection Pool Exhaustion
`conn.close()` does NOT return connections to the pool — it closes the socket. Use `db_close(conn)` instead.

### Schema Mismatch
Tables created via `db_connect()` may end up in the `altair` schema instead of `public`. Fix: set `search_path TO public, altair` at session start.

### A2A Send Signature
`a2a_send(target_agent, message, source_agent, timeout)` — no `body` kwarg. Pass payload as the `message` dict.

### log_event Schema Mismatch
`log_event()` inserts with columns `source, action, status, detail` but table has `subsystem, action_type, status, payload`. Wrap in try/except or use direct SQL.