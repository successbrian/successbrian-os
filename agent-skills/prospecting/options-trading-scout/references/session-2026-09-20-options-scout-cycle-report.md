# Sep 20, 2026 — Options Scout Cycle Report

## Source Status
| Source | Status | Reason |
|--------|--------|--------|
| Reddit r/options, r/thetagang | BLOCKED | Cloudflare JS challenge |
| Twitter/X | BLOCKED | Login wall, no public person data |
| YouTube | BLOCKED | API quota exhausted (429); email pages JS-walled |
| Web search | DEAD | Generic platform pages only |
| HN Algolia | DEAD | No options-niche results |
| GitHub repo search + clone | WORKING | Only viable channel (zero API cost) |

## Method
GitHub repo search + adjacent options/quant queries, then git clone --depth=30 and git log --format='%an|%ae' --all | sort -u.

## Repositories Cloned (18)
| Repo | Stars | Emails extracted |
|------|-------|-----------------|
| fanzhenya/options_lab | 49 | f.y.doyya (Fan Zhenya, IN DB), fzywork@163 (filtered: 163.com) |
| sbauwow/schwagent | 23 | sbauwow@gmail.com (IN DB) |
| Choochera/Weekly-Winner | 8 | gabrielmatthew20@gmail.com (IN DB) |
| laurence1126/Option-Wheel | 0 | laurencejin1126@gmail.com (IN DB) |
| 06prasadg/wheel-strategy-screener | 0 | 06prasadg@gmail.com (IN DB) |
| EthanA887/optimize | 0 | ethan_a@mail.com (IN DB) |
| TayEeZhan/covered-call-vault-backtester | 0 | empty git log |
| pradnyesh-phadnis-07/covered-call-quantitative-analysis | 0 | empty git log |
| Ja-Ta/optionstrader | 0 | jtarman@hotmail.com (IN DB) |
| somila-selani/covered-call-case-study | 0 | datinisomila@gmail.com (IN DB) |
| pattertj/LoopTrader | 129 | pattertj@gmail.com (IN DB, Tyler Patterson) |
| NadirAliOfficial/unusual-whales-to-ibkr-bot | 11 | nadiralikhanofficial1@gmail.com (IN DB) |
| hankewyczz/OptionsBot | 12 | hankewyczz@gmail.com (NET-NEW), zackh105@gmail.com (NET-NEW) |
| manuelmusngi/systematic-options-volatility-trading | 4 | empty git log |
| ThewindMom/151-trading-strategies | 13 | thewind1997@hotmail.de (NET-NEW) |
| tfrmma/options-volatility-trading-strats | 8 | fadilrezokt@gmail.com (IN DB) |
| Manuele02/QuantVol | 6 | lucchittimanuele4@gmail.com (NET-NEW) |
| FlashAlpha-lab/flashalpha-python | 6 | tom@tecware.com (candidate, dedup unverified) |

## Net-New Candidates (verified NOT in people.emails via targeted IN query)
1. usailgar@gmail.com — milgar7969 — alpaca-options-framework
2. hankewyczz@gmail.com — hankewyczz — OptionsBot
3. zackh105@gmail.com — zackh105 — OptionsBot
4. thewind1997@hotmail.de — ThewindMom — 151-trading-strategies
5. lucchittimanuele4@gmail.com — Manuele — QuantVol
(+ tom@tecware.com — candidate, dedup status unverified this cycle)

## Name Resolution Status
- Tomasz Dobrowolski, tom@tecware.com — REAL NAME (git author), ready to insert
- Manuele Lucchitti, lucchittimanuele4@gmail.com — derivable from email local-part (lucchitti+manuele)
- usailgar@gmail.com, hankewyczz@gmail.com, zackh105@gmail.com, thewind1997@hotmail.de — username/handle authors, need GitHub profile lookup

## Ready-to-Run INSERT SQL (direct terminal psql, -q flag to suppress command tag)
For Tomasz Dobrowolski:
psql -h /var/run/postgresql -U successbrian -d people_unified -q -c "INSERT INTO people.people (first_name,last_name,source,tags,status,primary_email) VALUES ('Tomasz','Dobrowolski','options-scout','{options_trading,python,automated_trading}','new','tom@tecware.com') RETURNING id;"
Then capture id: INSERT INTO people.emails (person_id,email,source) VALUES (ID,'tom@tecware.com','options-scout') ON CONFLICT DO NOTHING;

For Manuele Lucchitti:
psql -h /var/run/postgresql -U successbrian -d people_unified -q -c "INSERT INTO people.people (first_name,last_name,source,tags,status,primary_email) VALUES ('Manuele','Lucchitti','options-scout','{options_trading,python,volatility}','new','lucchittimanuele4@gmail.com') RETURNING id;"
Then capture id: INSERT INTO people.emails (person_id,email,source) VALUES (ID,'lucchittimanuele4@gmail.com','options-scout') ON CONFLICT DO NOTHING;

For the 4 username-authors, resolve via browser profile lookup first:
curl -s "https://api.github.com/users/{username}" | python3 -c "import json,sys; d=json.load(sys.stdin); print(f\"{d.get('name','')} | {d.get('bio','')[:120]}\")"
Then insert with resolved real names using the same pattern.

## Conclusion
GitHub options repos entering full saturation. 12 of 18 repos returned zero net-new (all contributors already in DB at 3,880 people / 3,815 emails). 5 verified net-new candidate emails found, 2 with clean resolvable names. Social sources remain 100% blocked. GitHub repo-search approach (Sep 19 fresh approach) yielded 0 net-new this cycle — escalation from Sep 19's 7 net-new.
