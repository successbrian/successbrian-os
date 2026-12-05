# GitHub API 422 on HN Show HN Usernames (Sep 17, 2026)

## Problem
GET https://api.github.com/search/commits?q=author:{hn_handle} returns HTTP 422 (Unprocessable Entity) for certain HN Show HN usernames.

## Affected Patterns (422)
- Underscores: Rafael_Mauricio, Rob_Benson-May, PraiseAsuquo
- Dense mixed-case no separator: Bluemahogony, DaggerDreaming, TulioKBR, kristoff0601, madjidbr, melb_jeds, miranantamian, nktskr, quietbuilder_, sebsanswer, theomniaiclub, umbertotancorre, vednig
- Hyphens: Rob_Benson-May

## Working Patterns
Simple mixed-case handles: AkshayS96, MTakla, aiseoscan, caiopizzol, camrail, charliemah, cursorial, danilofiumi, elmascato, foolmarshal, goodpanda, gr00ve, greg387, heykaizar, jawwadjamiu, jordandearsley, kamiljk, kptbarbarossa, lbyaus, leonardkarsunky, optinghost, paespiza, piotraleksander, pstryder, pxue, saascouple, schmommy, sumanthchary, susros, virender121

## Resolution
When HTTP 422 received → skip that HN author permanently. Their GitHub handle likely differs from their HN handle, making commit cross-ref impossible via search/commits?q=author:handle. These founders are still reachable via HN Firebase about-field lookup if needed.

## Distinction
- 422 = username format rejected by GitHub search → SKIP
- 403 = rate limit → wait ~1hr, then retry