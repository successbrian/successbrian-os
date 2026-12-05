---
name: bedroom-voice-node
description: Wyoming voice satellite for bedroom health monitoring.
tags: [voice, wyoming, satellite, bedroom, piper, whisper, health, presence]
category: devops
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Bedroom Voice Node — Wyoming Protocol Satellite with Health & Presence

## Vision

A small device on your nightstand that works like a Google Home/Alexa but:
- **Fully local** (no cloud, no Google/Amazon listening)
- **Integrated into SBOS** — query daily brief, check goals, trigger DealsDesk
- **Health partner** — monitors sleep quality, detects bedroom presence, signals ecosystem
- **Privacy-first** — wake word + STT + TTS all run locally
- **Fleet member** — registers as A2A agent, gets briefings, executes tasks

## Architecture (Health & Presence Enhanced)

```
┌─────────────────────────────────────────────────────────────┐
│                    BEDROOM NODE (Raspberry Pi 4)            │
├─────────────────────────────────────────────────────────────┤
│  Hardware:                                                  │
│  • Raspberry Pi 4 (4GB or 8GB)                             │
│  • ReSpeaker 2-Mic Pi HAT (or 4-mic for better pickup)     │
│  • Small speaker (USB or 3.5mm)                            │
│  • Optional: small display (e-ink) for status              │
│  • Optional: CO2 sensor (for air quality proxy)            │
├─────────────────────────────────────────────────────────────┤
│  Software Stack (Wyoming Protocol Stack):                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Audio I/O    │→ │ Wake Word    │→ │ STT          │      │
│  │ (wyoming-audio)   (openWakeWord)   (faster-whisper)     │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│         ↓                                            ↓       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Health/      │← │ SBOS Bridge  │← │ TTS          │      │
│  │ Presence     │    (A2A + Wyoming)   (piper)            │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│         ↓                                            ↓       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Intent       │← │ Audio Buffer │← │ Mic Activity │      │
│  │ (fsticuffs)     (sleep analysis)   (level detection)   │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                          │
                    Wyoming TCP (port 10300)
                          │
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                    K11-ALPHA (Central)                      │
├─────────────────────────────────────────────────────────────┤
│  • wyoming-whisper server (GPU accelerated STT)            │
│  • piper TTS server (fast, multi-voice)                    │
│  • SBOS Bridge: Wyoming ↔ A2A ↔ PostgreSQL                 │
│  • Briefing pipeline, fleet control, all agents            │
│  • Health/presence processor (sleep analysis)              │
└─────────────────────────────────────────────────────────────┘
```

## Health & Presence Features

### Sleep Monitoring (via audio analysis)
Using the existing ReSpeaker mic stream to estimate:
- **Sleep onset time** (when audio drops below threshold + regular breathing)
- **Sleep offset time** (when audio increases above sleep threshold)
- **Restlessness score** (audio energy variance during sleep)
- **Snore score** (low-frequency rhythmic peaks detection)
- **Sleep efficiency** (% time in bed estimated as asleep)
- **Sleep cycles** (via audio spectral changes approximating stages)

All processed locally — no audio leaves the device. Only metrics sent.

### Bedroom Presence Detection
- **Audio level monitoring** (continuous baseline)
- **Motion via audio variance** (rustling, movement)
- **Optional CO2 sensor** (exhaust proxy for occupancy)
- **WiFi/Bluetooth phone detection** (if phone carried)

### Ecosystem Signaling (via A2A)
The node publishes presence/state changes:

```
# When sleep detected (lights out + quiet + regular breathing)
{"entity": "brian", "state": "sleeping", "location": "bedroom", "timestamp": "..."}

# When awake in bed (increased audio variance, movement)
{"entity": "brian", "state": "awake_in_bed", "location": "bedroom", "timestamp": "..."}

# When up and about in room (sustained activity)
{"entity": "brian", "state": "present", "location": "bedroom", "timestamp": "..."}

# When left room (audio baseline drops for >5min + no phone)
{"entity": "brian", "state": "absent", "location": "bedroom", "timestamp": "..."}
```

Other agents subscribe and adjust:
- **DealsDesk**: When `sleeping` → scan frequency ×2 (background work)
- **Vera**: When `sleeping` → enrichment workers ×2
- **Scrapers**: When `sleeping` → increase frequency
- **Lyra**: When `sleeping` → run auto-healing checks
- **All agents**: When `present` → prepare briefing/report for wake word

