# Cycle 72 — aptos-core deep bias + sei-chain top-off, 10 leads

Date: Aug 21, 2026 (crypto-scout cron)
DB: 1031 → 1041 (10 net-new)

## Strategy

No re-clone — reused cycle71 full-history clones + author dumps
(`/tmp/cyc71_aptos-core_authors.txt`, `/tmp/cyc71_sei-chain_authors.txt`, plus cyc67 dumps for
hedera/celestia/flow/stacks). Regenerated dedup dumps from live DB (1014 emails, 982 names).
Ran `/tmp/cs_filter2.py` (149 fresh: 15 sei + 134 aptos) and `/tmp/cs_filter.py` (61 fresh across
4 existing reservoirs). Biased 8/10 toward aptos-core (largest fresh pool), 2/10 sei-chain.

## Inserted (10 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Jeffrey | Quesnelle | jquesnelle@gmail.com | aptos-core | crypto,aptos,move,developer | 245888869 |
| Emma | Zhong | emmazhongjy@gmail.com | aptos-core | crypto,aptos,move,developer | 245888870 |
| Satya | Vusirikala | satyasatya123456@gmail.com | aptos-core | crypto,aptos,move,developer | 245888871 |
| Aaron | Gao | lightmark@gmail.com | aptos-core | crypto,aptos,move,developer | 245888872 |
| Nikos | Kakavas | nikakis@protonmail.com | aptos-core | crypto,aptos,move,developer | 245888873 |
| Jeeyong | Um | conr2d@proton.me | aptos-core | crypto,aptos,move,developer | 245888874 |
| Paul | Fidika | fidika@hey.com | aptos-core | crypto,aptos,move,developer | 245888875 |
| David | Conroy | dconroy@gmail.com | aptos-core | crypto,aptos,move,developer | 245888876 |
| Dylan | Schultz | dylanschultz311@gmail.com | sei-chain | crypto,sei,cosmos,developer | 245888877 |
| Eric | Karlsson | eric.karlsson@gmail.com | sei-chain | crypto,sei,cosmos,developer | 245888878 |

⭐ Notable: Jeffrey Quesnelle (Monero privacy researcher / Seraphis author — high-value crypto
native), Emma Zhong + Satya Vusirikala (Aptos core/Move researchers, Meta/Novi lineage), Aaron Gao
(lightmark = personal email; also held gzh@fb.com/calibra.com/aptoslabs.com corp variants — filter
correctly selected only the personal one).

## Reservoir Status (post-cycle)

- `aptos-labs/aptos-core` — 134 fresh → 8 picked. ~120 clean personal remain (still LARGEST pool).
  Continue mining. Cross-source dedup caught David Tolnay (dtolnay@gmail.com already under
  ai-scout source) — re-check point-lookup on every pick, not just crypto-scout source.
- `sei-protocol/sei-chain` — 15 fresh → 2 picked. ~13 remain.
- `hashgraph/hedera-services` — 16 fresh remain (richest existing pool, all untouched this cycle).
- `celestiaorg/celestia-app` — 21 fresh remain.
- `stacks-network/stacks-core` — 11 fresh remain.
- `onflow/flow-go` — 13 fresh remain.

## Mismatch/throwaway flags (skip next cycle)

- **Ikko Ashimine (eltociear@gmail.com)** — reappears in sei-chain + stacks + hedera. Mass GitHub
  typo-fixer. Skip permanently.
- aptos-core pseudonyms (manual-exclude, confirmed): Metajack Libra (bors+), Davidwong Crypto,
  Monte Carlo (tyeenoprom), Spectrum Lumiere, Sora Akatsuki, Freezy Gem.
- aptos-core dups: Junha Park (0xjunha + vjunhav), Xudong Wang (xudon9 + xukiro) — pick one only.
- Matthieu Vachon appears in BOTH sei-chain and aptos-core (matthieu.o.vachon@gmail.com) — pick
  from one repo only.
- aptos-core non-ASCII names (skip or normalize): Ha Đang, Thiên Toán, Álvaro Igualada, Víctor González.

## Notes

- Cross-source email point-lookup (against ALL people.emails, not just crypto-scout) caught
  dtolnay@gmail.com already under `ai-scout` source → skipped, replaced with David Conroy.
  **Lesson: the filter dedups only against crypto-scout source; ALWAYS point-lookup final picks
  against all emails before insert to avoid cross-source duplicate persons.**
- CTE `WITH p AS (INSERT ... RETURNING id) INSERT ... FROM p ON CONFLICT DO NOTHING` pattern:
  10/10 clean, contiguous ids (245888869–245888878). Confirmed reusable (4th consecutive cycle).

## Next-cycle repos (cycle73)

1. **aptos-labs/aptos-core** — ⭐ ~120 clean remain (largest pool). Bias here HEAVILY.
2. **celestiaorg/celestia-app** — 21 fresh remain (now richest existing reservoir).
3. **hashgraph/hedera-services** — 16 remain.
4. **onflow/flow-go** — 13 remain.
5. **sei-protocol/sei-chain** — 13 remain.
6. **stacks-network/stacks-core** — 11 remain (thinning — retire or deepen).
