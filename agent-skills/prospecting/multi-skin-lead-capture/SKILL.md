---
name: multi-skin-lead-capture
description: Multi-skin lead capture with WhatsApp verification.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Multi-Skin Lead Capture

## When to Use
Use this skill when you need to build lead capture endpoints for multiple branded skins (e.g., TrafficStreemz, CryptoStreemz) with WhatsApp opt-in verification and automatic SBOS task logging for follow-up work.

## Implementation Steps

### 1. Database Schema Preparation
For each skin table (public.trafficstreemz, public.cryptostreemz):
```sql
ALTER TABLE public.<skin>
ADD COLUMN IF NOT EXISTS whatsapp VARCHAR(20),
ADD COLUMN IF NOT EXISTS whatsapp_opted_in_at TIMESTAMPTZ NULL,
ADD COLUMN IF NOT EXISTS whatsapp_verification_token VARCHAR(64),
ADD COLUMN IF NOT EXISTS whatsapp_verification_sent_at TIMESTAMPTZ NULL;
```

### 2. Lead Capture Handler
Create HTTP server accepting POST /capture/<skin> with JSON {name, email, phone, source, utm_*, whatsapp}:
- Looks up person_id from people_unified.people by email
- Inserts into public.<skin> with captured fields + pending status defaults
- Returns {"ok": true, "lead_id": "<id>", "skin": "<skin>"}
- Enables CORS headers

### 3. WhatsApp Verification Flow
After capture:
1. Send verification link via WhatsApp (Twilio) with token
2. Verify token via /whatsapp/verify/<token> endpoint
3. Mark whatsapp_opted_in_at when verified
4. Enable Hiro.fm audio campaigns for opted-in leads

### 4. SBOS Task Logging
Log follow-up work to public.action_items:
- Build WhatsApp verification sender
- Build WhatsApp verification landing page  
- Build advanced nurture system (video, engagement tracking, AI emails)

## Critical Preferences Embedded
- Keep questions simple and direct (user feedback on complexity)
- Skin licensing means getting Gina's team to USE the skin (not resell it)
- System focuses on nurturing ALL leads to close (not promoter follow-up)
- Build outstanding AI-based nurture system to close leads

## Verification
- Test POST /capture/<skin> stores whatsapp correctly
- Verify verification flow works end-to-end
- Check SBOS action_items are created for follow-up tasks