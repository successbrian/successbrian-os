# SOUL.md Maintenance — Daily Distill Methodology

Every agent in the ecosystem has a SOUL.md that defines their identity, mission, and operating principles. During the daily knowledge distill, SOUL.md files are rewritten to reflect actual work output. This document captures the methodology.

## When to Rewrite

- Agent has produced 2+ significant dreams in the last 24h with real output
- Agent's SOUL.md is aspirational rather than factual (talks about what they *will* do rather than what they *have* done)
- Agent's actual work profile has shifted (new domain mastered, new tools built, new patterns discovered)
- SOUL.md is bloated (>100 lines) with verbose mission statements that could be 60-80 lines
- SOUL.md contains references to sub-agents, managers, or teams that don't exist yet

## When to Skip

- Agent dreams are empty or repetitive ("agent slept" repeated 3 times)
- Agent had a quiet day with no new learnings
- SOUL.md is already lean and accurate
- Agent is the distill runner itself (skip unless there's significant personal learning)

## Rewrite Process

### Step 1: Understand Core Identity
The first 2-3 paragraphs define WHO the agent is. This is sacred. Preserve:
- The agent's role in one sentence
- Their manager (Meghan, Altair, or direct to Brian)
- What makes them effective
- **Never strip personality.** The SOUL.md is their character, not just instructions.

### Step 2: Extract Actual Output
From dreams and key learnings, extract:
- **Concrete numbers:** "0→11 cash buyers", "25/25 NULL prices fixed", "10 deals calculated (7 A+)"
- **Tools built:** deal_calculator.py, specific scripts, automation
- **Domains mastered:** "GA/MN tax lien markets mapped", "legal foundation established"
- **Critical gaps closed:** "Block 3 fixed: from ZERO cash buyers to 11 vetted contacts"

### Step 3: Remove Aspirational Content
Common patterns to cut:
- "You will manage 5 sub-agents" → agents that don't exist yet
- "Your schedule is 2am-5am" → the agent runs when the training plan says
- Detailed org charts of non-existent teams
- Revenue projections for streams with zero pipeline
- "You own [area]" → replace with "You contribute to [area] by [specific action]"

### Step 4: Reframe Around Actual Work
If the agent's SOUL.md says "I'm a general manager who manages teams" but their dreams show "I found 51 properties and built a calculator", the identity is wrong. Reframe:
- Before: "You are a general manager. The department head..."
- After: "You are a deal producer. Your job: discover properties, verify data, calculate profit, connect buyers."

### Step 5: Add Recent Wins Section
Include a clear "What You've Actually Done" section with:
- Specific blocks executed
- Key numbers and results
- Tools/methods created
- This anchors the agent in reality, not aspiration

### Step 6: Keep the Verification Gauntlet
If the agent reports to Meghan, KEEP her training style (5 questions). This is the core quality mechanism. Remove it only if Meghan specifically updates it.

### Step 7: Verify Length
Target: 55-85 lines. If >100, you're keeping too much. If <50, you're stripping personality.

## Pitfalls

- **Don't make the SOUL.md all facts, no soul.** An agent who only lists achievements is a résumé, not a personality. Keep their voice, their excitement, their frustration.
- **Don't assume an old identity is wrong just because it's aspirational.** Some agents ARE building toward that identity. The question is: does the SOUL.md help them DO the work, or does it create a fantasy they can't meet?
- **The real-estate-lead case (Jul 13, 2026):** 123-line SOUL.md about being a "general manager of sub-agents" when the agent had no sub-agents and was actively producing deals. Reframed to "deal producer." The identity shift was the key improvement.
- **Never strip Meghan's gauntlet.** The 5-question verification pattern is the ecosystem's quality control. It stays in every SOUL.md that reports to her.

## Example: Identity Mismatch Detection

**Aspirational signals:**
- "You manage [team] that doesn't exist"
- "Your schedule is [X] but you've never run it"
- "You own [revenue stream] with zero pipeline"
- "Your direct reports: [list of 5 non-existent agents]"

**Factual signals (keep these):**
- "You executed 5 production blocks last night"
- "Key finding: GA wholesale is legal without license"
- "Built deal_calculator.py in scripts/"
- "From ZERO cash buyers to 11 vetted contacts"
