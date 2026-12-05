# Router / Intel Agent Architecture

**Established:** Jul 21, 2026 — Brian's session with Altair
**Status:** Planned — architecture scoped, not yet built

## The Problem

Brian drops all kinds of messy intel into the ecosystem — URLs, spreadsheets, CSVs, PDFs, DOC files, JPGs, PNGs, videos, audio, text dumps, code pastes, emails. Currently there's no single intelligent agent that:
- Takes ANY format and figures out what to do with it
- Extracts the content (OCR images, transcribe audio/video, parse spreadsheets, scrape URLs)
- Decides which agent(s) need to see it
- Stores it in the right places (AnythingLLM + PostgreSQL)
- Alerts the right agents with exact links
- Creates follow-up tasks
- Tracks what was done with it

## Core Mission

A universal intake processor. It does NOT act on intel — it classifies, extracts, ingests, routes, alerts, and maintains communication loops. It is the **digital switchboard operator** for the entire ecosystem.

## Architecture Overview

```
ANY FILE/TEXT lands (URL, CSV, PDF, JPG, PNG, MP4, MP3, DOC, TXT, paste)
    ↓
1. CLASSIFY — What is it?
      → text? image? video? audio? spreadsheet? PDF? URL? code?
      → confidence score per classification
    ↓
2. EXTRACT — Get the meat out
      ├── Text/code → raw extract
      ├── Images → OCR + describe (vision model)
      ├── Video → transcribe + summarize (whisper + LLM)
      ├── Audio → transcribe + summarize (whisper)
      ├── PDF/DOC → extract text + structure (marker-pdf, pymupdf)
      ├── CSV/XLSX → parse + summarize (pandas)
      └── URLs → scrape + summarize (web extractor)
    ↓
3. INGEST — Store everywhere
      ├── AnythingLLM (knowledge base workspace)
      ├── PostgreSQL (structured records, source tracking)
      └── File system (originals + extracted versions, organized)
    ↓
4. ROUTE — Figure out who needs what
      ├── Tax liens, property data, market intel → RealEstate-Intel
      ├── Lead material, contact data → Oliabo-Lead, GotBackup, etc.
      ├── Deal signals, pricing data → DealsDesk
      ├── System errors, configs, logs → Altair
      ├── Strategy, business docs → Meghan
      ├── Infrastructure docs → Hardware Fleet workspace
      ├── MLM/product intel → relevant Oliabo/GotBackup/MLM agents
      ├── Unsure / low confidence → ask Brian (one question at a time)
      └── Multi-target → fan out to all relevant agents
    ↓
5. ALERT — Push notifications
      ├── Post exact links to AnythingLLM docs
      ├── Post exact PostgreSQL record IDs
      ├── Create A2A tasks for target agents: "Go look at this, ingest it, act"
      └── Each alert includes: what was found, where it is, what needs doing
    ↓
6. FOLLOW-UP — Track lifecycle
      ├── Did the agent act on it? (poll completion status)
      ├── Mark as processed or re-route
      ├── Escalate unhandled items (>N hours without action)
      └── Close the loop: notify Brian only on unsolved blockage
```

## Routing Intelligence

The Router Agent needs to know the ecosystem's agent map intimately:

| Intel Type | Routes To | Format Examples |
|-----------|-----------|-----------------|
| Property data, tax records, real estate market | RealEstate-Intel | CSV of tax liens, PDF of county records, URL to property site |
| Lead material, contact enrichment | Oliabo-Lead, GotBackup, Vera | Email list, LinkedIn profiles, phone numbers |
| Deal hardware, pricing, Buy Score | DealsDesk | eBay listing URLs, auction results, specs sheets |
| System errors, configs, architecture docs | Altair | Log files, error traces, config YAML, network diagrams |
| Strategy, revenue, business decisions | Meghan | Business plans, competitor analysis, pitch decks |
| MLM product training, comp plans | Oliabo agents, GotBackup | Training PDFs, compensation plan docs |
| Content, keywords, SEO | Blog Specialist, SEO Scout | SEO reports, keyword CSVs, content drafts |
| Unknown / ambiguous | Ask Brian (one question) | New file format, cross-domain intel |

## Design Principles (from Brian)

