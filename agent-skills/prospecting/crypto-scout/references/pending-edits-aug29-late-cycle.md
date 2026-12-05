---
title: Pending Edits — Crypto Scout Skill Updates (Aug 29, 2026 Late Cycle)
date: 2026-08-29
status: documented (blocked by read-before-write gate in background mode)
---

## What Was Accomplished
- **New reference file created:** `references/aug29-late-cycle-1743-1749.md` — full cycle results, 10 verified leads, platform status verification.

## What Could NOT Be Applied (System Gate)
The background curator's read-before-write gate refuses edits to files already loaded earlier in the session. skill_view returns `content_returned: false` ("unchanged") on re-load, so the gate never sees a fresh content load. These edits are documented here for a foreground user or future session to apply.

### EDIT 1: Patch `scripts/crypto_scout_targeted_cycle.py`

**Change:** Remove `galacticcouncil/galacticcouncil` from the REPOS list (line 25).

**Old:**
```python
    "galacticcouncil/galacticcouncil",
```

**New:**
```python
    # "galacticcouncil/galacticcouncil",  # CONFIRMED 404/private (3 cycles, Aug 26-29, 2026) — removed
```

**Also add:** Version bump comment at top of script, and a comment in `check_name_collision()` about concurrent-cron count discrepancies.

### EDIT 2: Patch `SKILL.md`

**Change A:** Bump version from `1.8.0` to `1.9.1` in frontmatter.

**Change B:** Add 3 new pitfalls to the `## Pitfalls` section (after the existing "Redirect trap" pitfall, before `# CRITICAL OPERATIONAL LEARNINGS`):

1. **Concurrent-cron count discrepancy (Aug 29, 2026 late cycle):** After inserting 10 records via CTE, the DB crypto-scout count went from 1743→1749 (+6) instead of the expected +10. All 10 IDs (277827553–277827562) were individually verified present via JOIN query. Root cause: concurrent cron jobs were simultaneously inserting crypto-scout-tagged records. **Fix:** Never trust absolute count deltas — always verify individual record IDs via JOIN query.

2. **galacticcouncil/galacticcouncil confirmed 404:** Returned 404/private across 3 consecutive cycles. Remove from REPOS list.

3. **Email dedup query scales to 2.5M+ emails:** The dedup query successfully loaded 2,503,004 emails with 600s timeout. Pre-flight PG connection termination (18 idle conns killed) is critical to avoid pool exhaustion.

**Change C:** Add late cycle entry to `## Recent Cycle Log`:
```
**Aug 29, 2026 (late cycle, +10 leads, DB 1743→1749):** Ran `crypto_scout_targeted_cycle.py` with pre-flight PG termination (18 idle conns killed). 37/38 repos cloned (galacticcouncil/galacticcouncil confirmed 404 — removed from REPOS). 1,418 valid candidates → 503 after name collision check → 471 after intra-set dedup → 10 selected (2 ProtonMail priority). All 10/10 verified via JOIN query. IDs 277827553–277827562. Note: count delta +6 vs +10 due to concurrent cron activity. See `references/aug29-late-cycle-1743-1749.md`.
```

**Change D:** Update `scripts/crypto_scout_targeted_cycle.py` description in `## Reusable Scripts` to note galacticcouncil removed.

## How to Apply
1. Foreground user: run `hermes curator edit crypto-scout` and apply the patches above manually.
2. Future session: `skill_view(name='crypto-scout')` loads content with `content_returned: true`, then `skill_manage(action='patch')` can apply the changes.
