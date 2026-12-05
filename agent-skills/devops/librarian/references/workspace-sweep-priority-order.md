# AnythingLLM Workspace Sweep — Priority Reading Order

**Source:** Sep 1 2026 systematic workspace read-through  
**Use with:** `librarian` skill, overnight digest cron  

---

## Priority document order for systematic workspace sweeps

Read in this order. Each category builds on the previous:

### Tier 1 — Foundation (read first, always)
| File | What it gives you |
|------|-------------------|
| `successbrian-ecosystem/SOUL.md` | Who the agent is |
| `successbrian-ecosystem/USER.md` | Who Brian is (name, CDT timezone, Telegram-first, May 4 launch dates) |
| `successbrian-ecosystem/AGENTS.md` | Session startup protocol (SOUL → USER → memory → MEMORY.md) |
| `successbrian-ecosystem/TOOLS.md` | K11-Alpha specifics (OpenClaw :18789, Ollama :11434, Tailscale IPs, node layout) |
| `successbrian-ecosystem/ecosystem_knowledge_reference.md` | TTL knowledge DB (9 categories, 14-day TTL, daily 08:00 UTC cron) |
| `successbrian-ecosystem/issue_knowledge_base.md` | 6 known issues with resolutions (AnythingLLM API key fixed Aug 31, CrewAI base URL critical) |
| `successbrian-ecosystem/ttl_verification_*.md` | TTL health (fact count, expiring secrets) |
| `successbrian-ecosystem/2026-MM-DD.md` | Most recent session log — full ecosystem state snapshot |

### Tier 2 — Ecosystem structure
| File | What it gives you |
|------|-------------------|
| `mavity-ecosystem-operations-manual.md` | Mavity/sb-os = same system; Node Zero + Alpha architecture; 14 services; 3 pipeline types; 10 hardware price targets |
| `00_ECOSYSTEM_BIBLE.md` (v6.0, March 2026) | "Build Systems. Buy Freedom." Hybrid Capitalist mission, Wave 7 framework, Silo 0/1/2 domain isolation |
| `00_ECOSYSTEM_BIBLE_v5.2.md` (v5.2, Feb 2026) | More detailed; 40+ file registry; AI stack: Gem=architect, Kimi=research, Kilo Code=developer |
| `00_ECOSYSTEM_GAP_REPORT.md` | Documentation debt: CivitasDEX no schema, SmartLink 56KB/0 docs, 5 temp files to delete |
| `00_ECOSYSTEM_ROADMAP.md` | 29 projects, all ✅ Active — no health signals, treat as inventory only |

