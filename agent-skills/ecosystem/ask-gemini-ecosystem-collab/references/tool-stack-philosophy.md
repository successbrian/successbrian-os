# Brian's Tool Stack Philosophy — Paul Ponna First

## The Rule
1. **Paul Ponna tools first** — clonevoices.ai, talkingphotos.ai, and any other Paul Ponna software
2. **Free/open-source second** — n8n, FFmpeg, Whisper, yt-dlp, OBS, Puppeteer
3. **Build our own third** — self-built CapCut engine, Canva engine, clipping engine, video assembler
4. **Pay only if it prints money** — only SaaS that directly generates revenue

## Gemini Recommendations vs Brian's Actual Stack

| Function | Gemini Said (Paid) | Brian Uses |
|----------|-------------------|------------|
| Voice cloning | ElevenLabs ($99+/mo) | clonevoices.ai (Paul Ponna) |
| Talking head video | HeyGen ($49+/mo) | talkingphotos.ai (Paul Ponna) |
| Video clipping | OpusClip/Vizard ($50-200/mo) | Self-built (FFmpeg + Whisper) — goal 160 |
| B-roll / AI visuals | Runway/Kling ($30-100/mo) | Gemini (free) + Veo (free daily) + OBS (free) |
| Image generation | Midjourney ($30/mo) | Gemini Nano Banana (free) |
| Video clips | Various paid | Veo (free daily quota) — goal 167 |
| API routing | n8n (free self-hosted) | n8n (free) ✓ |
| Graphic design | Canva ($15/mo) | Self-built Canva engine — goal 168 |
| Video editing | CapCut/Premiere ($) | Self-built CapCut engine — goal 169 |

## Cost Principle
Build infrastructure tools once (one-time cost). Rent only revenue-generating tools (monthly cost). Never pay monthly for something you can build once. The self-built tools are the moat — they compile over time and nobody else has them.
