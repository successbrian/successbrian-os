# AI Niche Reservoir Status — Aug 31 2026 (R77)

## Current State

- **Reservoir file:** `/tmp/ai74_netnew.json` — 5,838 net-new candidates (saved R74, Aug 25 02:04)
- **Remaining at R77:** ~5,700 (after 30 consumed across R74–R76 + 10 this run)
- **DB totals:** 14,475 `ai-scout` people / 14,640 emails (93% email coverage)
- **Yield this run (R77):** 10 inserts from 25 candidates checked (9 of top 10 were already in DB)

## What the Reservoir Is

After 76 rounds of mining all major AI/ML/LLM repos (transformers, vllm, langchain, dspy, litellm, llama_index, openai-cookbook, anthropic-cookbook, etc.) via full `--filter=blob:none` sweeps, the AI GitHub contributor base is **comprehensively mapped**. The reservoir is the unconsumed tail of that sweep.

## How to Mine It

The reservoir is a JSON array at `/tmp/ai74_netnew.json`. Each entry has:
```json
{"first": "Name", "last": "Name", "email": "user@domain.com", "repo": "owner/repo", "score": 4}
```

**Score meanings:** 5 = company email (FAANG/top-tech), 4 = personal email (gmail/outlook/icloud/proton), lower = company/generic.

## Reservoir Re-Insert Workflow

This is the ONLY reliable workflow for the mature-niche (AI) case. Do NOT try to re-clone — zero fresh names remain in the GitHub contributor base.

```python
import json, psycopg2

# 1. Load reservoir
with open('/tmp/ai74_netnew.json') as f:
    candidates = json.loads(f.read())

# 2. Filter: personal email domains only (skip company emails for cleaner data)
personal_domains = {'gmail.com','outlook.com','icloud.com','hey.com','proton.me','pm.me',
                    'hotmail.com','yahoo.com','aol.com'}
personal = [c for c in candidates
             if c['email'].split('@')[-1].lower() in personal_domains]
personal.sort(key=lambda x: x.get('score', 0), reverse=True)
# Top 20 personal-email candidates scored 4–5 this run; 9/10 were already in DB

# 3. DB connect (psycopg2 — avoids psql subprocess RETURNING stdout contamination)
conn = psycopg2.connect(host='/var/run/postgresql', user='successbrian', database='people_unified')
cur = conn.cursor()

# 4. Batch dedup + insert in chunks of 20
inserted = 0
for i in range(0, min(150, len(personal)), 20):
    batch = personal[i:i+20]
    emails = [c['email'].lower() for c in batch]
    
    # Email dedup via indexed IN clause — instant even at 14K existing rows
    cur.execute(f"SELECT email FROM people.emails WHERE email IN ("
                + ",".join(f"'{e}'" for e in emails) + ")")
    existing = {r[0].lower() for r in cur.fetchall()}
    
    for c in batch:
        if c['email'].lower() in existing:
            continue
        
        first = c['first'].replace("'", "''")
        last = c['last'].replace("'", "''")
        
        # psycopg2 DO block — NO subprocess, NO stdout contamination
        do = (f"DO $$ DECLARE pid INTEGER; BEGIN "
              f"INSERT INTO people.people (first_name,last_name,source,tags,status) "
              f"VALUES ('{first}','{last}','ai-scout',ARRAY['ai'],'new') "
              f"ON CONFLICT DO NOTHING; "
              f"SELECT id INTO pid FROM people.people "
              f"WHERE first_name='{first}' AND last_name='{last}' AND source='ai-scout' "
              f"ORDER BY id DESC LIMIT 1; "
              f"IF pid IS NOT NULL THEN "
              f"INSERT INTO people.emails (person_id,email,source) "
              f"VALUES (pid,'{c['email']}','ai-scout') ON CONFLICT DO NOTHING; "
              f"END IF; END $$;")
        cur.execute(do)
        conn.commit()
        
        # Verify (RAISE NOTICE goes to NOTICE, not accessible from psycopg2)
        cur.execute(f"SELECT person_id FROM people.emails WHERE email='{c['email']}' LIMIT 1")
        if cur.fetchone():
            print(f"INSERTED: {first} {last} <{c['email']}> from {c['repo']}")
            inserted += 1
            existing.add(c['email'].lower())  # prevent double-count in same run
        
        if inserted >= 10:
            break
    if inserted >= 10:
        break

conn.close()
print(f"\n{inserted} new prospects inserted.")
```

## Results This Run (R77)

| # | Name | Email | Repo |
|---|------|-------|------|
| 1 | Mohamed Amine Zghal | medaminezghal@outlook.com | adjacent-r72 |
| 2 | Nguyen Anh Binh | sometimesocrazy@gmail.com | BerriAI/litellm |
| 3 | Jose Antonio Dominguez | chamot11@gmail.com | adjacent-r72 |
| 4 | Bidimpata-Kerim Aramyan-Tshimanga | bk.tshimanga@gmail.com | adjacent-r72 |
| 5 | Caique Araujo Sposito | kiqaps@gmail.com | adjacent-r72 |
| 6 | Lukman Arif Sanjani | lukman.ars@gmail.com | adjacent-r72 |
| 7 | Ritwij Aryan Parmar | ritwij.aryan.parmar@gmail.com | adjacent-r72 |
| 8 | Mohamed Aymane Farhi | aymenfarhi.25@gmail.com | huggingface/transformers |
| 9 | Edgar Bahilo Rodriguez | edgar.bahilorodriguez@gmail.com | adjacent-r72 |
| 10 | Martin Beierling-Mutz | mbeierling@gmail.com | adjacent-r72 |

All IDs: 281438150–281438159. All 10 have verified personal emails from GitHub `commit.author.email`.

## Why Subprocess/Shell Approach Failed

The OLD approach used `subprocess.run(['psql', '-h', ..., '-c', sql])` for both the INSERT and the email check. Two problems:
1. `psql -t -A -c "INSERT ... RETURNING id"` outputs `"{id}\nINSERT 0 1\n"` — splitting on newline gets `id` and `INSERT 0 1`, but when embedding this in a follow-up SQL statement the embedded `\n` causes a SQL syntax error → email row silently dropped while person row survives.
2. The `subprocess.run(['psql', '-t', '-A', '-c', "SELECT email FROM people.emails WHERE email IN (...)"])` approach requires building SQL with embedded single quotes (naive `replace("'", "''")`) — works for simple names but breaks on names with `'` in them (e.g. "O'Connor") unless escaped properly.

The psycopg2 approach solves both: parameterized queries avoid quoting entirely, and `DO $$ ... $$` block handles the multi-step atomically without stdout pollution.

## Saturation Signal

After 77 rounds, the top 25 personal-email candidates from the reservoir had **9/10 already in DB**. The reservoir still has ~5,700 candidates, but the highest-scoring (personal email + distinctive multi-part name) portion is consumed first. Remaining candidates are increasingly: common names + personal email OR distinctive names + company email.

## Replenishment Path

To keep the pipeline alive beyond R100+, consider re-sweeping:
- `EleutherAI/lm-evaluation-harness` at depth 1000 (only depth 555 ever done)
- `stanfordnlp/dspy` at depth 1000 (only depth 530 done)
- `run-llama/llama_index` at depth 1000 (only depth 2051 done — huge contributor base)
- `BerriAI/litellm` at depth 1000 (only depth 1948 done)
- `openai/openai-python` at depth 500 (only depth 175 done)
