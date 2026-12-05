# Weekly Production Schedule

Substack publishes first (day before Medium teaser), Medium teaser follows with canonicalUrl.

| Publish Day | Domain | Substack Long-Form | Medium Teaser |
|-------------|--------|-------------------|---------------|
| Sunday | Health & Wellness | Substack publishes | — |
| Monday | Health & Wellness | — | Medium teaser (links to Sun Substack) |
| Monday | AI & Hardware | Substack publishes | — |
| Tuesday | AI & Hardware | — | Medium teaser (links to Mon Substack) |
| Tuesday | Business Tools | Substack publishes | — |
| Wednesday | Business Tools | — | Medium teaser (links to Tue Substack) |
| Wednesday | Personal Finance | Substack publishes | — |
| Thursday | Personal Finance | — | Medium teaser (links to Wed Substack) |
| Thursday | Crypto | Substack publishes | — |
| Friday | Crypto | — | Medium teaser (links to Thu Substack) |
| Friday | Real Estate | Substack publishes | — |
| Saturday | Real Estate | — | Medium teaser (links to Fri Substack) |
| Saturday | (blogs) | Oliabo blog + Got Backup blog | — |
| Sunday | (blogs) | Crypto blog + Real Estate blog | — |

## Auto-production cron

```bash
# Daily at 2am: produce the next Substack piece due
0 2 * * * export $(grep -v '^#' /home/successbrian/.hermes/.env | xargs) && /usr/bin/python3 /home/successbrian/.local/bin/content_producer today >> /home/successbrian/logs/content_producer.log 2>&1
```
