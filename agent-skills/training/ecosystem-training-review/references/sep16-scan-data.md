# Sep 12-16 Scan Data — Ecosystem Training Review

Session-specific data from the Sep 12-16, 2026 ecosystem scan. Superseded by subsequent scans.

## Table Counts (Sep 16)

| Table | Count | Delta since Sep 11 | Growth Rate |
|-------|-------|---------------------|-------------|
| entity_harvest | 379,383 | +55,467 | ~77K/4d |
| crawler_logs | 231,255 | +33,179 | ~33K/4d |
| social_profiles | 52,005 | +12,349 | 31% in 4d |
| personal_connections | 5,684,274 | +699,555 | 14% in 4d |
| people.people | 211,024,190 | +2,000,000 | ~2M/4d |
| people.phones | 20,595,093 | +595,000 | ~600K/4d |
| people.emails | 8,008,534 | +400,000 | ~400K/4d |
| urls | 27,419 | +2,086 | ~500/4d |
| insert_queue | 0 | was 9,255 | EMPTY |
| free_model_offers | 7,679 | doubled from 4,705 | ~1,500/4d |
| prospect_evaluations | 30,166 | +3,000 | ~3K/4d |
| prospect_scores | 28,926 | +3,000 | ~3K/4d |
| raw_fragments | 2,558 | NEW (Sep 10 fix) | All handle_only |
| DIDS grading queue | 32,533 | 5,780 graded / 5,595 skipped | Labeled data |
| General Scout leads | 1,089,151+ | +329 today | +30 niches |

## Platform Label Variants (social_profiles, Sep 16)

| Label | Count | Normalized |
|-------|-------|------------|
| youtube / YouTube | 9,467 | youtube |
| twitter.com / twitter / Twitter | 7,389 | twitter |
| office365.com | 6,403 | office365 |
| spotify.com | 5,091 | spotify |
| github / GitHub | 2,763 | github |
| "Using sites database" | 2,352 | unknown |

**Total variants: 15+** (up from ~5 on Sep 11)

## Hardware Inventory (Sep 16)

- **K11 Alpha**: Ryzen 9, 96GB, RX 780M (16GB VRAM) — QLoRA, entity extraction, deal scoring
- **Node Zero**: srv1485029, 100.118.196.66, n8n bare-metal
- **Node Echo**: RTX 3060 (12GB) — normalizers, classifiers, routers
- **Ollama**: 127.0.0.1:11434, qwen2.5:7b (Penny), qwen2.5:14b (Morpheus), 90s timeout

## DeepSeek Balance (Sep 16) — CONFLICTING

| Source | Value | Timestamp |
|--------|-------|-----------|
| SOUL.md | -$0.35 (hard stop) | Sep 16 03:05 |
| production_reactions | $44.10 | Sep 16 05:00 |
| llm_fallback_catalog | $42.83, available=true | Sep 16 06:00 |
| second_brain id 13 | NEGATIVE (stale Sep 11) | Sep 11 |

## Vera Training Count

- **Vera**: 20 examples (as of Sep 16)
- **Altair**: 2,775 examples
- **Ratio**: 1:139 (Vera severely undertrained)

## Penny-HallucinationSuppressor Blueprint (from second_brain)

- **Method**: Constrained decoding (GBNF/JSON Schema via llama.cpp/vLLM) + QLoRA (Unsloth)
- **Data**: 500-1000 JSONL pairs, 30-40% NEGATIVE (target=[] or no_data_found)
- **Key**: Schema requires BOTH value AND exact_source_quote (verbatim substring)
- **Post-validation**: Python hard gate — if exact_source_quote not in raw_scrape_text → discard
- **Phase 2**: Context hygiene — strip HTML (trafilatura/BeautifulSoup), chunk 2-4k tokens, process independently
- **Hardware**: K11 Alpha RX 780M (16GB)
- **Priority**: #1 — upgrades ALL other adapters