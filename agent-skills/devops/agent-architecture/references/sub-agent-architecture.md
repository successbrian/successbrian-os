# Sub-Agent Architecture — Lead + Specialists Pattern

## Pattern Origin
Oliabo Lead manages 4 city scouts. Same pattern now applied to Blog Lead and Social Media Lead.

## Architecture
```
LEAD AGENT (strategy, coordination)
    ├── Sub-Agent 1 (platform specialist)
    ├── Sub-Agent 2 (platform specialist)
    ├── Sub-Agent 3 (platform specialist)
    └── Sub-Agent 4 (platform specialist)
```

## Currently Deployed

### Oliabo Lead
- Chicago Scout, Nashville Scout, Atlanta Scout, Dr. Jerry Zoom Scout

### Blog Lead
- Medium Specialist, Substack Specialist, HashrateHarbor Specialist

### Social Media Lead
- TikTok Specialist, YouTube Specialist, Rumble Specialist, LinkedIn Specialist, Instagram Specialist

## Rules
1. Sub-agents report to their lead at 2am and 5am via knowledge_bridge
2. Leads coordinate strategy — prioritize, assign, review
3. Sub-agents execute — platform-specific content, format optimization
4. Every sub-agent follows the standard agent architecture (SOUL, night shifts, dream cycle, status)
5. Leads read ALL sub-agent dreams at shift start
6. Sub-agents subscribe to their lead (not other sub-agents, unless cross-platform coordination needed)
