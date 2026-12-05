# Aug 29 HN Sweep Cycle

## Approach
Ran `credit_scout_sweep.py` — the PRIMARY (highest-yield) HN method combining:
1. Email-phrase search (RELEVANCE sort, 1-year window, 100 hits/page × 12 phrases)
2. Email-phrase search (RECENCY sort, 30-day window, 100 hits/page × 12 phrases)
3. "Who wants to be hired" / SEEKING WORK / "ask hn who is hiring" threads

1,678 unique HN authors collected → profile-checked via Firebase API → email
extracted from `about` field (deobfuscated) or comment text → validated, deduped, inserted.

## Results
- 1,678 total unique authors processed
- 1,924,633 existing emails pre-loaded (partial due to 120s timeout — per-candidate
  indexed lookup in `insert()` is the authoritative dedup)
- 3 new leads inserted (ids 277818527, 277818567, 277818630)
- 1,675 skipped (already in DB or filtered/rejected)

## Inserted (ids 277818527, 567, 630)
```
277818527  Genetyczny Belfer   genetyczny.belfer@gmail.com      [recency/my email is]
277818567  Peter Sherman       peter.d.sherman@gmail.com        [recency/contact me at]
277818630  Hash Ipv            david@hicks.id.au                [recency/reach out to me]
```

## Saturation Confirmation
- HN comment-phrase v3 scouter run **0/10** — all 10 candidate emails already in DB.
- HN comment-phrase search is **fully saturated**. Only the 30-day recency sweep
  catches a trickle (2–3 new per run).
- Show HN + GitHub fallback: 0/45 clean (role-prefix emails, SKIP_DOMAINs, bad names).

## Recommendation
- **HN sweep**: keep running as supplementary (catches 2–3 HN founders per sweep).
- **Primary focus**: GitHub repo-mining (follow-up harvest + fresh banks).
- The `credit_scout_sweep.py` method remains in the rotation but is NOT the primary
  source anymore — see `saturation-pivot-guidance-aug29.md`.