### Tier 3 — Operations and campaigns
| File | What it gives you |
|------|-------------------|
| `00_STRATEGIC_OPERATIONS.md` | CFCRM as SSOT (Architect's Decree), hub-and-spoke, 100-WordPress-blog network |
| `oliabo-campaign/README.md` | LanceDB, OpenClaw workspace, Hermes profiles oliabo-* |
| `oliabo-campaign/oliabo-migration-plan.md` | **313-line spec:** 24 hardcoded-IP scripts, 20 profiles, 4 docker containers, 3 DBs. 5-phase unbinding plan. Quick wins from Week 1 never executed. |
| `00_Oliabo_Funnel_Personal.md` | Oliabo Edina strategy |
| `00_Oliabo_Funnel_Questions.md` | Funnel Q&A |
| `00_Replace_KimiK2.5_and_MiniMaxM2.5.md` | 78K synthesis-engine spec: Rich (Bot 01A) + two CrewAI pods replacing Kimi/MiniMax; architecture for internal vibe-coding + research swarm |
| `00_VPS_Blog_Article_Content_System.md` | 156K SEO content factory spec: 100 WordPress blogs, DataForSEO exception, pytrends filter, 30 blogs/week target |
| `00_ANIMATION_PIPELINE.md` | 4-stage YouTube animation pipeline: Research → Script → Produce (CloneVoices + TalkingPhotos) → Deploy |
| `00_CrewAI_Bot_Profiles.md` | Master registry of all CrewAI bots (permanent, ephemeral, strike teams) with model assignments and hardware nodes |
| `00_WEEKLY_QUOTA_MASTER.md` | Weekly signup quotas by campaign (Oliabo 2, GB 4, CS 4, AVF 4) and content split (9 videos, 30 blogs) |

### Tier 3.5 — Project specs (07–11 series)
| File | What it gives you |
|------|-------------------|
| `07_CIVITAS_MARKET.md` | E-commerce platform competing with Amazon/Shopify/Etsy; AI product listing, smart inventory, multi-channel sync |
| `07_COUNTER_INTEL_DOLEY.md` | Troy Dooley Facebook surveillance loop; suspect → prospect → dead_end pipeline via Apify scraper |
| `07_MOGUL.md` | Bot 07 standing orders: 9-video/week schedule, 5 channels, silence_level enforced, HEADLESS status |
| `07_YOUTUBE_STRATEGY.md` | Content calendar: AI Profits 2025, SuccessBrian, SuccessBrianSystems, MagaUSNavyVet, TribalTARDISAOEM |
| `08_BANNERBEDLAM.md` | Ad network + leaderboard engine; JS client for cross-ecosystem ad serving; Supabase edge functions |
| `09_AOEMRANKRUSH.md` | Gamified Age of Empires Mobile tracker; Season 11 launch; SatoshiGhost integration; 14-day session timeout |
| `10_VEXTORGRID.md` | 67K ERP/FinTech for truckers/drivers; Build 87 Gold Master; CPM calculations, tax shield, resale maximization |
| `11_CIVITASRESERVE.md` | DeFi reserve protocol; staking, vault, yield farming, launchpad; 6 smart contracts |

### Tier 4 — Ecosystem questions and legacy
| File | What it gives you |
|------|-------------------|
| `00_Ecosystem_Questions.md` | **96K running master list** of Q# and I# items; protocol for bots to add/resolve; improvement research process |
| `00_ECOSYSTEM_BIBLE_old.md` | v5.3 Surgically Consolidated (Feb 2026) — more detailed than v6.0; Kimi-only edit protocol; credentials table |
| `00_ECOSYSTEM_BIBLE_v5.2.md` | v5.2 Consolidated Master — 40+ file registry, detailed AI workflow, account credentials |
| `00_ECOSYSTEM_BIBLE-<uuid>.md` | Alternate copies of v6.0 (same content, different UUID) — dedup these; use the non-UUID `00_ECOSYSTEM_BIBLE.md` as canonical |
| `00_ECOSYSTEM_GAP_REPORT-<uuid>.md` | Documentation debt audit: CivitasDEX no schema, SmartLink 0 docs, 12 folders to renumber, temp files to delete |

### Tier 5 — Intel and research
| Pattern | What it gives you |
|---------|-------------------|
| `system-*.md` | System architecture docs (8 system docs) |
| `ttl_expiry_*.md` | TTL expiry reports |
| `raw-*-memory-*.json` | Agent memory snapshots (live state signal) |
| `daily-reflection-*.md` | Clean authored reflections (~9 unique, not the 900+ re-ingestion dups) |

---

## Critical checks during sweeps

### 1. Verify planned files exist before reading
The corpus has aspirational docs for projects that were never built. Before planning to read X, confirm it exists:
```bash
ls /home/successbrian/anything-llm/storage/documents/custom-documents/ | grep -iE "<name>"
```
If empty, grep topic keywords instead and note the dead reference.

### 2. Check if launch dates have passed
DoughDiamonds spec says "LAUNCHING MARCH 9, 2026." If today is past that date with no post-launch evidence in the corpus, status is unknown — flag for Brian.

### 3. Ecosystem Bible has two conflicting versions
- `00_ECOSYSTEM_BIBLE.md` — v6.0, March 2026
- `00_ECOSYSTEM_BIBLE_v5.2.md` — v5.2, February 2026

v6.0 is newer but v5.2 is more detailed. Newer ≠ more correct. Both need review; one needs to be merged or archived.

### 4. TTL knowledge DB may be abandoned
April 2026: only ~80 facts tracked. If count hasn't grown, the system wasn't maintained. Knowledge lives in Altair MEMORY.md + skill files instead — acceptable.

### 5. Temp files from gap report (March 2026) may still exist
Verify and queue cleanup if present:
- `# SIO vs GHL intelligence report - Copy.md`
- `# slide deck for legacy builders...`
- `# VEXTORGRID MASTER PROJECT DOSSIER.md`
- `00_ECOSYSTEM_BIBLE_old.md`
- `06_TEXIT_TUESDAY_RESPONSE.md` (misnumbered)

### 6. Roadmap has no health signals
All 29 projects show ✅ regardless of actual state. Use it as an inventory list only.

### 7. Detect dormant/headless agents from bot profile docs
Bot registry docs (`00_CrewAI_Bot_Profiles.md`, `07_MOGUL.md`) list status per bot. Cross-reference:
- **DORMANT** = defined but not running
- **HEADLESS** = defined, no runtime attached
- **ACTIVE** = confirmed running
Flag gaps between claimed targets (e.g., "9 videos/week") and actual bot status (e.g., "Mogul is HEADLESS").

### 8. Detect revenue authorization bottlenecks
Dream logs, daily reports, and KB handoffs often contain explicit phrases like "no one has authority to press send" or "this is a Brian decision, not a technical one." Extract these as **P0 blockers** — they are human decisions masquerading as technical debt.

### 9. Detect architectural tensions
Look for "Architect's Rule" / "MANDATORY" statements that contradict live stack evidence. Example: "CFCRM is the only CRM" vs. active use of Systeme.io, ClientForce, Hiro.fm. Surface these as questions, not assumptions.

### 10. Read outside AnythingLLM too
Not all knowledge lives in `storage/documents/`. Also scan:
- `/home/successbrian/references/` — research docs, competitive intel, tone directives, SEO specs
- `/home/successbrian/daily_reports/` — dream logs, DealsDesk summaries, lead reports
- `/home/successbrian/scripts/` — cron scripts, dream-cycle writers, enrichment pipelines
These directories contain the "current state" that AnythingLLM's ingested corpus may lag behind.

---

## Digest output format

The digest `.md` is the **SANCTIONED exception** to the "no markdown" rule — it is the cron's deliverable, not a tracker file.

**Required sections:**
1. **Executive Summary** — 3-5 bullets: ecosystem health, biggest drag, head start
2. **Documents reviewed** — table: Area | Documents | Finding
3. **Key findings** — numbered, each with evidence from corpus
4. **Live state table** — metrics that change session-to-session
5. **Gaps identified** — table: Gap | Severity | Owner
6. **Agents needing action** — table: Agent | Action | Rationale
7. **Questions for Brian** — top 3–5, ranked by urgency
8. **Technical debt & fixes needed** — table: Priority | Item | Owner | Effort
9. **Strategic angles** — 3-5 idea-engine outputs: patterns spotted, opportunities being missed, replication plays
10. **Next session plan** — what to read next, in priority order

**Save to:** `/home/successbrian/memory/anythingllm-digest-$(date +%Y-%m-%d).md`

**Cron delivery rule:** When running as a scheduled cron job with no user present, the digest IS the final response. Do NOT use `send_message` or attempt manual delivery — the system handles it automatically. If there is genuinely nothing new to report, respond with exactly `[SILENT]` (nothing else) to suppress delivery.
