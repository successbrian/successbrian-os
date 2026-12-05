# Cycle #1178 SQL Filter Divergence (Sep 18 2026)

## Issue
When cycle1178 scripts were prepared, the workspace version received email blocklist updates that the gotbackup version did not.

## Divergence

| Filter Component | Workspace Version | Gotbackup Version |
|-----------------|-------------------|-------------------|
| ymail block | ✅ Present | ❌ Missing |
| charter.net block | ✅ Present | ❌ Missing |
| Core free-email regex | att).com$ | att).com$ (identical) |

## Discovery Context
- Cycle #1178 run log (Sep 5) noted: "charter.net should be added to SQL_FREE_EMAIL_FILTER for future cycles"
- Workspace version of cycle1178 was updated accordingly (added ymail + charter.net as separate alternation)
- Gotbackup version of cycle1178 was NOT updated — retains cycle1177-era filter
- **This cycle (Sep 18) ran cycle1177 where BOTH versions matched** — no divergence, filter fix from Sep 16 holding

## Risk
If cycle1178 gets scheduled and runs the workspace version, it will have stricter filtering (ymail + charter blocked) vs the gotbackup version. The workspace version is more conservative (better) but the divergence means results are not reproducible across script locations.

## Fix Required
When cycle1178 runs:
1. Verify SQL_FREE_EMAIL_FILTER is identical in BOTH `/home/agents/workspace/cycle1178_find_apply.py` AND `/home/successbrian/gotbackup-agent-output/cycle1178_find_apply.py`
2. The workspace version's ymail+charter additions should be propagated to the gotbackup version
3. OR: decide which version is canonical and align both to it

## Lesson
Asymmetric filter updates are a NEW divergence risk distinct from three-version fragmentation. After any filter change, verify the FULL regex content across all script copies — not just that both are non-empty.