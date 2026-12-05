# Pipeline Directory Structure

All pipeline scripts live in a single flat directory at `/home/successbrian/pipeline/`.
Symlinked from `~/.hermes/scripts/` so cron jobs (which require relative paths from the profile scripts dir) can find them.

## Why Flat

For deployment to mantis-1, mantis-2, etc., all scripts must rsync in one command:
```
rsync -av /home/successbrian/pipeline/ mantis-N:/path/to/pipeline/
```

## File Layout

```
/home/successbrian/pipeline/
├── scraper.py                  # scrape → scrape_raw
├── extractor.py                # scrape_raw → oliabo_leads
├── email-quality-manager.py    # email quality tracking + role/deceased filters
├── email-send-scheduler.py     # stagger sends across biweekly events
├── email-quality-checker.py    # find dupes & anomalies
├── email-shared-resolver.py    # social lookup for shared emails
├── city-tagger.py              # tag everything by region/country (7am daily)
├── legacy-nationwide.py        # 10K obits/day from Legacy.com (8am daily)
├── obit-miner-v2.py            # Pioneer Press obituaries (9am daily)
├── obit-llm-extractor.py       # extract survivors from obits (8:30am + 9:15am)
├── rss-news-scraper.py         # MN business news RSS
├── news-trigger-scraper.py     # trigger event discovery
├── forum-intent-monitor.py     # Reddit intent signals
├── lead-cross-enricher.py      # name → LinkedIn/email bridge
└── references/                 # strategy docs
```

Note: `~/.hermes/scripts/` files are now symlinks pointing to these real files.