### Morning Report Generation
When wake word detected + state `present`:
1. Compile sleep quality summary (from overnight analysis)
2. Pull overnight fleet accomplishments
3. Check goals progress deltas
4. Check for urgent ref-tags or alerts
5. Read weather/traffic/calendar
6. Deliver via TTS: "Good morning. Sleep score: 82/100. 3 deals found overnight. 2 goals progressed. 1 decision needed..."

## Wyoming Services (systemd on Pi)

| Service | Port | Purpose |
|---------|------|---------|
| wyoming-audio | 10300 | Mic + speaker I/O (ReSpeaker HAT) |
| wyoming-openwakeword | 10400 | Wake word (hey jarvis, okay s b o s) |
| wyoming-faster-whisper | 10301 | STT (proxy to K11 GPU) |
| wyoming-piper | 10302 | TTS (local, fast) |
| wyoming-fsticuffs | 10303 | Intent / SBOS bridge |
| wyoming-satellite | 10300 | Orchestrator |
| wyoming-health-presence | 10304 | Sleep analysis + presence detection |

## Wyoming Protocol Flow (Enhanced)

```
Audio In → wyoming-audio → 
  ├→ Wake Word → openWakeWord → [Detected] → faster-whisper → STT
  │                                   ↓
  │                             Text → fsticuffs / SBOS Bridge → Response → piper → Speaker
  │
  └→ Audio Buffer → Health/Presence → 
       [Sleep Analysis] → Metrics → (local storage + periodic A2A publish)
       [Presence Detection] → State Change → A2A publish (sleeping/awake/present/absent)
```

## Health Metrics Storage & Reporting

Local SQLite database (`/home/pi/.local/share/bedroom-voice/health.db`) stores:
- Nightly sleep metrics (onset, offset, efficiency, restlessness, snore)
- Trends over time (weekly/monthly averages)
- Correlations with next-day productivity/goals

Morning report includes:
> "Last night: Sleep efficiency 85% (7h 12m estimated sleep). Restlessness low. No snoring detected.
> Overnight: DealsDesk found 3 leads >$500. Vera enriched 1,200 contacts. 
> Goals: 2 advanced (call g-electronic, SOURCE 4x4TB NVMe). 
> One urgent ref-tag: [ref:a91f3c] needs response.
> Weather: 38°F, light rain. Traffic normal.
> Your Idemia shift starts at 5:30pm."

## Deployment Steps (Enhanced)

1. **Pi OS Lite** → hostname `bedroom-voice`, SSH, WiFi
2. **ReSpeaker HAT driver**: `git clone https://github.com/respeaker/seeed-voicecard && sudo ./install.sh && reboot`
3. **Wyoming stack** (pip or Docker): 
   ```bash
   pip3 install wyoming wyoming-audio wyoming-openwakeword \
                wyoming-faster-whisper wyoming-piper wyoming-fsticuffs \
                wyoming-satellite
   ```
4. **Health analysis deps** (lightweight):
   ```bash
   pip3 install numpy scipy scipy.io  # for audio analysis
   ```
5. **GPU STT proxy on K11**: 
   ```bash
   docker run -d --name wyoming-whisper \
     -p 10301:10301 \
     -v /models:/models \
     rhasspy/wyoming-faster-whisper \
     --model large-v3 --device cuda --compute-type float16
   ```
6. **Piper TTS local on Pi**: `pip3 install wyoming-piper` + download voice model
7. **wyoming-satellite systemd service** with wake words "hey jarvis", "okay s b o s"
8. **wyoming-health-presence systemd service** (runs sleep analysis + presence)
9. **SBOS Bridge** (A2A ↔ Wyoming glue) as systemd service
10. **Wake word training**: "okay s b o s" → 20 samples → .onnx model
11. **Integrate with briefing pipeline**: push brief to bedroom node via Wyoming TTS
12. **Health reporting**: morning report includes sleep summary

## Health Analysis Details

### Sleep Onset Detection
- Audio RMS drops below bedroom baseline + 3dB for 5+ minutes
- Zero-crossing rate shows regular breathing pattern
- Low spectral flux (stable audio spectrum)

### Sleep Offset Detection  
- Audio RMS rises above sleep threshold + sustained
- Increased zero-crossing variance (movement, awakenings)
- Higher spectral flux (changing audio environment)

