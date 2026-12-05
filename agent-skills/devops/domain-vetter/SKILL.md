---
name: domain-vetter
description: Score, rank, and track blog domain candidates using a weighted multi-dimensional scoring engine backed by PostgreSQL — CLI tool with 8 subcommands for the full vetting lifecycle from idea to acquisition.
version: 1.0.0
platforms: [linux]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Domain Vetter

Systematic domain vetting for blog properties. Replaces brute-force AI reasoning with a database-backed scoring engine and CLI workflow. Every domain candidate gets scored across SEO, brand, monetization, and content-fit dimensions — then ranked on a leaderboard.

## Triggers

- Brian mentions buying domains for blogs
- Brainstorming blog niches or domain ideas
- Evaluating whether a domain is worth registering
- Comparing domain candidates side by side
- "Should I buy X.com or Y.com?"

## Quick Start

```bash
# Full intake workflow
python3 domain_vetter.py vet "fridleyhomes.com" "real estate" -k "Fridley MN homes"

# See ranked leaderboard
python3 domain_vetter.py list

# Research a domain (interactive SEO data entry)
python3 domain_vetter.py research 1

# Compare candidates side by side
python3 domain_vetter.py compare 1 2 3
```

## Database

Schema lives in `altair.public.domain_ideas`. 25 columns with check constraints, auto-updating timestamps via trigger, and a `domain_leaderboard` view that ranks non-rejected domains by weighted score.

Key columns:
- `weighted_score` — composite 0-10 score from all dimensions
- `score_breakdown` — JSONB with per-component scores
- `status` — `idea` → `researching` → `shortlisted` → `approved` → `acquired` → `live` (or `rejected`)

## Scoring Algorithm

See `references/scoring-algorithm.md` for the full breakdown. Summary:

| Component | Weight | What it measures |
|-----------|--------|-----------------|
| SEO | 35% | Search volume (log scale) + inverse competition + CPC signal |
| Brand | 25% | Memorability, length, TLD bonus, hyphen/numbers penalty |
| Monetization | 25% | Niche-based — finance/legal = 8, fitness/travel = 6 |
| Content Fit | 10% | How well the domain matches bloggable content |

**Quick-score tiers (no SEO data):**
- 7.5+ = ⭐ STRONG — fast-track
- 5.5-7.4 = ✦ WORTH RESEARCHING — needs SEO data
- Below 5.5 = · BORDERLINE — probably skip

## Subcommands

| Command | What it does |
|---------|-------------|
| `vet <domain> <niche>` | Full intake: add + quick-score + research prompt |
| `add <domain> <niche>` | Quick-add with auto-scoring, no SEO data |
| `research <id>` | Interactive prompts for SEO metrics, availability, pricing |
| `list [--status X] [--niche Y] [--limit N]` | Ranked leaderboard |
| `compare <id1> <id2> [id3...]` | Side-by-side metric comparison |
| `score all|<id>` | Recompute weighted scores |
| `update <id> --field value` | Update any field directly |
| `reject <id> --reason "..."` | Kill a bad idea with audit trail |

## Workflow

1. **Brainstorm** → `vet` each candidate with quick-score
2. **Filter** → `list` to see leaderboard, reject obvious losers
3. **Research** → `research <id>` for top candidates — fill in real SEO data
4. **Compare** → `compare` the shortlist side by side
5. **Decide** → `update <id> --status approved` for the winner
6. **Acquire** → `update <id> --status acquired --registration_price X`
7. **Launch** → `update <id> --status live`

## Pitfalls

- **Quick scores are estimates.** Domains with no SEO data score ~5.0-5.6. Real SEO data (search volume, competition, CPC) typically pushes strong domains into 7.0+ territory. Don't reject a domain based on quick-score alone — research it first.
- **The scoring algorithm biases toward .com.** Other TLDs get lower brand bonuses even if the domain is strong. This is intentional — .com still dominates for SEO trust.
- **Duplicate detection works.** The unique index on `LOWER(domain_name), tld` prevents adding the same domain twice.
- **The tool lives at `/home/successbrian/domain_vetter.py`.** A copy is maintained in `scripts/domain_vetter.py` for skill portability — prefer the workspace copy for development.

## References

- `references/scoring-algorithm.md` — Full scoring methodology with formulas and niche value tiers
- `scripts/domain_vetter.py` — The CLI tool (copy of workspace version)
