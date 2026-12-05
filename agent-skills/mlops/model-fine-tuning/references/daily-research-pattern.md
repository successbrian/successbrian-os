# Daily Research Pattern

Automated daily deep research using the ecosystem's research pipeline. Set up as a cron job (8am Mon-Fri) that picks a topic, runs research, and delivers a structured brief.

## Cron Job Setup

```bash
hermes cron create \
  --name "Daily deep research run" \
  --schedule "0 8 * * 1-5" \
  --prompt "Run a daily deep research task..." \
  --enabled-toolsets web,terminal,file
```

The cron prompt should be self-contained — it runs with no chat context. Include topic priority, output format, and delivery instructions.

## Topic Priority

1. **Primary — Current business need** (June/July: Oliabo — lead sources, event strategies, competitor tactics)
2. **Secondary — AI/ML** (new fine-tuning techniques, smaller models worth testing, training optimizations)
3. **Tertiary — Content marketing** (blogging, video growth, platform-specific strategies)
4. **Lateral** — adjacent industries, new tools, model developments

If Brian asked a question yesterday that wasn't fully answered, that's today's topic. If a brain is underperforming on a specific domain, research that domain to generate better training data.

## Research Methods

### Method A — Full Pipeline (when GGUFs exist)
Use `deep_research_worker_v2.py` — 12 chapters × 3 passes (investigate → fact-check → gap analysis). Uses DeepSeek API for analysis. Best for complex topics.

### Method B — Direct Web Research (current default)
Web search across 3-5 angles on the topic, read top sources, synthesize findings. Faster, no API cost. Use this when the full pipeline would be slow or expensive.

### Method C — Combined
Run direct web research first to scope the topic. If it's complex enough, escalate to the full pipeline.

## Output Format

Save to `/home/successbrian/memory/daily-research/YYYY-MM-DD.md`:

```markdown
# Daily Research — YYYY-MM-DD

## Topic
[The research question]

## Key Findings
- [3-5 bullet points with data where possible]

## Actionable Insights
- [What Brian/ecosystem should DO with this]

## Sources
- [URLs consulted]

## Follow-up Questions
- [Questions worth exploring next]
```

## Training Data Extraction

After research is complete, extract high-signal findings as training pairs:
- Train into the relevant model (scout, altair, content-creator)
- 3-5 pairs max per research run
- Focus on actionable knowledge, not trivia

## High-Signal Data Capture

When the user gives:
- **A comprehensive vision/charter** → train it immediately as multi-pair batch (12+ pairs today proved valuable)
- **A correction** → train the corrected version immediately (this is the highest-signal data — the user's frustration or correction is gold)
- **A new policy/rule** → train it into every affected model

Pattern: user instruction → DB write → confirm. No delays, no batching for "later." Corrections fixed same-turn outperform data collected hours later.

## Schedule Context

- **June 15-28:** Research runs daily but Brian may check results same-day
- **June 29 onward:** Brian works Crew2 8am-4:30pm Mon-Fri. Research runs during his work hours and is ready when he checks in before/after.
