# GEMINI ROUND 16: OPERATIONAL BREADTH DIRECTIVES
**Timestamp:** Fri Jul 24 2026 | **Target:** 30 Recruits/Mo | **Engine:** K11-Alpha / VPS Hub

## Executive Priority Routing (The 80/20 Action Plan)
1. **Pipeline & Routing Fix:** Route around dead APIs (Qwen/DeepSeek/Poolside) immediately. Deploy LiteLLM/OpenRouter reverse proxy on port 4000. Set primary fallback to `openrouter/nvidia/nemotron-4-340b-instruct:free` for general reasoning (`workerbee-2`, `oliabo-lead`) and `kat-coder-core:free` for syntax/scraping.
2. **Immediate Revenue Generation:** Bypass LLM enrichment for regex-validated Fresno leads. Load the top 1,000 raw validated leads into the 7-day plain-text email/SMS outbound sequence starting tomorrow at 08:30 CDT.
3. **Hardware & Profile Cleanup:** Consolidate 86 Hermes profiles down to the 8 core operational agents (`meghan-alpha`, `oliabo-lead`, `dealsdesk`, `mavity`, `workerbee-1`, `workerbee-2`, `workerbee-3`, `vera`). Bind Gamma's dual RTX 3090s via SSH local port forwarding (`ssh -N -L 8080:localhost:8000 gamma_reverse`) to offload local inference.
4. **Channel Isolation:** Freeze all asset ingestion expansion except WhatsApp (Evolution API / Baileys). Focus 100% on WhatsApp webhook integration into N8N for instant inbound lead follow-up.
4. **7-Day Autonomous Survival:** Deploy `/home/successbrian/scripts/fleet_pulse.py` via 6-hour cron to monitor system heartbeats, enforce auto-docker restarts on stalled workers (2hr threshold), alert stakeholders via WhatsApp/Telegram (12hr threshold), and trigger Safe Survival Mode (48hr threshold).

## Actionable Math & Baseline Targets
- **Monthly Funnel Progression (10% Rule):** 7,500 Raw Contacts Touched -> 750 Active Conversations -> 150 Demos Booked -> 30 Recruits.
- **Daily Volume Requirement:** 250 contacts touched -> 25 replies -> 5 demo views -> 1 signup/day.
- **Primary Leverage Point:** Top-of-funnel reply rate. A lift from 3% to 6% cuts raw scraper lead requirements in half (3,750/mo).
