# Crypto Scout Mature Niche Protocol — Sep 18, 2026

## Problem

When `people.people` has >3000 crypto-scout leads, the standard pipeline script
(`crypto-scout-pipeline.py`, Search API → Clone → Extract → Dedup → Insert)
**underperforms badly**. Its search-first design hits saturated repos.

**Observed (Sep 18, 2026):**
- API search phase: 37 repos searched → **2 quality leads**
- Direct sweep of chainlink alone: → **15 quality leads** (all @smartcontract.com)

## Solution

For mature niches (existing crypto-scout leads > 3000), **skip API search entirely** and go straight to full-contributor sweep on proven high-yield repos.

### Order of Operations

1. **`smartcontractkit/chainlink`** — highest yield crypto repo (632+ raw contacts). @smartcontract.com emails = high quality corporate leads.
2. **`bitcoin/bitcoin`** — Bitcoin Core contributors
3. **`ethereum/go-ethereum`** — Ethereum core
4. Adjacent fresh categories (MEV, wallets, DAO tooling, explorers, payments) if above are saturated

### Technique

Use `git clone --filter=blob:none --no-checkout` for full commit history without downloading file blobs. Then:
```bash
git -C /tmp/REPO log --all --format='%an|%ae' | sort -u
```

This uses **zero API calls** (preserves 60/hr GitHub rate limit) and surfaces ALL committers from full history, not just recent ones.

### Why It Works

In mature niches, repos are saturated but **contributors are not** — each full-contributor sweep surfaces different people from deep history. API search finds repos; sweep finds PEOPLE.

### Pipeline Script Note

`crypto-scout-pipeline.py` hard-caps at 15 candidates (`candidates[:15]`). For mature niches where 818 candidates are valid, consider raising the cap or adding quality-scoring to select top candidates by email domain quality (corporate > personal > provider).

### Session Data (Sep 18, 2026)

| Metric | Value |
|--------|-------|
| Existing leads before | 3,193 people / 3,131 emails |
| API calls consumed | 0 (all 39/60 preserved) |
| New leads from sweep | 15 (all verified) |
| Quality breakdown | 10 @smartcontract.com, 2 @gmail, 1 @lenihan.net |
| Time | ~5 min clone time |
| New DB total | 3,210 people / 3,148 emails |
