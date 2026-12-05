# Sep 19 2026 — AI Scout: GitHub Topic-Based Commit Search

**Time:** ~01:22 CDT | **Trigger:** Brian requested AI prospecting (Reddit/Twitter/YouTube/Quora)
**DB state:** 19,565 ai-scout records (above 15K saturation threshold)
**HN→GitHub matching:** 0% (permanent Sep 19+ condition)

## Platform Status
- Reddit 403, Twitter 401, YouTube JS-walled, Quora backend empty — all DEAD for individual AI prospects

## Pipeline Results

8 AI topic queries x 10 commits each = 80 commits scanned
49 unique emails found | 19 already in DB (dup) | 10 quality-selected | 3 duplicates | 7 NEW inserts (IDs 290746325-290746331)

## Quality Rejections

Generic usernames-as-names: ruv, Claude (model), DAAF Container, AAAAAAAAJ, phdsystems, NickM, butterl, Brettinhere, codephreak, pursky7468, iamone, lzvxck, dantt1002, Samanvitha510, Sumit1673, UmarGamboBorno, kolakrishna264
Invalid emails: noreply@anthropic.com, daaf@local, ben.karanja@icloud.com

## Inserted (7 new)

Jitesh Tiwari (jiteshtiwari806408@gmail.com) - AI Python
Hao Zhang (u6523462@anu.edu.au) - Neural networks, ANU
Vennisa Owusu-Barfi (vennisabarfi@gmail.com) - AI contributor
Nikita Voloboev (nikita.voloboev@gmail.com) - Computer vision
Tabish Shaikh (shaikhtabish@gmail.com) - RAG
Enrique Zetina (jenzetin@gmail.com) - Prompt engineering
Misbah Ur Rehman (misbahkhokhar4988@gmail.com) - Computer vision

## Key Lesson: Email Filter

Initial script rejected ALL gmail.com emails using "gmail" as domain substring. For AI prospecting, gmail = personal email for solo devs/entrepreneurs. Only reject institutional/fake domains.

DB: 19,565 -> 19,572 ai-scout records