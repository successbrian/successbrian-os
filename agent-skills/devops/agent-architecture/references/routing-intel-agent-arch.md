# Routing & Intel Agent Architecture Reference

**Status:** Blueprint stage (Jul 21, 2026)
**Blueprint doc:** `/home/successbrian/routing-intel-agent-blueprint.md`
**Full research:** `/home/successbrian/routing-intel-agent-research.md`

## Purpose

A smart agent that ingests ANY content (text, files, images, audio, video, PDFs, spreadsheets, URLs), classifies it, extracts the meat, stores it (AnythingLLM + PostgreSQL), and routes it to the correct agent via A2A. When uncertain (<70% confidence), asks Brian one question at a time.

## Architecture Pattern

**Hub & Spoke** — the Router Agent receives all incoming intel, fans out to specialist agents. Does NOT act on anything itself — pure routing intelligence.

## Key Design Decisions

- **Build as Hermes profile** (`routing-intel-agent`) to leverage existing A2A, gateway, cron infrastructure
- **LLM classifier** with confidence scoring for routing decisions
- **Extraction pipeline**: marker-pdf (PDFs), faster-whisper (audio), trafilatura (URLs), vision_analyze (images), openpyxl (spreadsheets)
- **Storage**: AnythingLLM for permanent docs, PostgreSQL for metadata + task tracking
- **Dispatch**: A2A `message/send` for task creation, Redis `successbrian:outbox` for urgent Brian alerts

## Files

- `/home/successbrian/routing-intel-agent-blueprint.md` — Architecture blueprint
- `/home/successbrian/routing-intel-agent-research.md` — Full research output
