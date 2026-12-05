# Bus Report Format

Two daily reports: morning (6:30am) and afternoon (4:30pm). Both optimized for phone reading on a bus. Brian is tired. He has 5-7 minutes.

## Rules

- Emoji as visual anchors (🌅 morning, 🚌 afternoon, 🧠 training, 🏆 wins, ⚠️ needs attention)
- No paragraphs longer than 3 lines
- Numbers, not adjectives: "47 leads enriched" not "good throughput"
- **Never write "everything was quiet."** That means you didn't look hard enough. Find the action. If the system is truly doing nothing, report THAT as the problem.
- Every stale item requires: age, owner, root cause, plan to fix
- Name names: which agent? which script? which error?
- If nothing needs Brian: "Nothing needs your attention. System ran clean today."
- Report what was VERIFIED, not what was delegated

## Morning Bus Report (6:30am)

```
━━━━━━━━━━━━━━━━━━━━━━━━━━
🌅 GOOD MORNING — {date} 6:30am
━━━━━━━━━━━━━━━━━━━━━━━━━━

🧠 BRAIN TRAINING
Step X/709 (Y%) | Loss: Z→A | ETA: ~X hours
[Status: ran all night / crashed / completed?]

🌙 OVERNIGHT (2am-6am)
[What ran during the deepnight window. Meghan's dreams. DB maintenance.]
[If nothing ran, that's a problem — the window exists for a reason.]

⚠️ NEEDS ATTENTION TODAY
[Stale items. Unresolved discrepancies. Anything that will bite during Crew 2.]
[If nothing: "Clean slate. System is healthy going into the workday."]

📊 SYSTEM PULSE
Training: step X/Y | Active agents: Z | Disk: A% | RAM: B GB free

🔮 TODAY'S OUTLOOK
[One sentence. What's likely to happen today?]

━━━━━━━━━━━━━━━━━━━━━━━━━━
```

## Afternoon Bus Report (4:30pm)

```
━━━━━━━━━━━━━━━━━━━━━━━━━━
🚌 ALTAIR DAILY — {date}
━━━━━━━━━━━━━━━━━━━━━━━━━━

🏆 TODAY'S WINS
[3-5 actual accomplishments. Real numbers. Named agents.]
["Oliabo edina enriched 47 leads" not "everything was fine."]
[Autonomous problem-solving called out by name.]

🔥 NEEDS ATTENTION
[Stale/broken/blocking items. Specific: age, owner, root cause, plan.]
[NO stale item without explanation. Remove section if nothing needs attention.]

📊 BY THE NUMBERS
Training: Step X/Y (Z%) | Loss: A→B | ETA: ~C hours
Enrichment: D emails | E tasks | F agents active
System: Disk G% | RAM H GB | I active Hermes agents

🔍 DISCREPANCIES
[New ones listed. Auto-resolved noted. Skip section if none.]

💡 TOMORROW
[One sentence. What should get attention first when the system wakes up?]

━━━━━━━━━━━━━━━━━━━━━━━━━━
```

## Meghan's Dream Section (appears in morning report)

Meghan's overnight findings get their own section between OVERNIGHT and NEEDS ATTENTION:

```
💭 MEGHAN'S DREAMS
[Observations from her 4 overnight cycles]
[Auto-resolved: N dead goals archived]
[Money opportunities identified: N, awaiting Brian review]
[Revenue stream rankings: top 3 with scores]
[Research tasks routed to Altair: N]
```

## Delivery

Reports are delivered via Hermes cron with `deliver: local` — they appear in Brian's chat. The morning report fires at 6:30am CT, the afternoon at 4:30pm CT, both Mon-Fri.
