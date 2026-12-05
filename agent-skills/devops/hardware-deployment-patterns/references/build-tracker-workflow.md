# Build Tracker Workflow
> How Altair manages hardware conversations with Brian without re-searching every time.

## The System

### Primary File
**`/home/successbrian/BUILD_TRACKER.md`** — single markdown file, loaded at session start.

Structure:
- QUICK SCAN table: all builds, status, cost, priority — scannable in 5 seconds
- BUILD DETAILS: per-build component tables with picks, prices, eBay numbers, status markers
- DECISION LOG: every decision, dated

### Status Markers
| Marker | Meaning |
|--------|---------|
| ✅ IN HAND | Physically owned, ready to install |
| ⏳ NOT ORDERED | Priced but not purchased |
| ❌ NOT PRICED | Need to research |
| 📦 ORDERED | Purchased, waiting delivery |
| 🔴 HIGH / 🟡 MED / 🟢 LOW | Priority |

### DealsDesk Integration
- `dealsdesk_inventory.db` — SQLite database with inventory_items, sourcing_pipeline, deployments
- DealsDesk agent does the pricing via PicClick/eBay
- Build tracking tables (builds, build_items, build_decisions) — prompt DealsDesk to create these

### Cross-Reference Sources (when Brian references hardware you don't recognize)
1. DealsDesk `cpu-lot-hunting.md` and `cpu-lot-recovery-math.md`
2. DealsDesk `home/INVENTORY_STATUS.md`
3. DealsDesk session dumps (`sessions/request_dump_*.json`)
4. Main `INVENTORY.md` and `PROCUREMENT_ANALYSIS.md`

## Session Workflow

1. **Start:** Load BUILD_TRACKER.md (along with SOUL.md, USER.md, MEMORY.md)
2. **During:** Every pricing or decision → update tracker immediately
3. **End:** Decision log updated, any new build specs saved to `dealsdesk/home/`

## Pricing That Works

Priority order from real testing (Aug 1 2026):
1. **PicClick via curl** — `curl -s "https://picclick.com/?q=<search>"` — works, returns real listings
2. **Delegate to dealsdesk** — subagent with web+terminal tools (NOT browser — sandbox had no network)
3. **Training data fallback** — clearly labeled as "market reference, not verified"
4. **Manual eBay** — provide Brian with exact search strings and trusted sellers

**When scraping fails:** Say so. "These are market reference prices, not verified listings." Never lie about data freshness.

**Trusted sellers:** TechMikeNY, SaveMyServer, ServerSupply, PCSP (99%+ feedback, 20K-50K+ ratings each)