1. **Intelligent, not rule-based** — Must use actual LLM reasoning for routing decisions, not just keyword matching. Messy real-world intel doesn't fit clean regex patterns.
2. **Best of breed** — Pull patterns from Hermes (tools, A2A, skills, gateway), OpenClaw (multi-agent orchestration, workspaces), and best GitHub repos for file extraction/classification.
3. **Can ask questions** — When confidence is low on routing, ask Brian ONE QUESTION with context. This lets it learn routing patterns over time.
4. **Does NOT act on intel** — Pure routing and tracking. If intel needs processing (e.g., "analyze this tax lien CSV"), it creates an A2A task for the right agent to do the work.
5. **Universal format support** — URLs, spreadsheets, CSVs, PDFs, DOC files, JPGs, PNGs, videos, audio, text dumps. Literally anything.
6. **Everything stored** — Originals and extracted versions go to file system + AnythingLLM + PostgreSQL.

## Technology Stack Considerations

### Classification & Extraction Layer
- **File type detection:** python-magic, libmagic
- **OCR:** Tesseract + pytesseract, or marker-pdf for complex docs
- **Audio/video transcription:** faster-whisper (local, fast), or WhisperX for diarization
- **Image description:** Vision model (via vision auxiliary provider)
- **Spreadsheet parsing:** pandas (csv), openpyxl (xlsx)
- **PDF extraction:** marker-pdf (best quality), pymupdf (fast fallback), or unstructured.io
- **URL scraping:** Hermes web_extract tool, or playwright for JS-heavy sites
- **Language translation:** Any available LLM

### Routing & Intelligence Layer
- **Classification LLM:** Small, fast model for initial classification (DeepSeek Flash, Qwen 2.5 7B)
- **Routing LLM:** Smarter model for ambiguous routing decisions (DeepSeek chat, Gemini)
- **Confidence scoring:** LLM provides confidence level alongside routing decision
- **Ask Brian pattern:** Below confidence threshold → pause → ask one question → learn → proceed

### Storage Layer
- **AnythingLLM:** Primary knowledge base — full documents + extracted summaries
- **PostgreSQL:** Structured metadata — source tracking, routing history, task status, confidence scores
- **File system:** `/var/intel/` or similar organized directory for originals

### Communication Layer
- **A2A hub:** Send tasks to target agents
- **Follow-up cron:** Poll completion status, re-route unhandled items
- **Telegram (via Meghan's token):** Escalate blockers to Brian

## Implementation Approach

Two possible architectures to evaluate:

### Option A: Purpose-built Python daemon
- Lightweight, no LLM overhead per file
- Uses class-based routing for known patterns
- Routing table + confidence thresholds
- Delegates ambiguous cases to an LLM call
- Pro: efficient, cheap, fast for high-volume intake
- Con: less flexible for genuinely novel intel

### Option B: Hybrid — daemon + Hermes agent
- Python daemon handles file detection, extraction, storage (mechanical work)
- Hermes agent with full tool access handles classification, routing decisions (intelligent work)
- Daemon delegates to agent when classification confidence < threshold
- Agent can ask Brian questions when stuck
- Pro: most flexible, can handle anything
- Con: more complex, higher token cost per item

### Option C: Full Hermes agent + custom tools
- Single Hermes agent profile with custom extraction tools
- Uses Hermes skills + memory for routing table
- Can use `delegate_task` for parallel extraction
- Pro: unified codebase, leverages existing A2A/skills infrastructure
- Con: token burn per item, latency

**Recommendation:** Option B — hybrid. Cheap for common formats, smart for edge cases, can ask when stuck.

## Key Design Decisions (Still Open)

1. **Single process or microservices?** Daemon + agent could be one process or two.
2. **File intake directory or API?** Watch folder? A2A message with attachment? Webhook?
3. **Confidence threshold for "ask Brian"?** 70%? 80%? Tuneable.
4. **AnythingLLM workspace assignment** — single "Intel Intake" workspace or route to per-agent workspaces?
5. **Follow-up cadence** — how often to check if agents acted on tasks? 1h? 4h?
6. **Retention policy** — keep processed originals for N days? Archive? Delete?

## Relationship to Triage Council

The Router Agent could be the same agent as the Triage Council filter layer — or a separate agent that feeds into it. If combined, it would:
- Receive all intel from Brian
- Receive all A2A traffic from agents
- Classify and route both streams
- Maintain the communication loops for both

This is the most elegant design but also the most complex. Brian suggested this may be the same agent.
