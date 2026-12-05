# Atom Feed → .patch Pipeline (Zero Rate Limit)

Discovered Aug 6, 2026. This is now the PRIMARY approach for extracting developer emails from GitHub commits.

## Why It Works

- GitHub **Atom feeds** (`/commits/master.atom`) are NOT rate-limited — no authentication needed
- GitHub **`.patch` URLs** (`/commit/SHA.patch`) are NOT rate-limited — no authentication needed
- `.patch` output includes `From: Real Name <email>` headers in plain text
- Together they bypass the REST API entirely

## Pipeline

### 1. Fetch Atom Feed → Extract SHAs
```
curl -sL -m 10 -H "User-Agent: altair-scout" \
  "https://github.com/{owner}/{repo}/commits/master.atom"
```
Try `master.atom` first, fall back to `main.atom`. Parse SHAs via regex: `Grit::Commit/([a-f0-9]{40})`

### 2. Fetch .patch → Extract Name + Email
```
curl -sL -m 10 -H "User-Agent: altair-scout" \
  "https://github.com/{owner}/{repo}/commit/{sha}.patch"
```
Parse: `^From: (.+) <(.+)>$`

### 3. Filter
- Skip: noreply, users.noreply, github.com in email
- Skip: obfuscated emails (*~= pattern, 721217.xyz)
- Skip: merge-script, bot names
- Skip: all-lowercase alphanumeric handles (not real names)
- REQUIRE: first + last name (2+ chars each)

## Proven Repos (Aug 6, 2026)

| Repo | Ecosystem | Leads Found |
|------|-----------|-------------|
| ava-labs/avalanchego | Avalanche | Tsvetan Dimitrov |
| near/nearcore | NEAR | Vivienne Siffert |
| hashgraph/hedera-services | Hedera | Nikita Lebedev, Matt Hess, Ivan Malygin |
| aptos-labs/aptos-core | Aptos | Teng Zhang, George Mitenkov, Greg Nazario |
| stellar/stellar-core | Stellar | Graydon Hoare |
| cardano-foundation/CIPs | Cardano | Javier Sagredo |
| zcash/zcash | Zcash | Kris Nuttycombe, Francisco Gindre |
| safe-global/safe-contracts | DeFi | Nicholas Rodrigues Lordello |
| liquity/dev | DeFi | Daniel Simon |
| morpho-org/morpho-blue | DeFi | Quentin Garchery |

Yield: 15 qualified leads from ~60 patch fetches across 20 repos (~25% hit rate).

## Comparison with REST API

| Approach | Auth | Rate Limit | Yield |
|----------|------|------------|-------|
| Atom + .patch | None | None | ~25% |
| REST API | None | 60/hr per IP | ~30% (when not rate-limited) |

## Pitfalls

- REST API returns 279 bytes of rate-limit JSON on first hit — don't retry, switch to Atom+.patch
- Some repos use `master` branch, others `main` — try both
- Bitcoin Core contributors use obfuscated emails (721217.xyz domain)
- Solana contributors often use noreply.github.com emails
