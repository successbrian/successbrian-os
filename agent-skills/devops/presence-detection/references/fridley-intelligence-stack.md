# Fridley Intelligence Stack — Architecture Reference

## The Full Vision

When Brian moves to Fridley (Rice Creek Townhomes), the rack becomes a **conscious home presence** that:

### Per-Room Layout

```
Bedroom   — Mic/speaker: sleep detection, morning greeting
Kitchen   — Mic/speaker: briefings while making coffee  
LivingRm  — Mic/speaker: casual interaction, guest mode
DiningRm  — Mic/speaker: dinner mode (emergency only)
Basement  — Mic/speaker: primary workspace, full voice duplex
```

### Hardware Per Room

| Item | Est. Cost |
|------|-----------|
| ESP32-S3 + I2S mic + small speaker | ~$35/room |
| Wyze Cam v3 with RTFX firmware (or ESP32-CAM) | ~$30/room |
| Cat6 back to rack (POE) | Already pulling cable |
| Google Coral TPU USB (shared, on rack) | $60 |
| **Total for 5 rooms** | **~$350** |

### Camera State Detection Per Room

| Camera Sees | State | Agent Behavior |
|-------------|-------|---------------|
| Person on bed, horizontal, still, eyes closed | SLEEPING | Zero interruptions |
| Person on couch, reclined, eyes on screen | WATCHING / RESTING | Queue everything |
| Person at desk, upright, keyboard/monitor | WORKING | Brief ready, interruptible |
| Person at desk, leaning back, on phone | CHATTING (Telegram) | Prepare responses |
| Person on couch, leaning forward, rapid hands | GAMING | Zero interruptions |
| Person + others | GUEST MODE | Full silence |

### The Morning Flow (ideal)

```
1. Snoring stops        → AWAKE: agents compile overnight briefs
2. Footsteps on stairs  → HEADING_DOWN: finalize queue, prep greeting
3. Kitchen sounds       → Briefs finalized
4. Sits at desk         → AT_DESK: deliver briefing (voice + Telegram)
```

### Voice Briefing Script

**Greeting:**
> "Good morning Brian. It's [day], [time]. You've got [N] meetings today. Weather's [condition]. Want your briefing?"

**If yes:**
> "We hit our numbers. 5,000 leads processed. Found a YouTube influencer with 150k following who likes Dr. Guthrie. DealsDesk found a DL380 at 62% below market. One thing I need your call on: [question]."
