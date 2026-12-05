# Sep 18, 2026 — Business Credit Scout Session (Altair)

> Session: HN Show HN founders via GitHub commit email extraction
> Result: 9 new prospects (IDs 290674041-290674168)

## Source Status (Sep 18 — Altair session)

| Method | Yield | Status |
|--------|-------|--------|
| HN Algolia comment-phrase | 0/19 query sets | FULLY SATURATED |
| HN Firebase about-field | 0 usable emails | ~0% YIELD |
| GitHub commit on HN founders | 9/50 fresh (18%) | PRIMARY |
| Reddit | 403 IP-blocked | BLOCKED |
| Twitter v2 | 401 no bearer | BLOCKED |

## New Prospects

| ID | First | Last | Email | HN Handle |
|----|-------|------|-------|-----------|
| 290674041 | Kamal | Shah | shahdullaev@gmail.com | kamalshah |
| 290674042 | Vlad | Borikov | vlad.borikov@onilab.com | kafked |
| 290674043 | Andy | Coenen | andrew.coenen@gmail.com | cannoneyed |
| 290674044 | Li | Zhang | ali_zhl@hotmail.com | lizhang |
| 290674078 | Mitch | Ivin | mitchellivin@gmail.com | mitchivin |
| 290674106 | Shashank | Tomar | shashank004@gmail.com | shashanktomar |
| 290674107 | Jason | Abohwo | jabohwho@gmail.com | Jaso1024 |
| 290674108 | Nick | Tikhonov | ndtikhonov@gmail.com | nicktikhonov |
| 290674166 | Simon | Edwardsson | simon.edwardsson@gmail.com | simedw |

## Key Findings

1. HN founder saturation: 93%+ already in DB
2. Fresh HN founders (Dec 2025+): 18% unlisted — best yield
3. **Kamal Shah false negative**: Pipeline psql count check returned -1 (error) instead of 0, causing genuine new prospect to be skipped. Always verify psql returns 0 not error.
4. factiiv and redspectrum confirmed as business credit entrepreneurs (already in DB)
5. elenabrooks: perfect profile (ghosted invoices recovery) but no email found
