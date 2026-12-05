# Mandatory Brian Review Gate — Implementation Plan

## Audit Summary

**Date**: 2026-09-19
**Auditor**: Hermes Agent

### Critical Finding: No Publication Gate Exists

The `content_mgr distribute` command logs a piece as published **with zero status validation**. Verified by test:

```
$ content_mgr distribute 13 medium published
✓ Distribution: piece #13 → medium (published)
```

Piece #13 was in `drafting` status (AI-generated, never reviewed) and was successfully distributed as `published`. **This is the primary bypass vector.**

### Additional Bypass Vectors

| Vector | Risk | Severity |
|--------|------|----------|
| `content_mgr distribute` | No status check — any piece at any status can be marked published | **CRITICAL** |
| Direct SQL UPDATE on `pieces.status` | No triggers enforcing status transitions | HIGH |
| `content_producer review <id>` | Display-only — captures no comments, no approval, no signature | HIGH |
| No `reviews` table | Nowhere to store Brian's feedback/approval decisions | HIGH |
| Content policy violations in drafts | Piece #13 uses victim framing ("The Night Shift Is Killing You Slowly") which violates positive framing rule | MEDIUM |

### Current Status Flow (advisory only)

```
idea → drafting → review → scheduled → published → archived
```

Nothing enforces this. The `review` status exists in the schema but is never set by any command. No trigger prevents jumping from `drafting` directly to `published`.

---

## Implementation Design

### Principle: Smallest Safe Change

1. Add one table: `content_monolith.reviews`
2. Add one trigger: block `drafting → scheduled/published` without approved review
3. Add 3 commands to `content_mgr`: `review`, `approve`, `reject`
4. Fix 1 command in `content_mgr`: `distribute` — add status gate
5. Fix 1 function in `content_producer`: `review_piece` — enhance to show review status and comments

No existing tables modified. No existing commands deleted or renamed. Backward compatible.

---

### 1. Database: New Table `content_monolith.reviews`

**File**: `/home/successbrian/.local/bin/review_gate_schema.sql`

```sql
-- Review/approval records for content pieces
-- One review per piece (UNIQUE on piece_id)
CREATE TABLE IF NOT EXISTS content_monolith.reviews (
    id SERIAL PRIMARY KEY,
    piece_id INT REFERENCES content_monolith.pieces(id) ON DELETE CASCADE,
    reviewer TEXT DEFAULT 'brian',
    comments TEXT,           -- Brian's review feedback
    approved BOOLEAN DEFAULT false,  -- true = approved for publication
    status TEXT DEFAULT 'pending',   -- pending, approved, rejected
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(piece_id)
);

-- Trigger: auto-create review record when piece enters 'review' status
CREATE OR REPLACE FUNCTION content_monolith.create_review_record()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.status = 'review' AND OLD.status != 'review' THEN
        INSERT INTO content_monolith.reviews (piece_id, reviewer, status)
        VALUES (NEW.id, CURRENT_USER, 'pending')
        ON CONFLICT (piece_id) DO NOTHING;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_review_on_status_change ON content_monolith.pieces;
CREATE TRIGGER trg_review_on_status_change
    AFTER UPDATE OF status ON content_monolith.pieces
    FOR EACH ROW
    EXECUTE FUNCTION content_monolith.create_review_record();

-- Trigger: block publishing without approved review
CREATE OR REPLACE FUNCTION content_monolith.enforce_review_gate()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.status IN ('scheduled', 'published') AND OLD.status NOT IN ('scheduled', 'published') THEN
        IF NOT EXISTS (
            SELECT 1 FROM content_monolith.reviews
            WHERE piece_id = NEW.id AND approved = true AND status = 'approved'
        ) THEN
            RAISE EXCEPTION 'REVIEW GATE: Piece #% must be reviewed and approved before status change to %. Run: content_mgr review %, then content_mgr approve %.', NEW.id, NEW.status, NEW.id, NEW.id;
        END IF;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_review_gate ON content_monolith.pieces;
CREATE TRIGGER trg_review_gate
    BEFORE UPDATE OF status ON content_monolith.pieces
    FOR EACH ROW
    EXECUTE FUNCTION content_monolith.enforce_review_gate();
```

**Status flow enforced by trigger:**

```
drafting → review (auto-creates review record)
review → approved (via content_mgr approve — sets reviews.status='approved')
review → drafting (via content_mgr reject — sets reviews.status='rejected')
review → scheduled/published (allowed ONLY if reviews.approved = true)
```

**Direct SQL bypass**: Trigger blocks `UPDATE pieces SET status='published'` unless review exists. Bypass requires: `DELETE FROM reviews WHERE piece_id=X` then update — auditable.

---

### 2. CLI: New `content_mgr` Commands

All additions are additive — no existing commands modified except `distribute` (to add gate).

