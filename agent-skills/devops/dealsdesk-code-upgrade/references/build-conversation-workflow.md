# Build Conversation Workflow — Altair + DealsDesk
> "Make it easy for yourself. No more searching and forgetting."
> — Brian, Aug 1 2026

## The Problem

Every hardware conversation with Brian started from zero: search eBay, find pricing, discuss, end session — and next session, all that context was gone. Re-search, re-discover, re-price. Wasteful and frustrating for both sides.

## The Solution

**BUILD_TRACKER.md** — `/home/successbrian/BUILD_TRACKER.md`

A single living document that tracks every build discussed:
- Quick-scan table at top (status, cost, priority)
- Detailed sections per build (components, eBay links, pricing, decisions)
- Decision log at bottom

**Load it at session start.** Every hardware conversation updates it.

## Build Conversation Flow

1. **LOAD** — Read `BUILD_TRACKER.md` to know what's active
2. **DISCUSS** — Brian mentions a build → pull up its section
3. **PRICE** — Need fresh pricing? Delegate to sub-agent with web+terminal tools
4. **UPDATE** — Write decisions, pricing, eBay links back to BUILD_TRACKER.md
5. **REFERENCE** — Next session, start at step 1 — everything is already there

## Pricing via Delegate Task (eBay → PicClick Fallback)

When eBay blocks direct scraping (403 on curl, httpx, cloudscraper), use **PicClick.com** — an eBay listing aggregator that returns clean HTML with current BIN prices.

```bash
# Works when eBay blocks curl directly
curl -sL "https://picclick.com/?q=Z390+ATX+motherboard" | grep -oP 'item-\d+|title.*price' | head -30
```

**Delegate pattern:**
```
delegate_task(
  goal="Research current eBay pricing for [component]...",
  toolsets=["web","terminal"]  # NOT browser — browser sandbox often has no network
)
```

The sub-agent should:
1. Try eBay directly first (will likely fail)
2. Fall back to PicClick.com
3. Report: lowest BIN, typical range, best 2-3 listings with item numbers
4. Flag suspiciously cheap listings (may be "for parts")

## Pitfalls

### Server vs Gaming Hardware Framing
When pricing motherboards for Brian's builds, **always frame for server/headless use** — not gaming. Avoid:
- Gaming-branded boards ("ROG", "AORUS", "Gaming Plus") unless they're the cheapest option
- Mentioning overclocking, RGB, gaming audio
- Gaming-oriented search terms

Do:
- Prioritize basic models (ASRock Pro4, MSI-A PRO, Gigabyte UD)
- Mention mATX for better rack fit
- Call out integrated graphics support (no GPU in server builds)
- Frame total cost, not "build your dream rig"

### RAM Type Awareness
- Brian's server builds use **UDIMM** (desktop) for consumer CPUs, **RDIMM** (registered) for Xeon/EPYC
- 32GB UDIMM sticks are rare and expensive (~$140-170 each) — RDIMM equivalents are much cheaper
- When pricing, always verify stick type matches the CPU/motherboard
- "32GB DDR4" on eBay often means 2x16GB kits — read descriptions carefully

### Re-Pricing vs Initial Pricing
When Brian says "have DealsDesk price this out," he wants:
- Fresh, current prices from active listings
- eBay item numbers ready to buy
- Total cost including all components discussed
- NOT cached prices from the last session

### Build Tracker Maintenance
- Update BUILD_TRACKER.md DURING the conversation, not after
- Every pricing run → update prices and eBay links
- Every decision → add to decision log with date
- New build discussed → add new section immediately
