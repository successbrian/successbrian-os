# Cycle 36 (Aug 11, 2026 — Solana Ecosystem Deepening + IPFS Revisit, 14-lead cycle, 10 repos)

- **14 leads added** from 10 direct clones + 0 API + 0 YouTube
- **Strategy:** Deepen Solana ecosystem mining (3 new repos + 3 revisits) + jito-solana MEV discovery + IPFS/libp2p revisit.

## Results by Repo (Wave 1 — Solana Ecosystem)

| Repo | Raw | Leads | Status |
|------|-----|-------|--------|
| `jito-foundation/jito-solana` | 22 | **4** (Edvard Fagerholm, Kamil Skalski, Mircea Colonescu, Valentyn Kit ⚡ProtonMail) | ⭐ NEW RESERVOIR. Solana MEV infrastructure. ~3 remaining. |
| `coral-xyz/anchor` (revisit) | 15 | **2** (Joe Caulfield, Amal Sudama) | ⚠️ Fresh from depth-50 rotation. ~4 remaining. |
| `marinade-finance/liquid-staking-program` | 10 | **1** (Lucio Tato) | ⭐ NEW RESERVOIR. Solana liquid staking. ~2 remaining. |
| `orca-so/whirlpools` | 4 | **1** (Jacob Shiohira) | ⭐ NEW RESERVOIR. Solana concentrated liquidity. ~0 remaining. |
| `saber-hq/stable-swap` | 6 | **1** (Michael Huang) | ⭐ NEW RESERVOIR. Solana stable swap. ~1 remaining. |
| `helium/helium-program-library` (revisit) | 10 | **1** (Andrew Allen) | Near-saturated. ~0-1 remaining. |
| `metaplex-foundation/metaplex-program-library` (revisit) | 11 | **0** | ⚠️ SATURATED. All 4 cycle35 leads still the only pool. |
| `drift-labs/protocol-v2` (revisit) | 8 | **0** | ⚠️ SATURATED. Chester Sim only contributor. |
| `pyth-network/pyth-crosschain` (revisit) | 9 | **0** | ⚠️ SATURATED. Aditya + Jayant only 2. |
| `ipfs/boxo` (revisit) | 6 | **0** | ⚠️ SATURATED since cycle33. |

## Results by Repo (Wave 2 — IPFS/libp2p Revisit)

| Repo | Raw | Leads | Status |
|------|-----|-------|--------|
| `multiformats/go-multihash` (revisit) | 17 | **4** (Claudia Richoux, Daniel Martí, Eric Myhre, Steven Allen) | ⭐ REVIVED. ~4 remaining at depth 50. |

## Auth-Walled (6 repos — growing trend)

`jup-ag/jupiter-core`, `raydium-io/raydium-program`, `tensor-hq/tensor-program-library`, `bonfida/solana-name-service`, `magiceden-oss/creator-tools`, `phantom/sdk` — all require authentication. The Solana ecosystem auth-wall is growing. Major protocols (Jupiter, Raydium, Tensor, Phantom) are now private.

## Notable

- **Jito discovery:** `jito-foundation/jito-solana` produced 4 leads including a ProtonMail user (Valentyn Kit) — the largest single new-repo yield of the cycle. Jito is Solana's dominant MEV infrastructure. The repo was completely unmined.
- **Anchor still yields:** `coral-xyz/anchor` produced 2 new leads on revisit (Joe Caulfield, Amal Sudama) — depth-50 rotation surfaces different contributor slices even after cycle35's 3-lead first pass.
- **Marinade/Orca/Saber small pools:** Each produced exactly 1 lead. These are small-team repos with <5 contributors each — expect rapid saturation.
- **go-multihash revived:** 4 leads from IPFS/libp2p ecosystem revisit — these were missed in cycle33 due to personal-domain emails (laudiacay.cool, mvdan.cc, exultant.us, stebalien.com) that might not have been in earlier filter allowlists.
- **Duplicate prevention gap:** `Lucio M. Tato` and `Lucio Tato` (same email) created two person records. The git name variant bypassed email-level dedup because the first insert hadn't been committed to the email dump file. Future scripts should query DB for email dedup per-lead rather than relying on a pre-loaded dump.
- **0 API calls** — all direct clones
- **Time:** ~5 min total (11 clones + 2 filter scripts)
- **DB:** 560 → 575 people, 595 → 609 emails

## Key Insight

The Solana ecosystem pipeline is narrowing. After cycles 35-36, the largest public Solana program repos have all been mined (Anchor, Metaplex, Drift, Pyth, Helium, Marinade, Orca, Saber, Jito). Remaining public Solana repos are likely small (<5 contributors each) and increasingly auth-walled. Six major Solana protocols (Jupiter, Raydium, Tensor, Bonfida, Magic Eden, Phantom) have gone private.

The IPFS/libp2p ecosystem (`multiformats/go-multihash`) still has ~4 remaining candidates — personal-domain emails that were missed in earlier cycles due to strict email-provider filtering.

## Next Cycle Targets

- `coral-xyz/anchor` (~4 remaining at depth 50)
- `multiformats/go-multihash` (~4 remaining at depth 50, try depth 100)
- `jito-foundation/jito-solana` (~3 remaining)
- Explore: `CosmWasm/wasmd`, `CosmWasm/cw-plus` (Cosmos smart contracts)
- Explore: Aptos Move ecosystem (`aptos-labs/aptos-core` depth 100 revisit)
- Consider non-GitHub sources for diversification (YouTube mid-tier channels, crypto conference speaker lists)