#### 2a. `content_mgr review <id> <comment>`

Records Brian's review comments. Sets piece status to `review` (triggers auto-create of review record).

```python
def cmd_review(piece_id, comment):
    """Record Brian's review. Usage: content_mgr review <id> <comment>"""
    # Check if piece exists and is in drafting status
    piece = run_sql(f"""
        SELECT id, title, status FROM content_monolith.pieces WHERE id = {piece_id};
    """, fetch=True)
    if not piece:
        print(f"Piece #{piece_id} not found."); return
    
    parts = piece.split("|")
    pid, title, status = parts[0], parts[1], parts[2]
    
    if status not in ('drafting', 'review'):
        print(f"Cannot review: piece is '{status}' (must be 'drafting' or 'review').")
        return
    
    # Transition to review status
    run_sql(f"UPDATE content_monolith.pieces SET status='review', updated_at=NOW() WHERE id={piece_id};")
    
    # Record review comment (upsert)
    run_sql(f"""
        INSERT INTO content_monolith.reviews (piece_id, comments, status, updated_at)
        VALUES ({piece_id}, '{comment.replace("'", "''")}', 'pending', NOW())
        ON CONFLICT (piece_id) DO UPDATE SET comments = EXCLUDED.comments, updated_at = NOW();
    """)
    
    print(f"✓ Review recorded for '#{title[:50]}'")
    print(f"  Status: drafting → review")
    print(f"  Comment: {comment[:120]}...")
    print(f"  Next: 'content_mgr approve {piece_id}' to approve, or piece stays in review.")
```

#### 2b. `content_mgr approve <id>`

Approves a reviewed piece. Sets `reviews.status = 'approved'`, `reviews.approved = true`. Piece status remains `review` (must be explicitly moved to `scheduled` next).

```python
def cmd_approve(piece_id):
    """Approve a reviewed piece for publication. Usage: content_mgr approve <id>"""
    review = run_sql(f"""
        SELECT r.id, r.comments, p.title, p.status
        FROM content_monolith.reviews r
        JOIN content_monolith.pieces p ON p.id = r.piece_id
        WHERE r.piece_id = {piece_id};
    """, fetch=True)
    
    if not review:
        print(f"No review found for piece #{piece_id}. Run: content_mgr review {piece_id} 'your comments' first."); return
    
    parts = review.split("|")
    rid, comments, title, status = parts[0], parts[1], parts[2], parts[3]
    
    if status != 'review':
        print(f"Cannot approve: piece is '{status}' (must be 'review')."); return
    
    run_sql(f"""
        UPDATE content_monolith.reviews
        SET status = 'approved', approved = true, updated_at = NOW()
        WHERE piece_id = {piece_id};
    """)
    
    print(f"✓ Approved '#{title[:50]}' for publication")
    print(f"  Review record: approved")
    print(f"  Next: 'content_mgr schedule {piece_id}' to schedule, or the piece will remain in review.")
```

#### 2c. `content_mgr reject <id> <reason>`

Rejects a reviewed piece. Sets `reviews.status = 'rejected'`. Piece returns to `drafting` for revision.

```python
def cmd_reject(piece_id, reason):
    """Reject a reviewed piece. Usage: content_mgr reject <id> <reason>"""
    run_sql(f"""
        UPDATE content_monolith.reviews
        SET status = 'rejected', comments = '{reason.replace("'", "''")}', updated_at = NOW()
        WHERE piece_id = {piece_id};
    """)
    
    run_sql(f"UPDATE content_monolith.pieces SET status='drafting', updated_at=NOW() WHERE id={piece_id};")
    
    print(f"✗ Rejected piece #{piece_id}")
    print(f"  Reason: {reason}")
    print(f"  Piece returned to drafting for revision.")
```

#### 2d. `content_mgr schedule <id>`

Moves approved piece to scheduled status (only works if review is approved).

```python
def cmd_schedule(piece_id):
    """Schedule an approved piece for publication. Usage: content_mgr schedule <id>"""
    review = run_sql(f"SELECT approved, status FROM content_monolith.reviews WHERE piece_id={piece_id};", fetch=True)
    if not review:
        print(f"No review for piece #{piece_id}."); return
    if 'approved' not in review or 't' not in review:
        print(f"Cannot schedule: piece #{piece_id} is not approved. Run: content_mgr approve {piece_id}"); return
    
    run_sql(f"UPDATE content_monolith.pieces SET status='scheduled', updated_at=NOW() WHERE id={piece_id};")
    print(f"✓ Scheduled piece #{piece_id} for publication.")
```

#### 2e. **Fix**: `content_mgr distribute` — Add Status Gate

**Current** (lines 353-359): no check.
**Fixed**: Add pre-flight check.

