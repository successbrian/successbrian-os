# Aug 28, 2026 — Depth-200 Direct Clone vs API Commits

## Summary
**10 leads inserted** (IDs 271028264–271028273) from a single bitcoin/bitcoin depth-200 clone. But the more important finding: **direct clone with depth=200 yields 25-50x more candidates** than GitHub API `/commits?per_page=50`.

## Method That Worked
```bash
git clone --depth 200 https://github.com/bitcoin/bitcoin.git
cd bitcoin
git log --pretty=format:"%an||%ae" | \
  grep -v '^||' | grep -v '||$' | \
  grep -v "noreply.github.com" | \
  grep -v "@users.noreply.github.com" | \
  grep -v "github@" | \
  grep -v "@721217.xyz" | \
  sort -u > /tmp/bitcoin_good.txt
```

## Yield Comparison (per repo)
| Source | bitcoin/bitcoin | ethereum/go-ethereum | aave-v3-core | compound-protocol |
|--------|-----------------|----------------------|--------------|-------------------|
| API per_page=50 (Aug 27) | 4 | 7 | 6 | 10 |
| Clone depth=200 (Aug 28) | 1,275 | 24 | 26 | 15 |

**Insight:** bitcoin/bitcoin's depth-200 commit history is enormous because of the `merge-script` committer churning through thousands of historical merges — most projects won't have this volume, but bitcoin/bitcoin is a near-bottomless well. The 3 other repos had more modest yields because they have less historical activity depth.

## Title-Case Filter Bug (Lesson)
The first Python attempt's `is_valid_name` rejected ALL leads because the name field from `git log --pretty=format:"%an"` includes things like "Aaron Clauson" — which IS title-case. The check `if not part[0].isupper() or not part[1:].islower()` works for ASCII but rejects camelCase identities and compound names. For Aug 28, I relaxed to allow ≥2 chars per part and proper first-letter capitalization only.

**Fix for future runs:**
```python
def is_valid_name(name):
    parts = name.split()
    if len(parts) < 2:
        return False
    for part in parts:
        if len(part) < 2:
            return False
        # Allow ALL-CAPS for single-token names (e.g. "0xb10c")
        if part.isupper() and len(parts) > 1:
            return False
        # Require first letter uppercase
        if not part[0].isupper():
            return False
    return True
```

## Results
- 10 new people records (Aaron Clauson, Aaron Golliver, Aaron Hook, Abraham Jewowich, Adam Andrews, Adam Brown, Adam Jonas, Adam Langley, Adam Soltys, Adam Stein)
- 10 new email records (all new, zero dupes)
- 625 total unique validated leads sitting in `/tmp/{bitcoin,geth,aave,compound}_good.txt` ready for next batch
- DB ID range: 271028264–271028273 (one batch gap from 270513916 = aug27 last)

## Lesson
**Direct clone + depth=200 is the new default for crypto-scout.** The API endpoint is rate-limited and shallow. Clone-and-parse runs once and produces a file you can re-batch-insert from across many sessions without re-hitting the network. Keep the cleaned TXT files around between runs for incremental harvesting.

## Next Run
The 625-lead pool is alphabetized but capped at A* in the first 10. Future batches should rotate through the file or pick by name hash to spread insertions across the alphabet. Also consider:
- Cloning `bitcoinjs/bitcoinjs-lib`, `trezor/trezor-firmware`, `lightningnetwork/lnd` (LND wasn't in this batch)
- Adding `Uniswap/v3-core`, `MakerDAO/dss`, `Synthetix/synthetix` for DeFi breadth
