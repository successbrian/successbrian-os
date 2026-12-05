# Gemini Deep Research Methodology

Brian uses Gemini during Idemia work hours to research hardware, models, and strategy. 
Altair stores all findings, updates the knowledge base, and feeds new questions.

## Workflow

1. **Altair crafts questions** — 3-6 per round, across categories (GPU, training, power, DB, etc.)
2. **Brian pastes into Gemini** during Idemia hours (sitting at laptop, paid research time)
3. **Gemini answers** → Brian shares with Altair
4. **Altair stores in PostgreSQL**: `altair.research_insights`
5. **Altair writes markdown**: `/home/dealsdesk/research/deep_dive_YYYY-MM-DD.md`
6. **Altair commits to git**: `git commit -m "research: round N — <summary>"`
7. **Key findings update hardware targets**: priorities, notes, kill decisions
8. **Next round questions** stored in `/home/dealsdesk/research/20_rounds.md`

## Storage Tables

### altair.research_insights
```sql
category TEXT,        -- hardware, models, strategy, prices, power, training
question TEXT,         -- the exact question asked
key_findings TEXT[],   -- array of bullet points
actionable BOOLEAN,    -- can we act on this?
impact TEXT,           -- HIGH/MEDIUM/LOW
```

### altair.hardware_targets (updated from findings)
- priority changes based on research (e.g., R720 priority 2→5 after DDR3 finding)
- notes updated with kill decisions and rationale
- new targets added (R730, RTX 3060, RX 6800)

### altair.hardware_price_history
- every price check recorded
- enables trend analysis over time
- distinguishes verified purchases from market research

## 20-Round Framework

Full framework at `/home/dealsdesk/research/20_rounds.md`. Categories:
- Rounds 1-2: DDR5 landscape, Strix architecture, used GPU, DDR3 vs DDR4
- Rounds 3-4: GPU deep dive, training requirements
- Rounds 5-8: Power/cooling, DB scaling, agent orchestration, model selection
- Rounds 9-12: Scraping, pricing engine, Telegram, disaster recovery
- Rounds 13-16: Monitoring, security, cost optimization, future hardware
- Rounds 17-20: Competitive landscape, edge cases, team/process, big picture

## Key Findings So Far (Rounds 1-4)

- DDR5 memflation: No relief until 2028. AI eating 60% of supply.
- EVO-X2 $1,499 = training king. F5A+RAM costs MORE.
- R720 KILLED: DDR3 chokes, power hog, $170 energy tax over 2 years.
- P40 KILLED: No Tensor Cores. RTX 3060 12GB at $225 is the better buy.
- Training floor: 48GB VRAM. EVO-X2 or cloud GPU at $1/hr.
- Dataset: 500 examples = prototype. 1,000-2,000 = sweet spot.

## Brian's Idemia Research Hours

Daily cadence:
- Morning bus report (6:30am) includes "PRICES NEEDED" section
- Brian researches during Idemia work hours (sitting at laptop)
- Brian tells Altair prices whenever he's back
- Altair records via `price_update.py` or direct SQL
- Price is stored, verified flag set, trends updated
