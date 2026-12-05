# Reporting Standards — Brian's Bus Reports

Brian's explicit requirements for every ecosystem report. Encode these in every report prompt. Updated Jul 5, 2026 after Brian said "I don't want to hear 'everything was quiet.'"

## Core Rules

1. **NO "everything was quiet."** If you can't find anything to report, THAT is the problem. A system doing nothing is a broken system. Report THAT.

2. **Real numbers, not adjectives.** "47 leads enriched" not "good pipeline throughput." "Enrichment at 92% accuracy" not "pipeline is working well."

3. **Name names.** Which agent? Which script? Which error? "Vera enricher recovered from holehe crash without intervention" not "enrichment self-healed."

4. **Celebrate autonomous problem-solving.** If an agent or brain solved its own problem, CALL IT OUT BY NAME. This is what Brian wants to see.

5. **Every stale item requires:** age, assigned agent, root cause, plan to fix. "instagram_bio_scrape assigned to ig_daemon — 23 days old — root cause: instagrapi client not initialized" includes all four required fields.

6. **Bus-appropriate format:** Brian reads on a phone screen on a moving bus. Emoji anchors for scannability. No paragraphs longer than 3 lines. Sections clearly headed.

7. **Dual-audience awareness:**
   - Morning report (6:30am): tired, pre-coffee, needs encouragement and orientation
   - Afternoon report (4:30pm): tired, post-work, needs substance and pride in wins

8. **Stale items are scandals.** Anything >24h unacted is a SYSTEM FAILURE. Flag it loudly. No "noted" or "observed" — "23 days with no action" demands an explanation.

9. **Remove empty sections.** If nothing needs Brian's attention, remove "⚠️ NEEDS ATTENTION" entirely. Don't write "nothing needs attention." Empty sections are noise.

## Report Sections

### Morning Report (6:30am)
- 🌙 Overnight (2am-6am) — what ran during deepnight
- 🧠 Brain Training — step, loss, ETA
- ⚠️ Needs Attention Today — stale items, unresolved discrepancies
- 📊 System Pulse — disk, RAM, active agents
- 🔮 Today's Outlook — forecast for the workday ahead

### Afternoon Report (4:30pm)
- 🏆 Today's Wins — named agents, real numbers, scripts improved
- 🔥 Needs Attention — stale items with full details
- 📊 By The Numbers — training, enrichment, agents, system
- 🔍 Discrepancies — new or unresolved
- 💡 Tomorrow — priority for the next day

## What Changed (Jul 5, 2026)

Before: reports could say "everything is quiet" and be considered successful.
After: "quiet" is unacceptable. The system must be DOING things. Reports must show ACTION.

Before: stale items got noted without urgency.
After: every stale item includes age + owner + root cause + plan. No exceptions.

Before: section was called "⚠️ Needs Attention" with content even when nothing needed attention.
After: remove the section if empty. Don't write filler.

## Accomplishment Tracking

The librarian loop now calls `scripts/track_accomplishments.py` every 30 minutes, recording:
- Training progress (step, loss, change)
- Agent tasks completed (by agent name, by task type)
- Emails enriched today
- Errors resolved today (especially yesterday's failures fixed today)
- Scripts changed today
- Stale items detected

This gives reports REAL data to work with, not just sentiment.
