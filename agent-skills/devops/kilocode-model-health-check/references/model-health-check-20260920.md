# KiloCode Model Health Check — Sep 20, 2026

## Results
- **OK: 2/15** (nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free, kilo-auto/free)
- **BAD_RESPONSE: 3** (nemotron-3-ultra-550b-a55b, nemotron-3-super-120b-a12b, step-3.7-flash)
- **ERROR: 8** (minimax-m3, minimax-m2.7, inkling, kat-coder, tencent/hy3, kilo-auto/balanced, kilo-auto/efficient, kilo-auto/frontier)
- **EXCEPTION: 2** (north-mini-code, dots-3-note-preview)

## Delta vs Sep 18 (previous run)
| Model | Sep 18 | Sep 20 | Change |
|-------|--------|--------|--------|
| kilo-auto/free | EXCEPTION | OK | **IMPROVEMENT** |
| All others | unchanged | unchanged | none |

**No GOOD→BAD transitions.** Zero new failures, no new fallbacks triggered, no new provider down.

## AnythingLLM Push
- **DB path**: `/home/successbrian/anything-llm/server/storage/anythingllm.db` (NOT `/home/successbrian/anything-llm/storage/anythingllm.db` — that path has no `workspaces` table)
- **Workspace**: sbos-tools-services (ID: 25)
- **Doc ID**: `model-health-20260920-0004`
- **DB row**: 83922
- **File**: `/home/successbrian/anything-llm/storage/documents/custom-documents/model-health-20260920-0004.json`
- **Verification**: Both DB row and file confirmed present

## Key Learning: AnythingLLM DB Path
The skill `anythingllm-knowledge-base` documents the DB path as `/home/successbrian/anything-llm/storage/anythingllm.db`, but this database has no `workspaces` table. The correct database is `/home/successbrian/anything-llm/server/storage/anythingllm.db`. This discrepancy caused a failed push attempt on this date. The skill needs updating to reflect the correct path.

## Delivery
[kilocode-model-health-check] → Delta-only delivery → [SILENT] to Brian (no degradation)
