---
name: presence-detection
description: "Multi-layer presence detection for Brian's ecosystem — WiFi ARP, Google Location Sharing, house vision (Frigate), audio (snore detection), Telegram status. State machine: sleeping/awake/heading_down/at_desk/away/meeting/day_off. Triggers agent behavior changes and briefing pipeline."
version: 1.0.0
author: Altair
tags:
  - presence
  - detection
  - state-machine
  - wifi
  - location
  - vision
  - audio
  - smart-home
  - fridley
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Presence Detection — Multi-Layer Brian State Machine

## Purpose

The system needs to know **where Brian is and what state he's in** without him having to tell it. This skill covers the detection layers, state machine, and the A2A broadcasting of state changes to all agents.

## Architecture Overview

```
Layer 1: Google Location Sharing (wide area, anticipatory)
  → "Brian is driving home, ETA 12 min"
  → "Brian is at a meeting location"
  → "Brian is on the property"

Layer 2: WiFi ARP (building-level, instant)
  → Pixel MAC appears on LAN → Brian is in the building
  → Pixel MAC absent for 5+ min → Brian left

Layer 3: House Vision (room-level, Fridley)
  → Frigate + Coral TPU person detection
  → Face recognition → is it Brian or someone else?
  → Room tracking: stairs? kitchen? desk? bed?

Layer 4: Audio (confirmation, Fridley)
  → Snore detection → sleeping state
  → Footsteps → heading downstairs
  → Voice commands / wake word

Layer 5: Telegram status
  → Active / away / typing
  → Cross-reference with other layers
```

## The State Machine

```
States (mutually exclusive, one active at a time):

  SLEEPING      → Snoring detected, no movement, late night
  AWAKE         → Snoring stopped, starting to move
  HEADING_DOWN  → Footsteps on stairs, heading to main floor
  KITCHEN       → In kitchen (coffee, breakfast)
  AT_DESK       → Sitting at desk, receptive to briefings
  MEETING       → Calendar event active + at desk
  AWAY          → Pixel off WiFi, no location at home
  DAY_OFF       → Weekend / couch / declared day off

Transitions:
  SLEEPING ──→ AWAKE (snoring stops, movement detected)
  AWAKE ──→ HEADING_DOWN (footsteps on stairs)
  HEADING_DOWN ──→ KITCHEN (vision sees kitchen)
  HEADING_DOWN ──→ AT_DESK (vision sees desk)
  KITCHEN ──→ AT_DESK (vision confirms desk sitting)
  AT_DESK ──→ MEETING (calendar event + desk occupied)
  AT_DESK ──→ AWAY (no Pixel on WiFi >15 min)
  AT_DESK ──→ SLEEPING (late night, no movement, snoring)
  AT_DESK ──→ DAY_OFF (vision sees couch >20 min, or weekend + casual clothes)
  AWAY ──→ (Pixel reconnects) → AT_DESK or KITCHEN depending on vision
  MEETING ──→ (calendar ends) → AT_DESK
  DAY_OFF ──→ (next morning) → SLEEPING or AWAKE
```

## Layer 2 — WiFi ARP Detection (Implemented)

### How It Works

The `presence-detector.py` script runs as a daemon on the rack:

1. Every 60 seconds, runs `arp-scan --localnet` to detect all MACs on the LAN
2. Checks if the Pixel's MAC (`cc:f4:11:ad:6e:21`) is present
3. If MAC appears after being absent → Brian arrived home
4. If MAC absent for 5+ consecutive checks → Brian left
5. Optionally checks Google Location Sharing for context
6. Broadcasts state changes to A2A hub

### Setup

```bash
# Install deps
sudo apt-get install -y arp-scan nmap

# Verify Pixel MAC
sudo arp-scan --localnet --interface eno1 | grep -i google
# Pixel OUI is cc:f4:11 (Google)

# Set env var in systemd service
PIXEL_MAC=cc:f4:11:ad:6e:21

# Systemd service (commented in presence-detector.py)
```

### Service File

```
[Unit]
Description=Brian Presence Detector — WiFi ARP + Google Location
After=network-online.target

[Service]
Type=simple
User=successbrian
ExecStart=/usr/bin/python3 /home/successbrian/scripts/presence-detector.py
Restart=always
RestartSec=10
Environment=PIXEL_MAC=cc:f4:11:ad:6e:21
Environment=SUBNET=10.0.0.0/24
Environment=INTERFACE=eno1
Environment=A2A_HUB=http://100.118.196.66:18087

[Install]
WantedBy=multi-user.target
```

### State Broadcasting

State changes are broadcast on the A2A hub so all agents react:

```json
{
  "type": "presence_update",
  "state": "home",
  "previous_state": "away",
  "timestamp": "2026-07-21T06:32:00+00:00",
  "source": "wifi_arp"
}
```

### State File

Written to `/home/successbrian/.presence_state.json` for quick lookup by other scripts:

