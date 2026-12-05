# Production Alert Response Checklist

## ☐ Dry Run Review
- [ ] Run `python3 production_reactions.py --dry-run`
- [ ] Review active alerts and proposed actions
- [ ] Note any alerts that would be escalated to Brian

## ☐ Execute Reactions
- [ ] Run `python3 production_reactions.py` (if dry run looks acceptable)
- [ ] Observe output for fix attempts and escalations

## ☐ Verify Fixes
- [ ] For MSV alerts: check msv_scraper.py processes and msv_date write rate
- [ ] For Vera alerts: check vera_enrich processes
- [ ] For Oliabo alerts: check oliabo pipeline entries
- [ ] For email alerts: check enriched pipeline records
- [ ] For revenue alerts: check deal pipeline and flip pipeline deals

## ☐ Handle Escalations
- [ ] If any alert was escalated to Brian, follow up via Telegram
- [ ] Provide alert details and current status

## ☐ Specific Fixes (if needed)
- [ ] MSV: `python3 production_reactions.py --fix-msv`
- [ ] Vera: `python3 production_reactions.py --fix-vera`
- [ ] Oliabo: `python3 production_reactions.py --fix-oliabo`
- [ ] Holehe: `python3 production_reactions.py --fix-holehe`
- [ ] Revenue: `python3 production_reactions.py --fix-revenue`

## ☐ Final Verification
- [ ] Re-run `--dry-run` to confirm alerts are acknowledged or resolved
- [ ] Ensure no new critical alerts have appeared