# Cycle 82 Notes — Aug 25, 2026

## Result
- **11 clean net-new** (DB people 1755 → 1776 raw; 10 invalidated post-review → net +11).
  Emails 1735 → 1758. Clean IDs: 268477661-662 (harvest 1), 268478030-041 (harvest 2, minus 3 invalid).
- Every clean person has primary_email + emails row (verified 13 email rows for 11 clean ids —
  2 have secondary emails from same-person merges).

## Method
Two-stage harvest:
1. **Commits-API harvest** (`/tmp/options_harvest.py`): 6 angles via search API + commits API.
   Hit core-API rate limit fast (13/60 → exhausted). Only 3 inserted, 1 invalidated
   (scott.zeitner@alaskaair.com = non-finance corp + name-reversal bug). Kept Daniel Wahnich
   (gex-engine) + Aaryan Rawat (kuwala vol-surface). Both flipped 'new'→'enriched' by live loop.
2. **Clone harvest** (`/tmp/opt82_harvest.py`, PRIMARY method): 6 angles
   (`gamma exposure options`/`unusual options activity`/`option chain api`/
   `volatility surface python`/`max pain options`/`0dte options`) p1+p2 → 40 repos cloned
   (`--filter=blob:none --no-checkout --depth 60`, zero core-API cost) → 28 candidates after
   email dedup → 12 inserted → 3 invalidated post-review (2 same-person dups merged, 1 garbage name).

## Clean net-new (11)
| Name | Email | Repo |
|------|-------|------|
| Daniel Wahnich | cogitoergosum143@gmail.com | manfromnowhere143/gex-engine |
| Aaryan Rawat | aaryan28rwt@gmail.com | Grevix/kuwala (vol surfaces, 2.6M IV ops/sec) |
| Simon Lin | simonlin0423@gmail.com | simonlin1212/global-stock-data (CBOE options+Greeks, 1490*) |
| Daniel Ratke | ratke@auralispartners.com | cutemarkets/cutemarkets-typescript (options SDK) + whodis@instancedev.com secondary |
| Christopher Regan | cregan1@kennesaw.edu | iAmGiG/gex-llm-patterns |
| Asad Idrees | asadidrees70@gmail.com | asad70/Options-Max-Pain-Calculator |
| Igor Sazonov | sovletig@gmail.com | tigusigalpa/coinglass-php (options/futures SDK) |
| Moses Schindler | mathslayer4444@gmail.com | Buzzfund/UnusualOptions |
| Anurag Roy | anurag@2pirad.com | anurag-roy/all-option-chain + anuragroy@duck.com secondary |
| Zachary Zulanas | zzulanas@gmail.com | zzulanas/quantdata-mcp (GEX/DEX/max-pain MCP) |
| Advait Darbare | advait.darbare9@gmail.com | AdvaitDarbare/MCP_StockAssistant (options chain MCP) |

## Post-review actions (10 invalidated)
- **6 opt75-reserve garbage** (IDs 268476998-003): drained from `/tmp/opt75_reserves.json`
  BEFORE repo-relevance filter existed — NextDayMoodPrediction/meow-meow-hood/super-arrow
  token collisions. Neutralized: `status='invalid'` + email suffix `::invalid-garbage`.
  **LESSON: drain script had NO repo-name relevance filter — added `is_repo_relevant()` to
  `drain_netnew_reserves.py` so reserves are post-reviewed too.**
- **scott.zeitner@alaskaair.com** (268477660): non-finance corp (Alaska Airlines) + name
  reversed to "zeitner scott" by recover_name. Invalidated. **Added alaskaair.com to blocklist.**
- **Daniel Ratke dup** (268478032): same person as 268478031 (2 emails). Merged → 1 person +
  secondary email row, dup invalidated `::merged-dup`.
- **Anurag Roy dup** (268478039): same person as 268478038 (2 emails). Merged same way.
- **Jpp Programacion** (268478034): initials "Jpp" + Spanish "Programacion" (=programming)
  non-surname. Invalidated `::invalid-garbage-name`.

## Key findings / pitfalls
- **Core API is the bottleneck for commits-API harvest.** 13/60 remaining at start, exhausted
  after ~10 repos. Clone-based harvest (`--filter=blob:none --no-checkout`) bypasses core API
  entirely — ALWAYS prefer clone harvest. Commits-API harvest only viable right after rate reset.
- **`recover_name()` first.last reversal bug:** `scott.zeitner@alaskaair.com` → "zeitner scott"
  (reversed). The function assumed last.first order. For `first.last@corp.com` patterns where
  git name is a handle, default to first.last order (most common), NOT last.first. Fixed in
  clone harvester; the drain script's `recover_name_from_email` still has last.first bias —
  only apply last.first swap when email local-part is KNOWN to be last.first (rare).
- **MCP-server repos are a fresh angle:** `quantdata-mcp`, `MCP_StockAssistant`,
  `Indian-Option-MCP`, `gex-llm-patterns` — MCP (Model Context Protocol) servers for options
  data are a 2026 phenomenon, mostly individual devs with personal emails. Add `options mcp`
  / `mcp options` / `gex mcp` to future angles.
- **Same-person multi-email still common** (~2/12 this cycle). ALWAYS check if two candidate
  emails share a repo + name before inserting as separate people.
- **`global-stock-data` (1490*) is a high-value repo** — Simon Lin's CBOE options+Greeks+0DTE
  dataset for AI coding assistants. Strong prospect.

## Next cycle
MCP-server angle is fresh — rotate: `options mcp`, `mcp options server`, `gex mcp`,
`options data mcp`, `trading mcp`. Continue clone harvest on: `gamma exposure` p3,
`unusual options activity` p3, `option chain` p3, `0dte` p2, `max pain` p2,
`vix options` p2, `dealer gamma`, `options flow`. Re-sweep `awesome-quant` (accreting).
Core API resets hourly — schedule commits-API harvest right after reset if needed, but
clone harvest is the workhorse.
