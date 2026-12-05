# Supplementary Sources — Sep 16, 2026 Session

## HN Algolia (Fast, Low-Cost)
- Query: `https://hn.algolia.com/api/v1/search?query=show+crypto+bitcoin&tags=story&hitsPerPage=20`
- Returns Show HN crypto/bitcoin/defi posts with author usernames + URLs
- Authors are usernames, NOT real names — cross-reference linked websites for contact emails
- Use when Reddit/Twitter blocked as fast first-pass before committing to git clones
- Confirmed: 15 results in <5s (Sep 16, 2026)

## Existing Clone Re-Mining (Efficiency)
- Deep clones at `/tmp/cs_sep11_*` and `/tmp/cs_sep11_more_*` are durable across sessions
- Re-mine with `git log --format='%an <%ae>'` without re-cloning
- Confirmed yield: bitcoin/bitcoin (38 authors), ethereum/go-ethereum (21), rust-bitcoin/rust-bitcoin (15) = 53 raw candidates
- Always check `ls /tmp/cs_*` before cloning — reuse when possible

## @smartcontract.com Domain (VALID — NOT corporate-role)
- Chainlink employees use @smartcontract.com for personal emails
- Examples from this session: alex.kuznicki@smartcontract.com, patrick.huie@smartcontract.com, maciej.wisniewski@smartcontract.com, vladimir.shchukin@smartcontract.com
- Per CORPORATE_DOMAINS rule — do NOT blocklist; it's a real crypto-org employee domain like @algorand.com or @voi.network
- All 4 Chainlink leads from this domain passed name/email correlation checks
