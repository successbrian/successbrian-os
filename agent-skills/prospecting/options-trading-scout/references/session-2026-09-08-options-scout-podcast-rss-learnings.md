# Options Trading Scout — Podcast RSS Session Learnings: September 8, 2026

## Session Overview
Date: September 8, 2026
Agent: Altair (Options Trading Scout)
Objective: Find options trading, covered calls, wheel strategy prospects via podcast RSS prospecting when primary sources are exhausted

## Key Learning: Podcast RSS as Remaining Viable Source
When GitHub commit harvesting shows `fresh=0` on both `pushed:` (time-qualified) and `sort=stars` passes, the prospect pool is truly exhausted. At this point, podcast RSS (iTunes Search API → RSS feed parsing) is the remaining viable source for fresh candidates.

This session confirmed:
- **iTunes Search API** remains accessible and returns relevant options trading podcast results
- **RSS feeds reliably contain verified contact information** as podcast directories require owners to provide valid email addresses
- **Both personal emails** (gmail.com, icloud.com, personal domains) **and platform-forwarding emails** are obtainable
- **Strict personal-domain filtering** rejects corporate/role-based domains (tastylive.com, optionalpha.com, libsyn.com, etc.)

## Script Used: improved_podcast_scout.py
- Focus: Extracting GUEST emails from episode descriptions (not just hosts)
- Personal domains only: gmail.com, outlook.com, proton.me, protonmail.com, hotmail.com, yahoo.com, icloud.com, me.com, aol.com, hey.com, pm.me, zoho.com, gmx.com, live.com
- Blocked domains: all corporate/platform domains including tastylive.com, optionalpha.com, libsyn.com, buzzsprout.com, anchor.fm, captivate.fm, megaphone.fm, podbean.com, rss.com, soundon.fm, simplecast.com, omnycontent.com, redcircle.com, pdrl.fm, feed.podbean.com, feeds.captivate.fm, feeds.megaphone.fm, rss.libsyn.com, radionetwork.libsyn.com, feeds.soundon.fm, media.rss.com, booksreader.space, theoptionsinsider.com, invest.ally.com, ally.com, themacrocompass.com, farmlandlp.com, onfinance.org, thequant.ca, echo.com, purdue.edu, uark.edu, mit.edu, harvard.edu, stanford.edu, linkedin.com, maxmedianetwork.com, whyy.org, npr.org, wbez.org, wfmt.com, thetagang.com, optionswealthacademy.com, 10minutestocktrader.com, rcm-x.com, catalystmf.com, gluskinsheff.com, gpvltd.com
- Blocked role prefixes: info, support, admin, contact, team, marketing, press, no-reply, noreply, hello, feedback, questions, sales, advertising, advertise, jobs, careers, editor, help, podcast, host, hosts, guest, guests, producer, production

## Session Execution Results
- 106 podcasts checked across 28 search terms
- 2 unique guest emails found (both already in DB):
  - ralph.summerford@gmail.com (Ralph Summerford)
  - brian.montes@icloud.com (Brian Montes)
- 0 new inserts (both emails pre-existing in people.emails)
- Summary: 0 inserted, 2 already in DB, 0 invalid

## Two-Pass GitHub Harvest Confirmation
Standard cycle workflow confirmed:
1. **Pass A**: `pushed:>YYYY-MM-DDTHH:MM:SSZ` — very fresh repos (last 1-2 weeks)
2. **Pass B**: `sort=stars` across core angles — established devs missed by time filter

**If both show `fresh=0`**: Pool exhausted. Shift to podcast RSS fallback or wait 1-2 weeks for new repo pushes.

## Recommendations
1. **When GitHub commit harvesting shows `fresh=0` on both passes**: Immediately shift to podcast RSS (iTunes Search API) as the primary fresh source
2. **Rotate search terms** to diversify: "options trading", "covered call", "wheel strategy", "credit spread", "short strangle", "put credit spread", "call credit spread", "volatility arbitrage", "theta decay", "income trading", "options profits", "theta gang", "cash secured put", "options trading", "options strategy", "0dte options", "gamma exposure"
3. **Maintain personal-domain filter list** — block all corporate/platform domains at extraction time
4. **Monitor for source unblocking**: Reddit/YouTube may become accessible if API keys rotate or infrastructure changes
5. **Keep two-pass GitHub harvest as early-exhaustion detector**: Confirms when to switch sources rather than spinning on saturated pool

## References
- skill: options-trading-scout (current session observations)
- references/exhaustion-report-sep06-2026.md — broader exhaustion confirmation
- references/session-2026-09-06-options-scout-learnings.md — Sep 6 session learnings
- references/options-scout-sep05-2026-learnings.md — Sep 5 GitHub exhaustion confirmation
- scripts/improved_podcast_scout.py — podcast RSS extraction script
- scripts/options_podcast_scout.py — original podcast RSS script