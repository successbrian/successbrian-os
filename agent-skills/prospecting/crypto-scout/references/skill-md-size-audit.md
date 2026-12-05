# SKILL.md Size Audit & Patch Plan (Aug 28, 2026)

## Problem
`crypto-scout/SKILL.md` is **100,385 chars** (limit 100,000). Direct `patch` writes are rejected with "size limit" error. Only `write_file` (full rewrite) or new support files work.

## Top Heavy Sections (truncated in cached view)
1. **CRITICAL OPERATIONAL LEARNINGS** (~700 chars, 6 lines) — needs v1.4 addendum
2. **Session References** (~400 chars, 2 lines) — needs aug28 pointer
3. **DB Insertion Pattern** (~1200 chars) — needs single-shot variant
4. **Recent Cycle Log** (very large, 100+) — candidate for `references/cycle-history.md` extraction
5. **Proven Repo Query Banks** (~600 chars) — needs chainlink retire note
6. **Session Productivity Benchmarks** (~300 chars) — already references `cycle-history.md`

## Patches That Need To Land (Aug 28 Learnings)
The session reference file (`references/aug28-session.md`) already contains the full content. The SKILL.md only needs minimal pointer patches. Since direct patch is blocked by size, the cleaner fix is to:

1. **Move Recent Cycle Log to `references/recent-cycles.md`** — frees ~3-5K chars from SKILL.md
2. **Then patch SKILL.md** to add the aug28 reference pointer
3. **Update Proven Repo Query Banks** — drop chainlink (auth-failed Aug 28), add compound/cosmos/go-ethereum confirmations
4. **Add "Single-Shot Email Insert" subsection** under DB Insertion Pattern

## Operational Learnings Captured (v1.4.0)
All already written to `references/aug28-session.md`:
- GitHub API anon rate-limit (hard block, confirmed on `69.180.172.57`)
- IN-clause dedup pattern (replaces broken GROUP BY dump)
- Single-shot email insert (no `currval` race)
- extra_data provenance (repo + topic + raw_name)
- chainlink repo retired (auth-required)
- New repo candidates: solana, osmosis, curve, synthetix, lido, arbitrum, optimism
- "Lint Action" handle-as-name heuristic edge case

## Patches Deferred
Frontmatter was already updated by the first successful `patch` (description + version: 1.3.0 → 1.4.0). Body content updates will be done in a future session when SKILL.md can be slimmed below the 100K cap.
