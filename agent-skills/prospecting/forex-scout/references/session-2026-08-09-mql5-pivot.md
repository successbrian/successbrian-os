# Forex Scout Session — Aug 9, 2026 (MQL5 Pivot — Topic Page Discovery)

## Summary
- Strategy: Browser-scraped `github.com/topics/metatrader5` (543 repos) for fresh MQL5/C# repos
- 11 repos identified as NOT in the 40-repo catalog; 7 cloned with real code
- 8 new prospects found (DB IDs: 234965456–234965463)
- 4 repos were HTML-only empty clones — waste of clone time
- GitHub API: 0 calls (rate limit was 4/60 — intentionally avoided)

## New Repos Discovered

### Productive (yielded real emails)
| Repo | Stars | Language | Prospect | Email |
|------|-------|----------|----------|-------|
| `vdemydiuk/mtapi` | 683 | C# | Viacheslav Demydiuk | vdemydiuk@gmail.com |
| `gmag11/MetaTrader5-Docker` | 374 | Shell | Germán Martín | github@gmartin.net |
| `Joaopeuko/Mql5-Python-Integration` | 208 | Python | Joao Paulo Euko | joaopeuko@gmail.com |
| `landim32/LadinoBot` | 201 | MQL5 | Juan Quinche | juan.quinche@hotmail.com |
| `landim32/LadinoBot` | 201 | MQL5 | Rodrigo Landim Carneiro | rodrigo.carneiro@benner.com.br |
| `francomascareloai/EA_SCALPER_XAUUSD` | 183 | MQL5 | Franco Mascarelo | francomascareloai@gmail.com |
| `jimtin/algorithmic_trading_bot` | 156 | Python | James Hinton | jameshin84@gmail.com |
| `ejtraderLabs/Metatrader5-Docker` | 163 | MQL5 | Emerson Pedroso | emerson@bitcoinnano.org |

### Dry Holes
| Repo | Stars | Reason |
|------|-------|--------|
| `geraked/metatrader5` | 590 | Handles "Geraked"/"Rabist" only, no real names |
| `nefijpalide-droid/Forex-Alpha-Scalper-MT5-MT4` | 165 | HTML-only — empty clone (no real code) |
| `youcefito/mt5-quiet-automata` | 157 | HTML-only — empty clone |
| `ajayprabhuraj/institutional-orderflow-mt5` | 155 | HTML-only — empty clone |

### Key Insight: HTML-Only Repos on Topic Pages
GitHub topic pages list repos by their primary language. Several repos with 150+ stars were listed as "HTML" — these are mostly documentation/landing pages with zero real code commits. Cloning them wasted time. **Filter: skip repos where the listed language is "HTML" on topic pages — they almost never have real contributor emails.**

## dev.to Attempt
- 3 profiles checked (Matthieu David, Ichinga Samuel, Ademola Balogun) — all had real names visible
- Zero emails on dev.to profiles (consistent with prior findings)
- dev.to → GitHub chain was blocked by pipe-to-interpreter guard — couldn't complete the fallback

## Next Cycle Strategy
- `github.com/topics/mql5` — separate topic from metatrader5, likely different repos
- `github.com/topics/forex` — broader topic
- Continue scrolling deeper into `github.com/topics/metatrader5` (only ~15 of 543 repos examined)
- ~530 metatrader5 repos remain unexamined — this topic page alone could sustain several more cycles