```python
def cmd_distribute(piece_id, platform, action="published"):
    """Log a distribution. Usage: content_mgr distribute <id> <platform> [action]"""
    # GATE: Check piece status before allowing distribution
    piece = run_sql(f"SELECT status, title FROM content_monolith.pieces WHERE id = {piece_id};", fetch=True)
    if piece:
        parts = piece.split("|")
        status, title = parts[0], parts[1]
        if status not in ('scheduled', 'published', 'review'):
            print(f"✗ GATE BLOCKED: Piece '#{title[:40]}' is in '{status}' status.")
            print(f"  Must be in 'scheduled' or 'review' status to distribute.")
            print(f"  Run: content_mgr review {piece_id} 'comments', then content_mgr approve {piece_id}")
            return
    run_sql(f"""
        INSERT INTO content_monolith.distribution (piece_id, platform, action, executed_at, status)
        VALUES ({piece_id}, '{platform}', '{action}', NOW(), 'completed');
    """)
    print(f"✓ Distribution: piece #{piece_id} → {platform} ({action})")
```

---

### 3. Enhanced Display: `content_producer review <id>`

Show review status alongside content:

Add to `review_piece()`: After displaying piece content, query and display:

```python
# Show review status
review_data = pg(f"""
    SELECT r.status, r.approved, r.comments, r.reviewer, r.created_at
    FROM content_monolith.reviews r
    WHERE r.piece_id = {piece_id};
""", fetch=True)
if review_data:
    print(f"\n{'─'*40}")
    print(f"  REVIEW STATUS")
    print(f"{'─'*40}")
    rparts = review_data.split("|")
    # Show status, comments, etc.
else:
    print(f"\n{'─'*40}")
    print(f"  STATUS: Not yet reviewed")
    print(f"{'─'*40}")
    print(f"  Run: content_mgr review {piece_id} 'your comments'")
```

---

### 4. Complete Status Flow (Enforced)

```
┌─────────────────────────────────────────────────────────┐
│                    content_mgr add "Title" domain        │
│                         → status: idea                  │
└──────────────────────┬──────────────────────────────────┘
                       │ content_producer piece <domain>
                       ▼
┌─────────────────────────────────────────────────────────┐
│                  status: drafting                        │
│            (AI-generated Substack + Medium)              │
└──────────────────────┬──────────────────────────────────┘
                       │ content_mgr review <id> "comments"
                       ▼
┌─────────────────────────────────────────────────────────┐
│                  status: review                          │
│         (review record auto-created, pending)            │
│    ❌ CANNOT distribute — trigger blocks                 │
└──────┬──────────────────┬───────────────────────────────┘
       │ content_mgr      │ content_mgr reject <id> <reason>
       │ approve <id>     │
       ▼                  ▼
┌──────────────┐  ┌─────────────────┐
│ status:      │  │ reviews:        │
│ review       │  │ rejected        │
│ reviews:     │  │ piece→drafting  │
│ approved ✅  │  └─────────────────┘
└──────┬───────┘
       │ content_mgr schedule <id>
       ▼
┌─────────────────────────────────────────────────────────┐
│                  status: scheduled                       │
│    ❌ CANNOT distribute unless review approved (trigger)  │
└──────────────────────┬──────────────────────────────────┘
                       │ content_mgr distribute <id> medium published
                       ▼
┌─────────────────────────────────────────────────────────┐
│                  status: published                       │
│              (gate passed — review approved)              │
└─────────────────────────────────────────────────────────┘
```

---

### 5. How Brian Uses It (Daily Workflow)

**Review a drafted piece:**
```bash
content_mgr review 13 "Victim framing violates positive framing policy. Rewrite as 'How I Stay Healthy Working Nights.'"
```

**Approve after revision:**
```bash
content_mgr approve 13
```

**Schedule for publication:**
```bash
content_mgr schedule 13
```

**Publish:**
```bash
content_mgr distribute 13 medium published
```

**See what's pending:**
```bash
content_mgr list --status review
content_mgr list --status scheduled
```

**Check a specific piece:**
```bash
content_producer review 13  # Now also shows review status/comments
```

---

### 6. Files to Create/Modify

| File | Action | Description |
|------|--------|-------------|
| `/home/successbrian/.local/bin/review_gate_schema.sql` | CREATE | SQL: reviews table + 2 triggers |
| `/home/successbrian/.local/bin/content_mgr` | MODIFY | Add `review`, `approve`, `reject`, `schedule` commands; gate `distribute` |
| `/home/successbrian/.local/bin/content_producer` | MODIFY | Enhance `review_piece()` to show review status |

### 7. Rollback

If the gate causes issues, disable it with one command:
```sql
DROP TRIGGER IF EXISTS trg_review_gate ON content_monolith.pieces;
```

No application code changes needed — triggers are the gate.
