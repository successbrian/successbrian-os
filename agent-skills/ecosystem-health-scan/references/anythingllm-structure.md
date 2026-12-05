# AnythingLLM Document Inventory & Structure

> Captured: 2026-09-17 during ecosystem digest session.

## Workspace Directories

| Path | Contents |
|------|----------|
| `documents/successbrian-ecosystem/` | Core docs: SOUL.md, AGENTS.md, TOOLS.md, USER.md, session logs |
| `documents/custom-documents/` | 69K+ project docs, numbered 00-17+ with hash suffixes |
| `documents/mavity-ecosystem-operations-manual.md` | Mavity agent infrastructure & pipeline manual |
| `documents/oliabo-campaign/` | Oliabo campaign data (processed/raw subdirs) |
| `documents/recovered_vector_only/` | Stale vector sync artifacts (Jun-Aug 2026), ~100+ files |
| `documents/recovered_signal/` | Stale signal sync artifacts (~25 files) |
| `documents/_fluff_trash/` | Review for purging |

## Document Storage Format
Documents stored as JSON: `{id}-{hash}.json` with fields: id, url, title, docAuthor, description, docSource, chunkSource, published, wordCount, pageContent, token_count_estimate. Also check for plain `.md` variants alongside `.json` versions.

## Priority Documents
1. `successbrian-ecosystem/2026-04-25.md` — Session log: agent registry, Redis state
2. `custom-documents/00_ECOSYSTEM_BIBLE-*` — Supreme law v6.0
3. `custom-documents/00_ECOSYSTEM_GAP_REPORT-*` — Documentation debt findings
4. `custom-documents/00_ECOSYSTEM_ROADMAP-*` — 29+ project inventory
5. `custom-documents/00_STRATEGIC_OPERATIONS-*` — CFCRM-centric architecture
6. `custom-documents/01_CONTACTFLOW_CRM-*` — CRM spec (Sole SSOT)
7. `custom-documents/05_CRYPTOSTREEMZ-*` — Flagship product ($30/mo, Silo 0)
8. `custom-documents/06_TEXIT_TUESDAY_RESPONSE-*` — Texit Tuesday automation
9. `custom-documents/05_AFFILIATE_PREFERENCES-*` — Brian's YES/NO lists
10. `custom-documents/00_VPS_NODE_01.md` — 3-layer infrastructure
11. `custom-documents/00_VPS_Blog_Article_Content_System.md` — 100-blog SEO system (Project 18)
12. `mavity-ecosystem-operations-manual.md` — Pipelines, price targets, services

## Status Conflict Pattern
Recovered docs (Jun-Aug 2026) often have stale statuses. Cross-reference with custom-documents (Apr 2026+). Example: ContactFlowCRM "Pre-launch" in Jul doc vs "Active Production" in Feb doc.

## Key Architecture Facts (2026-09-17)
- Node Zero (100.118.196.66) ≠ K11-Alpha (100.118.53.47)
- CFCRM = sole CRM/SSOT — no other CRM authorized
- Silos: 0=CryptoStreemz.com, 1=eco/income-dashboard, 2=eco/business-core (locked June 1)
- Bot 05 (Claw Sup): 99% certainty, only bot messaging Brian directly
- Video production (9/week, 5 channels) blocked pending K11 since March 18
- Hardware below $2750/$3500 budget thresholds assumed scam ($25 floor)
