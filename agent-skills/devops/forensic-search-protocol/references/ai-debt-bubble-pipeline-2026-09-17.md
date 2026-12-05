# AI Debt Bubble Discovery-to-Mining Pipeline — Sep 17, 2026

## Overview
Deployed the AI Debt Bubble Discovery-to-Mining pipeline per user spec using **existing forensic search infrastructure** (no new services). Architecture:

```
VaultScout (intel_sources DB) → SovereignMiner (SearXNG) → ForensicAuditor (forensic_search_agent_v2) → 85% Convergence Gate → Brief → intel_daily_evaluation + Obsidian sync
```

## Components (All Reused)

| Component | Source | Role |
|-----------|--------|------|
| ForensicSearchAgent | `forensic_search_agent_v2.py` | Core miner + auditor |
| SearXNG | Node Zero (100.118.196.66:8891) | Zero-cost search |
| Intel Tables | `ecosystem_central.public.intel_*` | Source vault + output |
| AnythingLLM | K11-Alpha:3000 | RAG workspace (ai-agency) |
| Cron | `ai-debt-bubble-daily` (6 AM) | Daily execution |

## Pipeline Code
**Main:** `/home/successbrian/ai_debt_bubble_discovery.py`
- 18 queries targeting financial mechanics (CAPEX, debt issuance, credit risk, server cancellations, GPU delays, semiconductor supply chain, M&A, REITs, CLOs)
- Signal markers expanded with 35+ financial keywords
- Domain authority boosted for 32 verified financial sources
- Convergence gate: 85% (HIGH confidence + financial signals)

## Forensic Auditor Configuration (from forensic_search_agent_v2)

```python
VERIFIED_FINANCIAL_SOURCES = {
    "bloomberg.com", "reuters.com", "ft.com", "wsj.com", "sec.gov",
    "fred.stlouisfed.org", "treasury.gov", "bis.org", "imf.org",
    "federalreserve.gov", "ecb.europa.eu", "bankofengland.co.uk",
    "seekingalpha.com", "morningstar.com", "moody's.com",
    "standardandpoors.com", "fitchratings.com", "risk.net",
    "thebanker.com", "finextra.com", "theblock.co", "investing.com",
    "coindesk.com", "decrypt.co", "cointelegraph.com",
}

# Confidence logic:
# HIGH if (verified domain AND score ≥ 5) OR (financial signals AND score ≥ 6) OR (score ≥ 7)
# MEDIUM if score ≥ 4
# LOW otherwise
```

## Current Status (Sep 17)
- **SearXNG:** ✅ Accessible at `http://localhost:8891/search`
- **Cron:** ✅ Scheduled daily at 6 AM (`ai-debt-bubble-daily`)
- **DB Permissions:** ✅ `memory_writer` → `intel_daily_evaluation`
- **Brief Output:** ✅ Generated at `/home/successbrian/ai_debt_briefs/`
- **Convergence:** 0.0% (SearXNG returns generic AI content, not financial analysis)
- **Failure Log:** Ready at `/home/successbrian/ai_debt_briefs/failure_trajectory.log`

## Convergence Optimization Needed
Current scores too low (1.4-2.0 vs 7.0 threshold). Need:
1. **Lower threshold** for financial sources (adjust from 7.0 → 5.0 for verified)
2. **Add financial domains** to SearXNG engine preferences
3. **Tune signal density** weights for financial keywords
4. **Consider Exa AI** for Scout phase (requires API key)

## Files
- `/home/successbrian/ai_debt_bubble_discovery.py` — Main pipeline
- `/home/successbrian/ai_debt_briefs/` — Output directory
- Cron job: `ai-debt-bubble-daily` (6 AM daily)

## Integration with Forensic Search Protocol
This pipeline **embeds the Scout-to-Miner pattern**:
- **Scout:** Intel sources DB (verified financial sources)
- **Miner:** SearXNG restricted to verified domains
- **Auditor:** ForensicSearchAgent with 85% gate
- **Output:** Structured brief → Intel tables + AnythingLLM + Obsidian

The forensic-search-protocol skill's `forensic_search_agent_v2.py` IS the auditor — no separate component needed.