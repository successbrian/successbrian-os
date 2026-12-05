# Video Intel Integration

## Video Extraction Pipeline

The video extraction system extracts structured intelligence from YouTube videos and routes it into DealsDesk databases.

### Pipeline

```
YouTube URL → video_extractor.py → JSON output → knowledge_bridge + deal_desk_intelligence → AnythingLLM
```

### Key Files

| File | Purpose |
|------|---------|
| `/home/dealsdesk/scrapers/video_extractor.py` | Main extraction script |
| `/home/dealsdesk/scrapers/video_pipeline.sh` | Full pipeline orchestrator |
| `/home/dealsdesk/scrapers/video_db_insert.sh` | PostgreSQL insert script |
| `/home/dealsdesk/scrapers/video_anythingllm.sh` | AnythingLLM workspace push |
| `/home/dealsdesk/scrapers/extracted/` | Output directory for JSON files |
| `/home/dealsdesk/scrapers/directives_oliabo_lead.md` | Oliabo Lead print directives |
| `/home/dealsdesk/scrapers/directives_dealsdesk.md` | DealsDesk print directives |

### Automated Extraction

Cron job runs every 6 hours for recurring extraction. See `video_pipeline.sh` for the full automation pattern.

### Buy Score Formula Updates from Video Intel

Add these factors to the Buy Score formula (see `directives_dealsdesk.md` for full code):

| Factor | Weight | Source |
|--------|--------|--------|
| Price floor status | 0.25 | "Current prices = last floor" |
| Supply chain disruption | 0.20 | Memory subsidies cut |
| VRAM per dollar | 0.20 | $10/GB increase metric |
| Geographic adjustment | 0.15 | UK VAT, regional pricing |
| Used market tracking | 0.10 | eBay flood expected |
| VRAM type premium | 0.10 | GDDR6/GDDR7 open market |

### Intel Sources

Video extraction is one of several "accidental intel" sources. The Intelligence Aggregator (planned) will extend this pattern to all sources: YouTube, Reddit, forums, news, market data.