### Restlessness Score
- Standard deviation of audio energy in 1Hz-4Hz band (body movements)
- Normalized 0-100 (lower = more still)

### Snore Score
- Energy in 80Hz-120Hz band with rhythmic modulation
- Peaks correlated with breathing cycle
- Score 0-100 (higher = more snoring)

### Sleep Efficiency Estimate
- Time between onset and offset = "time in bed"
- Estimated asleep time = time in bed - (restlessness periods × 2)
- Efficiency = (asleep / time in bed) × 100

All calculations use sliding windows, updated every 30 seconds.

## SBOS Integration (Enhanced)

### New A2A Topics Published
- `brian/health/sleep` — nightly sleep metrics
- `brian/presence/state` — sleeping/awake_in_bed/present/absent
- `brian/presence/location` — always "bedroom" when node online

### Agents That Subscribe & Adapt
| Agent | On `sleeping` | On `present` |
|-------|---------------|--------------|
| DealsDesk | ×2 scan frequency | normal |
| Vera | ×2 enrichment workers | normal |
| Scrapers | ×2 frequency | normal |
| Lyra | run auto-healing | idle |
| Briefing Compiler | queue report | deliver on wake word |
| All | lower priority | normal priority |

### Voice Commands (Enhanced)

| Command | Backend |
|---------|---------|
| "What's my briefing?" | briefing-pipeline → daily-brief-*.md |
| "What are my goals?" | brian_goals query |
| "How'd I sleep?" | health.db last night's metrics |
| "Trigger DealsDesk scan" | A2A → dealsdesk agent |
| "Wake up the fleet" | A2A broadcast |
| "Read my email" | sbos-email-ingestion summary |
| "Good morning" | sleep report + briefing + goals |
| "Hey Jarvis" | wake word → listen for command |

## Hardware BOM (with Health)

| Component | Recommendation | Cost |
|-----------|----------------|------|
| SBC | Raspberry Pi 4 Model B (8GB preferred) | $75 |
| Mic Array | ReSpeaker 2-Mic Pi HAT | $25 |
| Speaker | USB mini speaker (Anker SoundCore) | $25 |
| Power | Official Pi USB-C 5V 3A | $12 |
| Case | 3D printed with HAT cutout | $10 |
| Optional e-ink display | 2.13" Waveshare | $25 |
| Optional CO2 sensor | MH-Z19B (NDIR CO2) | $15 |
| **Total (core)** | | **~$147** |
| **Total with options** | | **~$187** |

## Cost

| Item | Cost |
|------|------|
| Pi 4 8GB | $75 |
| ReSpeaker 2-Mic HAT | $25 |
| USB Speaker | $25 |
| Pi Power Supply | $12 |
| Case/Enclosure | $10 |
| Optional e-ink | $25 |
| Optional CO2 sensor | $15 |
| **Total** | **~$147-187** |

## Result

- "Hey Jarvis, how'd I sleep?" → Sleep quality report via voice
- "Okay S B O S, trigger DealsDesk" → Fleet action
- "Hey Jarvis, good morning" → Full brief + sleep report + goals
- Auto background task ramp-up when sleeping detected
- Morning readiness signal when present detected
- Zero cloud — fully local, privacy-first
- Fleet peer — the node is a real SBOS agent with health awareness

## Next Steps

1. Order hardware (Pi 4 8GB + ReSpeaker 2-Mic + speaker)
2. Pi OS + ReSpeaker driver
3. Wyoming stack deploy + health analysis deps
4. "okay s b o s" wake word training (~20 samples)
5. SBOS Bridge (A2A ↔ Wyoming glue)
6. Health presence service (sleep analysis + presence detection)
7. Briefing pipeline integration
8. Test: "Hey Jarvis, how'd I sleep?" → voice response
9. Verify ecosystem scales background tasks when sleeping
10. Verify morning report includes sleep summary

---

**This makes the bedroom node a true health partner** — it doesn't just respond to commands, it actively monitors your well-being, optimizes the fleet's background work around your sleep, and gives you actionable insights each morning.

The audio-based sleep monitoring is surprisingly effective for basic metrics (onset, offset, restlessness, snore) and runs entirely locally on the Pi 4. No camera, no wearable, no cloud — just your voice assistant in the room listening passively while you sleep.