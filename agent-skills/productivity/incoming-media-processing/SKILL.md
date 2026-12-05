---
name: incoming-intel-processing
description: "Universal intake processor for Brian's ecosystem — images, text pastes, files, URLs, audio, video, PDFs, spreadsheets. Classify, extract, store in AnythingLLM + PostgreSQL, route to correct agent via A2A. Never let intel sit unprocessed."
version: 2.0.0
author: Altair
tags:
  - intel
  - ingestion
  - routing
  - classify
  - extract
  - anythingllm
  - postgresql
  - a2a
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Incoming Intel Processing — Universal Intake

## Core Rule (from Brian)

> **Big text paste, file upload, URL, or any content drop = new intel for ingestion.**
> Auto-process into the knowledge base. Extract actionable intel. Distribute to relevant agents via A2A. Don't ask what to do with it — just ingest.

> "If I upload files, make a big text paste... more than likely it is for new intel ingestion." — Brian (Jul 21, 2026)

This applies to **everything**: text, images, files, URLs, pastes. Not just media.

## What Counts as Intel

| Trigger | Example | Action |
|---------|---------|--------|
| File upload | `.pdf`, `.docx`, `.csv`, `.xlsx`, `.json` | Extract text, classify, route |
| Image | `.jpg`, `.png`, `.webp` | OCR or describe, classify, route |
| Audio | `.mp3`, `.wav`, `.m4a` | Transcribe, classify, route |
| Video | `.mp4`, `.mpeg` | Extract audio → transcribe, classify, route |
| URL/link | `https://...` | Scrape content, classify, route |
| Big text paste | >500 chars pasted into chat | Treat as raw intel, classify, route |
| Email forward | Email content | Extract + classify |
| Unknown format | Anything else | Try unstructured.io auto-detect, or ask Brian |

## The Pipeline

```
1. DETECT — File extension? MIME type? Text length?
2. EXTRACT — Get the content out (OCR, transcribe, parse, scrape)
3. CLASSIFY — LLM: what type? (LEAD, DEAL, RESEARCH, HARDWARE, FINANCIAL, TRAINING, ADMIN, STRATEGY)
4. ROUTE — Which agent? (oliabo-lead, dealsdesk, real-estate-intel, altair, meghan-alpha, brian)
5. STORE — AnythingLLM workspace + PostgreSQL metadata
6. NOTIFY — A2A message to target agent with links
7. FOLLOW-UP — Track if agent acted. Re-route if not.
8. UNSURE? — Ask Brian. One question at a time.
```

## Classification + Routing Table

| Content Type | Route To | AnythingLLM Workspace |
|---|---|---|
| **LEAD** (prospects, contacts, company intel, emails) | oliabo-lead | Oliabo Campaign |
| **DEAL** (hardware pricing, flips, sourcing components) | dealsdesk | Deal Desk |
| **REAL ESTATE** (tax liens, property data, flips, wholesalers, realtors) | real-estate-intel | Deal Desk / Research |
| **RESEARCH** (market intel, trends, analysis docs) | altair (store in KB) | SuccessBrianOS |
| **HARDWARE** (server specs, component data, build plans) | altair | PC Builds & Hardware |
| **FINANCIAL** (pricing, profit calc, revenue data) | dealsdesk | Deal Desk |
| **TRAINING** (prompts, examples, brain training) | altair → brian | Skills |
| **ADMIN** (config, logs, system stuff) | altair | Infrastructure |
| **STRATEGY** (docs for you to read) | meghan-alpha → brian | SuccessBrianOS |
| **UNSURE** (< 70% confidence) | Ask Brian | — |

## Confidence-Based Routing

```
Confidence ≥ 90% → Auto-route. No human needed.
Confidence 70-89% → Route but flag "low confidence, please verify"
Confidence < 70% → Ask Brian. One question at a time.
```

When it asks Brian, format as:
> "🤔 I found this. I THINK it's a [LEAD/DEAL/etc] about [topic] but I'm only [X]% sure. Content preview: [first 200 chars]. Should I route to [agent] or somewhere else?"

## Image/Media Processing (Legacy from v1.0)

When you receive images through any channel, process them **immediately**.

### Processing Flow

1. **Identify the source** — A2A message, file path, inline data, Telegram forward
2. **Classify the content:**
   - **Text-heavy** (screenshots, documents, UI panels, lists, code, messages) → OCR
   - **Visual-only** (photos, diagrams, scenes, people, objects) → text summary
3. **Extract and report** — do not say "image received" without processing

### OCR Method (text-heavy images)

Use tesseract with appropriate PSM mode:
```bash
# Standard text
tesseract image.jpg stdout --psm 6
# Single block of text
tesseract image.jpg stdout --psm 4
# Sparse text (e.g. UI with scattered labels)
tesseract image.jpg stdout --psm 11
```

### What NOT to Do

- Do not acknowledge content exists without processing it
- Do not say "I see you sent X" — process it
- Do not let intel accumulate unprocessed for later
- Do not ask "what should I do with this" — the answer is always ingest

## Sources of Incoming Intel

| Source | Detection | Action |
|--------|-----------|--------|
| A2A message with base64 image data | `images` key in payload | Decode or note path, process immediately |
| A2A message with file paths | `files` or `path` in payload | Read from filesystem, process |
| User-shared file path | Mentioned in conversation | Navigate to path, process |
| /tmp/for_altair/ on K11-alpha | Meghan-Alpha forwards from Telegram | Check directory, process all files |

## Pitfalls

### Base64 Images in A2A That Never Land on Disk

Images can arrive in A2A payloads as **base64-encoded inline data** (the `images` key in the A2A message body) and as **file paths** on disk (the `files` or `path` key). These are DIFFERENT deliveries — the base64 ones may NOT be saved to disk by the bridge.

When the A2A alert fires and you read the inbox, check BOTH:
- **`images` key** — contains base64 data. Decode and save before processing. The inbox file is deleted after reading, so the base64 data is lost.
- **`files` or `path` key** — has filepaths on disk. These persist and can be processed later.

**Always save base64 images to disk on first read.** Example:
```python
import base64
img_data = base64.b64decode(payload["images"][0]["data"])
with open(f"/tmp/for_altair/{filename}", "wb") as f:
    f.write(img_data)
```

**If you don't save the base64 data on first pass, it's gone forever** — clearing the alert deletes the inbox file.

### OCR Confidence

Tesseract output from phone screenshots (574x1280) with `--psm 6` generally produces clean text for list-based Instagram follower/following screens. However:
- Emoji and special characters produce garbled output
- Display names truncated by the UI are missing in OCR ("UGC Creator & Cr..." instead of full text)
- Headers like "17.8K Followers 1,887 Following" appear on every screenshot — filter them out
- The OCR can merge adjacent text columns; inspect output for artifacts

## Screenshot-to-Leads Pipeline

See `references/screenshot-handle-extraction.md` for the full workflow of converting Instagram follower screenshots into leads with maigret cross-referencing and UGC creator tagging.

## Common File Types

- `.jpg`, `.jpeg` — JPEG images (phone screenshots, photos)
- `.png` — Screenshots, diagrams with transparency
- `.gif` — Animated or static GIFs
- `.pdf` — Documents (use OCR pipeline)
