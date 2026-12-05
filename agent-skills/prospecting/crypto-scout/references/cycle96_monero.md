# Cycle96 — Monero Fresh Reservoir (Aug 26, 2026)

## Discovery
First-time clone of `monero-project/monero` (depth 50) yielded **53 authors with personal emails**. After dedup against 2.49M existing emails and 1,277 crypto-scout names, **10 fresh candidates** remained.

## Picks (4 inserted)
| Name | Email | Notes |
|------|-------|-------|
| Ishan Arora | ishanarora@gmail.com | Clean, personal |
| Marton Gilicze | gilicze.m@gmail.com | Clean, personal |
| Jonathan Gonse | jonathan.gonse@gmail.com | Clean, personal |
| Navid Rahimi | rahimi.nv@gmail.com | Clean, personal |

## Filtered Out (pseudonyms/handles)
- `0xFFFC0000` / `0xfffc` → handle, ProtonMail
- `alhuda/alhudz/almalh` → same email, handle variants
- `benevanoff` / `bsandham` → handle-style
- `Cole Munz` / `ComputeryPony` → handle/pseudonym
- `DonW16` → handle
- `Dusan Klinec` → **already in DB** (cycle50 legacy-L1 breakthrough)
- `erciccione` / `greatjourney589` / `hinto.janai` / `hinto.janaiyo` → handles
- `j-berman` / `Justin Berman` → **already in DB** (cycle50)
- `koe` / `luigi1111` / `lukas` / `lza_menace` → handles
- `mmyjona` / `Navid Rahimi` (picked) / `Ocheretovich` / `OrvilleRed` / `plowsof` / `questfever` / `ryurt46` → handles
- `SChernykh` → handle

## Yield Assessment
- **4 clean leads from 53 authors** = ~7.5% hit rate
- **~6 clean remain** after filtering handles/pseudonyms
- Worth deeper mining: `--filter=blob:none --no-checkout` full-history clone would surface 200+ more authors (Monero has 98+ authors at depth 100 per cycle50)

## Next Cycle Recommendation
Run full-history clone on monero-project/monero:
```bash
git clone --filter=blob:none --no-checkout https://github.com/monero-project/monero.git /tmp/monero_full
git -C /tmp/monero_full log --all --format='%an <%ae>' | sort -u > /tmp/cs83_authors/monero-project_monero_full_authors.txt
```
Expected: 200+ authors, ~30+ fresh clean leads (based on cycle50's 98 authors at depth 100).

## Dfinity Note
`dfinity/ic` clone (depth 50) yielded **0 personal emails** — confirmed corporate-only (@dfinity.org). Skip permanently. Already in CORP blocklist.