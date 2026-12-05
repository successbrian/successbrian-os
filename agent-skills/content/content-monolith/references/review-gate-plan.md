# Mandatory Brian Review Gate — Full Implementation Plan

## Audit Findings (2026-09-19)

**Critical bypass:** `content_mgr distribute` logged piece #13 (status: `drafting`) as published with zero status validation. Verified by running: `content_mgr distribute 13 medium published` — succeeded.

**Additional bypass vectors:**
- Direct SQL UPDATE on `pieces.status` — no triggers enforcing transitions
- `content_producer review <id>` is display-only — no comment capture, no approval record
- No `reviews` table exists for storing feedback

## Database Schema

### New Table: `content_monolith.reviews`

See `references/review-gate-schema.sql` for the full SQL. Summary:
- Columns: id, piece_id (UNIQUE), reviewer, comments, approved (bool), status (pending/approved/rejected), created_at, updated_at
- Trigger `trg_review_on_status_change`: auto-creates review record when piece enters `review` status
- Trigger `trg_review_gate`: BLOCKS status change to `scheduled`/`published` without approved review (RAISES EXCEPTION)

### Status Flow (Enforced at DB Level)

```
idea → drafting (AI generates) → review (Brian reviews) → approved → scheduled → published
                              ↘ reject → drafting (rewrite)
```

### Rollback

```sql
DROP TRIGGER IF EXISTS trg_review_gate ON content_monolith.pieces;
```

## CLI Commands (content_mgr)

| Command | Usage | Description |
|---------|-------|-------------|
| review | `content_mgr review <id> <comment>` | Record review + comments, set status → review |
| approve | `content_mgr approve <id>` | Approve piece (sets reviews.status='approved') |
| reject | `content_mgr reject <id> <reason>` | Reject piece, return to drafting |
| schedule | `content_mgr schedule <id>` | Move approved piece to scheduled |
| pending-review | `content_mgr pending-review` | List pieces awaiting review |
| distribute | `content_mgr distribute <id> <platform> [action]` | NOW GATED — blocks non-scheduled pieces |

## Workflow Example

```bash
content_mgr review 13 "Victim framing violates positive framing policy."
content_mgr approve 13
content_mgr schedule 13
content_mgr distribute 13 medium published
content_mgr pending-review
```

## Files Modified / Created

| File | Action | Purpose |
|------|--------|---------|
| `~/.local/bin/review_gate_schema.sql` | CREATE | DB schema (table + triggers) |
| `~/.local/bin/content_mgr` | MODIFY | Add review/approve/reject/schedule/pending-review + gate distribute |
| `~/.local/bin/content_producer` | MODIFY | Enhance review_piece() to show review status |
| `references/review-gate-schema.sql` | CREATE | Same schema in skill references |

## Key Design Principle

**Enforce at the lowest possible level.** The review gate is a database trigger, not just application logic. Even if the Python CLI has bugs, the trigger blocks publication. The trigger can be disabled with one SQL command for emergency rollback.