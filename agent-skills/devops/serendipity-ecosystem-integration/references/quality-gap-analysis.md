# Serendipity Mini-Dig Quality Gap Analysis (Sep 4, 2026)

## Executive Summary

The serendipity mini-dig system is **operational end-to-end** (capture → schedule → dig → integrate → broadcast) but produces **low-quality findings**. The `multi_source_intel.py` gatherer does NOT delegate to AI models despite the skill spec claiming "Model Routing: Gemini → Grok/Kimi → DeepSeek." All findings are Wikipedia summaries + BLM URL fallback strings.

## Evidence

### 1. Model label is hardcoded — no actual model delegation

**File:** `mini_deep_dig_runner.py`, line 281:
```python
store_round(dig_id, round_number, questions, answers, key_findings, next_questions, "multi_source")
```
The `model_used` column is **always** "multi_source" — no round uses Gemini, Grok, Kimi, or DeepSeek.

The `gather_live_intel()` function calls `gather_multi_source_intel()` from `multi_source_intel.py`, which only does HTTP requests to Wikipedia/SEC/BLM/USPS. No LLM is invoked for analysis or synthesis.

### 2. The extractor LLM is a stub

**File:** `serendipity_extractor.py`, lines 108-113:
```python
def extract_side_findings_with_llm(prompt: str) -> List[Dict]:
    # For now, return empty - real implementation delegates to model
    print("[extractor] LLM extraction not yet wired - returning empty")
    return []
```
No SearXNG results have ever been auto-captured. All 16 captures in `serendipity_captures` originated from test/manual sources (`e2e_test:serendipity_live`, `test:websearch4`, `test:manual`, etc.).

### 3. BLM data extraction only works with serial numbers

**File:** `multi_source_intel.py`, `fetch_blm_claim_data()` (lines 194-251):
- Extracts serial number via regex from the query string
- If no serial number found → returns a **search URL string**, not actual claim data
- For "Abandoned copper-gold mine in Butte, Montana" (dig #27) — no serial → just a URL string

### 4. Butte copper-gold mine dig (#27) — 7.6s, zero value

- Completed in **7.6 seconds** for 4 rounds (created 20:46:26, completed 20:46:34)
- All 4 rounds returned **identical** key_findings:
  - Wikipedia article on "Butte, Montana" (city profile, 1888 mining output)
  - "Ghost Adventures" TV show description (paranormal documentary)
  - "Gold is a chemical element; its chemical symbol is Au..." (Wikipedia commodity article)
  - BLM search URL string (no actual claim data)
- `revenue_potential` = `none`
- `actionable_insights` = `["info: No clear action items - findings are informational"]`
- No ownership data, no reopening analysis, no deal mechanics

### 5. Keyword matching is too loose

In `gather_multi_source_intel()` (lines 1161-1180), question-to-finding matching uses `extract_keywords()` on the question text, then matches against `all_findings` with simple substring matching. This pulls irrelevant Wikipedia sentences — e.g., "Ghost Adventures" matched a question about "current legal/operational status" because both contain the keyword "adventures" or similar.

### 6. Revenue potential assessment is crude

In `mini_deep_dig_runner.py`, `assess_revenue_potential()` (lines 340-365):
- Looks for `$` in combined findings + keywords like 'deal', 'option', 'royalty'
- The Butte dig contained "$23 million" (1888 historical output) but keyword filter didn't match 'per'/'transaction'/'broker' → returned 'low'
- No actual deal size analysis, no per-transaction math

### 7. Commodity price noise

5 separate digs were created for "Current price of gold per ounce in USD" — these are commodity price checks captured as side-findings and processed as full deep digs. They produce trivial Wikipedia content about gold as a chemical element.

### 8. Orphaned captures

2 captures (#7 "Active BLM gold claim near Yuma", #8 "Forgotten patent US 7,234,567") have `status='completed'` but no associated `mini_deep_digs` record — they were closed without analysis.

## Quality Indicator: Dig Duration

| Dig | Duration | Assessment |
|-----|----------|------------|
| #27 Butte mine (deep) | 7.6s | **Failed** — no real data fetched |
| #21 Yuma BLM claim (deep) | 15.3s | **Failed** — no real data fetched |
| #15 Lithium Nevada (deep) | 8.0s | **Failed** — no real data fetched |
| #14 Yuma gold mine (deep) | 18.3s | **Failed** — no real data fetched |
| #13 Gold spot price (deep) | 195.9s | Mixed — took longer but still Wikipedia-only |
| #7 Patent (deep) | 22.4s | Marginally better but still Wikipedia-heavy |

**Threshold:** Any DEEP dig (4 rounds) completing in <15 seconds indicates the intel gatherer returned cached/generic content without fetching real data. A proper deep dig with model delegation should take 1-2 minutes per round minimum.

## Required Fixes

1. **Wire AI model delegation**: `gather_multi_source_intel()` should delegate analysis to Gemini (R1-2), Grok/Kimi (R3), DeepSeek (R4) via A2A or kilocode gateway
2. **Wire the extractor LLM**: `extract_side_findings_with_llm()` should call a real model via A2A
3. **Improve BLM extraction**: Search by location + commodity when no serial number is available
4. **Add Wikipedia trust filtering**: Per `deep-research-methodology` skill, Wikipedia should have LOW trust for professional/intellectual queries
5. **Filter commodity price captures**: "Current price of X" should not be captured as side-findings
6. **Fix revenue assessment**: Use actual deal size analysis, not keyword matching