```json
{
  "state": "at_desk",
  "last_updated": "2026-07-21T06:36:00+00:00",
  "absent_count": 0
}
```

## Layer 1 — Google Location Sharing (Anticipatory)

### Purpose

Knows Brian is *coming home* before he's on the WiFi. Enables the system to prepare: compile overnight briefs, start warming services, pre-heat the briefing queue.

### How It Works

- Brian shares his Google Maps location with a dedicated Google account
- The presence detector polls Google Location Sharing API
- Returns lat/lng + accuracy
- Compared against known home coordinates (geofence)
- Distance-from-home triggers different states:
  - >5 miles → "away"
  - <1 mile → "arriving shortly" → compile briefs
  - <0.1 mile → "on property" → wait for WiFi confirmation

### Setup

1. Google account dedicated to location sharing
2. Set `GOOGLE_LOCATION_COOKIE` env var in the service
3. Coordinates for home geofence hardcoded in script

## Layer 3 — House Vision (Planned for Fridley)

### Hardware

| Component | Purpose | Est. Cost | Deployed On |
|-----------|---------|-----------|-------------|
| Wyze Cam v3 (RTFX firmware) | Per-room camera | $30-50 each | Fridley racks |
| Google Coral TPU USB | Hardware person detection | $60 | Node Echo (X11SSL-F) — Frigate camera pipeline |
| Frigate (Docker container) | NVR + detection pipeline | Free | Node Echo (X11SSL-F) |

**Coral TPU USB** is deployed on Node Echo (X11SSL-F) for Frigate camera person detection — front door, garage, and other Fridley cameras. It is a TensorFlow Lite ML accelerator for person/object classification, NOT a GPU. It does NOT provide GPU acceleration for Android emulators.

### Detection Pipeline

1. Frigate detects motion in camera frame
2. Coral TPU classifies: person, animal, vehicle, etc.
3. If person → crop face region
4. Face recognition model (DeepStack / CompreFace / custom) → match or unknown
5. If Brian → track room position, update state machine
6. If unknown → log alert, no state change

### Room Mapping

| Camera Position | Expected State | Confidence Signal |
|-----------------|---------------|-------------------|
| Top of stairs | HEADING_DOWN (if descending) | Direction vector |
| Kitchen | KITCHEN | Presence >30s |
| Desk/office | AT_DESK | Sitting position |
| Living room couch | DAY_OFF | Sitting + relaxed posture |
| Bedroom bed | SLEEPING | Lying still + snoring audio |

## Layer 4 — Audio Detection (Planned for Fridley)

### Hardware

- Microphone array (ReSpeaker 4-Mic or similar) in stairwell ceiling + desk area
- Powered desktop speakers (Edifier R1280T or similar) for voice output

### Detection

- **Snore pattern** → SLEEPING state
- **Footsteps** + camera confirmation → HEADING_DOWN
- **Voice command** (wake word "Hey Rack" via Porcupine/openWakeWord) → intent processing

## Layer 5 — Telegram Status

Telegram provides: `online`, `offline`, `typing`, `recording`, `last_seen`. Cross-reference with other layers for state confirmation.

## What Each State Means for Agent Behavior

| State | Agent Behavior | Message Cadence |
|-------|---------------|-----------------|
| SLEEPING | Full autonomy. Batch all reports. No interruptions. | Zero. Queue everything. |
| AWAKE | Compile briefs. Wait for HEADING_DOWN or AT_DESK. | Silent. Preparing. |
| HEADING_DOWN | Finalize brief queue. Prepare voice greeting. | Silent. Last call for compilation. |
| KITCHEN | Brief queue ready. Wait for desk confirmation. | Silent. ~2 min window. |
| AT_DESK | Deliver brief (voice first, then Telegram). | Normal cadence. Questions OK. |
| MEETING | Queue everything. Only true emergencies. | Silent. Briefs held. |
| AWAY | Full autonomy. Watch for fires. | Batch updates. No interruptions. |
| DAY_OFF | Quiet mode. Emergency-only reporting. | Zero unless system is on fire. |

## A2A Broadcast Payload

```json
{
  "type": "presence_update",
  "state": "at_desk",
  "previous_state": "kitchen",
  "sources": ["wifi_arp", "vision"],
  "confidence": 0.95,
  "timestamp": "2026-07-21T06:36:00+00:00",
  "agents_to_notify": ["meghan-alpha", "mavity-zero", "lyra", "dealsdesk"]
}
```

All agents subscribe to presence updates and adjust their behavior accordingly.

## Related Skills

- `briefing-pipeline` — what happens when Brian reaches AT_DESK state
- `ecosystem-orchestration` — triage council, agent coordination, message delivery
- `redis-a2a-integration` — A2A hub transport layer for state broadcasts

## Reference Documents

- `references/fridley-intelligence-stack.md` — Full per-room hardware/software architecture for the Fridley deployment. Room layout, camera state detection, morning flow, voice briefing scripts, and hardware budget.
