# Crypto Scout Session — Sep 19, 2026

## Context
Reddit 403, Twitter 401, YouTube 404 (all dead). GitHub API rate-limited (0/60 remaining).
Switched to Direct Clone Technique exclusively.

## Key Finding: Full-Contributor Sweep vs Depth Increase

| Technique | Repo | Raw | Unique | Quality (score≥2) |
|-----------|------|-----|--------|-------------------|
| `--filter=blob:none --no-checkout` | 0xSequence/sequence.js | 3,160 | 33 | **21** |
| Depth-50 clone | ethereum/EIPs | 50 | 9 | 6 |
| Depth-200 clone | noir-lang/noir | 200 | 1 | 1 |
| Depth-50 clone | rotki/rotki | 50 | 3 | 1 |
| Depth-50 clone | wallet-standard/wallet-standard | 732 | 6 | 1 |

**For mature repos already mined at depth 50, `--filter=blob:none --no-checkout` dramatically outperforms incremental depth increases.** 19 new leads inserted (DB: 3220→3239 people, 3190→3209 emails).

## High-Yield Repos for Crypto Prospecting (Sep 19)
1. `0xSequence/sequence.js` — wallet/SDK infrastructure, Polygon ecosystem (21 quality leads)
2. `ethereum/EIPs` — Ethereum standards, EIP editors/reviewers (6 quality leads)
3. `noir-lang/noir` — ZK language (1 quality lead, Ary Borenszweig)
4. `rotki/rotki` — portfolio tracking (1 quality lead)
5. `wallet-standard/wallet-standard` — wallet standard (1 quality lead)

## Inserted Leads (19 total)
- 0xSequence/sequence.js: Matt Rintoul, Patryk Kalinowski, Taylan Pince, Corban Riley, Shun Kakinoki, Michael Standen, David Sedlacek, Tomasz Dysinski, Peter Kieltyka, Ari Lotter, Ahmet Yigiter, Alexander Kolberg, Tolgahan Arikan, Vojtech Vitek, Ignacio Mazzara
- ethereum/EIPs: Chris Hunter (Coinbase), Alex Stokes, Tamaghna Choudhuri
- noir-lang/noir: Ary Borenszweig
