# Aug 29, 2026 — Cron Session #3: Cache-Driven Harvest (10 leads)

## Command
```bash
python3 credit_scout_followup_harvest.py 10
```

## Result: 10 grade-3 founders inserted + fully verified

### Pipeline metrics
| Stage | Count |
|---|---|
| Cached clones discovered | 184 (`/tmp/bizcredit_repos29-49, _fresh`) |
| Unique valid emails | 35,125 |
| Founder-grade candidates (grade≥2) | 6,382 |
| Net-new inserts (of 10-cap) | 10 |
| Skipped (already in DB — indexed email dedup) | 253 |

### Inserts
| ID | First | Last | Email | Grade |
|---|---|---|---|---|
| 277826391 | Christoph | Lingg | christoph@lingg.eu | 3 |
| 277826393 | Christophe | Vienne | christophe@cdevienne.info | 3 |
| 277826394 | Claudio | Kuenzler | ck@claudiokuenzler.com | 3 |
| 277826395 | Clément | Hallet | clement@challet.eu | 3 |
| 277826396 | Clément | Duveau | clement@duveau.eu | 3 |
| 277826397 | Patrick | Cloke | clokep@patrick.cloke.us | 3 |
| 277826398 | James | Cloos | cloos@jhcloos.com | 3 |
| 277826400 | Jacob | Lamont | cob@jacoblamont.com | 3 |
| 277826401 | Samuel | Philipp | codes@samuel-philipp.de | 3 |
| 277826402 | Coen | Coppens | coen@coencoppens.nl | 3 |

### Verification (both methods)
1. **DB JOIN** — all 10 have `people.people` + `people.emails` rows linked:
   ```sql
   SELECT p.id, p.first_name, p.last_name, e.email
   FROM people.people p JOIN people.emails e ON e.person_id = p.id
   WHERE p.source='credit-scout' ORDER BY p.id DESC LIMIT 10;
   ```
2. **Cross-cache git log grep** — confirmed each email's git author display name matches stored name:
   ```bash
   for email in <comma-separated emails>; do
     for d in $(find /tmp/bizcredit_repos* -name .git -maxdepth 2 -type d 2>/dev/null); do
       git -C "$(dirname $d)" log --all --format='%an <%ae>' 2>/dev/null | grep -iF "$email";
     done;
   done 2>/dev/null | sort -u
   ```
   All 10 matched; 0 name-quality rejections needed.

### Confirmation
The cache-driven followup harvest (`credit_scout_followup_harvest.py 10`) is the **single highest-yield, zero-cost cycle** available while `/tmp/bizcredit_repos*` caches survive. It runs in ~30s, makes zero GitHub API calls (reads cached `.git` dirs directly), and consistently produces 10 clean grade-3 founders per pass. HN Algolia + comment scouting remain near-zero-yield (0.0-0.2%) — use the scouter only for fresh HN post/comment signals, not as a primary source.
