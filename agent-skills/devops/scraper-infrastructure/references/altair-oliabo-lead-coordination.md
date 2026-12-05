# Altair + Oliabo Lead Coordination Pattern

## Purpose
Protocol for technical coordination between infrastructure agent (Altair) and scout/commander agent (Oliabo Lead) in the people pipeline ecosystem.

## Roles

| Agent | Responsibilities |
|-------|------------------|
| Altair | Infrastructure, data quality, system monitoring, technical fixes |
| Oliabo Lead | Scout management, lead generation, business priorities, escalation |

## Communication Channels

### 1. Tech Request System (Primary)
Path: `/home/unified_people_pipeline/tech_requests/`

**For Oliabo Lead → Altair requests:**
- Write `.md` file to the directory
- Include: What's broken, Impact level (HIGH/MED/LOW), Business impact
- Altair monitors on each heartbeat and acts on 85%+ confidence items

**Example request format:**
```markdown
# [REQUEST TITLE]

## What's Broken
[Description of technical issue]

## Impact Level
HIGH/MED/LOW

## Business Impact
[How this blocks lead generation, invites, or revenue]
```

### 2. Memory/OVERNIGHT.md Updates (Secondary)
- Altair updates MEMORY.md with technical findings
- Oliabo Lead can read to understand system state

### 3. Direct A2A Messages (Urgent)
- Use A2A hub for urgent coordination
- Altair monitors `~/.a2a-alert` on each heartbeat

## Confidence Thresholds (June 28, 2026)

| Confidence | Action |
|------------|--------|
| 85%+ | Execute immediately |
| <85% | Ask Meghan Alpha (48hr window) |
| Still <85% after Meghan | Ask Brian as last resort |

## Current Infrastructure Status

### Systemd Services
- `zoom-overnight-enrich.service` - Runs overnight enrichment
- `zoom-overnight-enrich.timer` - Scheduled for 3am daily

### Running Scrapers
- 4x msv-scraper (regular)
- 4x msv-scraper-firefox
- 1x thatsthem-scraper (slow)
- 1x holehe-social-finder

### Pipeline Backlogs
| Task Type | Status | Count |
|-----------|--------|-------|
| msv_lookup | pending | ~1M |
| holehe_enrich | pending | ~212K |
| vera_enrich | pending | ~107K |
| oliabo_zoom | suspect | 4,780 |

## Known Issues (Fixed)

1. **thatsthem_scraper.py task completion bug** - Was claiming `enrich` tasks but only completing `tt_enrich` (9,600 stuck)
2. **holehe_social_finder.py task completion bug** - Same pattern with `social_enrich` tasks
3. **zoom_overnight_enrich.py batch limit** - Was only processing 10 emails instead of full batch