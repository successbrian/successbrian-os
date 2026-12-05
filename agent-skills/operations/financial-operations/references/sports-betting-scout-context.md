# Sports Betting — Scout, Don't Automate
_Brian's direction, 2026-09-02_

## The reframe
Brian explicitly redirected from "build a sports betting automation" to "track the players, find out who's actually winning vs who's just hype, put them in people.people, map their network".

## Why this is the right shape
- 99% of betting systems lose long-term. The vig is brutal.
- 3-7%/month is the realistic ceiling for sharp bettors, only achievable with Closing Line Value (CLV) edge.
- Books limit winners, ban sharps, and have adversarial teams hunting edges.
- "Steady income from sports betting" is a fantasy.
- ROI on engineering time is bad: weeks of work for $250-700/month ceiling, vs the same time improving the crypto/forex engine where capital scales freely and no platform bans you.

## What to build instead — the scout pattern

### Step 1: Find the actual winners
Sources to search for verifiable sharp bettors (not influencers):
- CLV-tracking Twitter accounts (people who publish closing line comparisons)
- Betting syndicates with public track records
- Covers / Action Network verified handicappers with public ROI history
- Discord servers with publicly audited units-won ledgers
- Reddit r/sportsbook threads where users post verifiable unit tracking
- Public bet-tracking APIs (Pikkit, Betstamp public profiles)
- Hedge fund / quant fund sports betting arms with public articles

Filter: must show CLV or public unit ledger, not "trust me bro".

### Step 2: Capture as leads
Insert into `people.people` (or `people.leads`) with tags:
- `sports_betting_sharp` — verified CLV/ROI track record
- `sports_betting_influencer` — large audience, may or may not be sharp
- `sports_betting_affiliate` — promotes books/DFS, often not sharp
- `sports_betting_podcast` — host of betting podcast
- `sports_betting_syndicates` — group/team accounts

### Step 3: Map the network
For each sharp / influencer:
- Who do they follow? (X/Twitter following list)
- Who follows them? (high-value followers are themselves leads)
- Co-podcast guests
- Business partners / co-owners of betting services
- Cappers they publicly vouch for

Use the same network-mapping pattern as oliabo-lead, health-scout, crypto-scout. Reuse SearXNG + GitHub bio + federated search.

### Step 4: Position SuccessBrian OS to the network
- The "find 200 sports bettors, here's who actually wins" content angle is high-engagement
- Reach out to verified sharps with a free SBOS data layer for their content
- Affiliate deals with book aggregators where allowed (US: limited; intl: more options)
- Cross-sell Oliabo/MLM skins to influencers who want audience monetization
- Paid newsletter / signal subscription: only after you have a verified track record from the sharp bettors you're connected to

## What NOT to build
- No fully automated bet placement (books ban bots)
- No CLV edge detector for our own use (we don't have the bankroll or the closing line feed to make money)
- No arbitrage scanner (margins are 0.5-2% and disappear in seconds; not worth the compute)
- No betting model / Kelly-criterion sizer for our own trades (we're not betting)

## The "where is the money" pattern
For any hype-heavy vertical (sports betting, crypto twitter, AI startups, "passive income" gurus), the play is the same:
1. Find the actual winners (the 2-5% with verifiable track records)
2. Capture them + their networks as leads
3. Position our tools/content/distribution to monetize the network
4. The automation/execution play is the wrong shape for hype verticals

## Data sources to use
- Twitter/X (xurl CLI) for sharp bettor public tracks
- SearXNG for blog/podcast mentions
- Federated search (Mastodon/Bluesky) as fallback
- people_unified for storage and dedup
- knowledge_bridge for cross-agent notifications when sharp bettors are discovered

## Open question
Should this be:
- (A) A new agent `sports-betting-scout` parallel to oliabo-lead?
- (B) A cycle on general-scout or health-scout?
- (C) A one-off intake pipeline and let the existing swarm handle it?

Default to (B) until volume warrants (A). Use the general-scout or health-scout cycle pattern with sport-specific search terms.
