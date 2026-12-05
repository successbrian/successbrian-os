# Review Gate — Mandatory Brian Approval Before Publication

## Context (Sep 19 2026)

The content pipeline was discovered with **zero publication gate**. `content_mgr distribute` logged pieces as published with no status validation. Piece #13 (status=drafting, never reviewed) was successfully distributed as published.

## Files

- `/home/successbrian/.local/bin/review_gate_schema.sql` — `content_monolith.reviews` table + 2 triggers
- `/home/successbrian/.local/bin/review_gate_content_mgr_patch.py` — 5 new commands + distribute gate
- `/home/successbrian/.local/bin/review_gate_content_producer_patch.py` — enhanced review display
- `/home/successbrian/.hermes/profiles/altair/skills/content/content-monolith/review-gate-plan.md` — full audit + plan

## Status Flow (Enforced by DB Trigger)

```
drafting → review (content_mgr review <id> "comments")
review → approved (content_mgr approve <id>)
review → rejected (content_mgr reject <id> "reason") → drafting
review → scheduled (content_mgr schedule <id>, only if approved)
scheduled → published (content_mgr distribute <id> medium published)
```

The `trg_review_gate` trigger blocks any status transition to `scheduled`/`published` unless `reviews.approved = true`. Direct SQL UPDATE is the only bypass and is auditable.

## Commands Added to content_mgr

| Command | Usage | Description |
|---------|-------|-------------|
| `review` | `content_mgr review <id> <comment>` | Records Brian's review, sets status=review |
| `approve` | `content_mgr approve <id>` | Sets review.approved=true |
| `reject` | `content_mgr reject <id> <reason>` | Sets review.status=rejected, piece→drafting |
| `schedule` | `content_mgr schedule <id>` | Moves to scheduled (requires approved review) |
| `pending-review` | `content_mgr pending-review` | Lists all pieces awaiting review |

## Commands Modified

- `distribute`: Now checks piece status. Blocks if not in `scheduled` or `review` status.

## How Brian Uses It Daily

```bash
content_mgr pending-review              # See what's waiting
content_mgr review 13 "Victim framing - rewrite"  # Review with feedback
content_mgr approve 13                  # Approve after revision
content_mgr schedule 13                 # Schedule for publication
content_mgr distribute 13 medium published  # Publish (gate enforced)
content_producer review 13              # See piece + review status
```

## Verification

All 61 structural checks passed (ad-hoc script at `/tmp/hermes-verify-review-gate.py` — cleaned up). See `review-gate-plan.md` for full audit details.
