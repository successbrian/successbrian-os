# AI Scout — Aug 25, 2026 Session Notes

## Task
Find 5-10 AI enthusiasts (ChatGPT/Claude/Gemini/prompt engineering) with real name + email, insert into `people_unified`.

## Search Platform Results

| Platform | Result |
|----------|--------|
| Reddit | 403 — bot-protected, curl blocked |
| Twitter/X | Rate-limited/blocked, curl returns login redirects |
| YouTube | About pages JS-rendered — curl extracts no contact emails |
| Quora | Bot-protected, returns 403 |
| SearXNG (web_search) | Returns ONLY generic corporate AI pages (OpenAI, Google, IBM) — zero person-level data |

**Conclusion:** web_search/SearXNG is DEAD for AI creator discovery. GitHub commit extraction is the ONLY reliable source.

## GitHub Commit Extraction — Pattern Used

```bash
# 1. Fetch commits from AI repos via GitHub API
for repo in "huggingface/transformers" "scikit-learn/scikit-learn" "rasbt/LLMs-from-scratch" \
            "mlabonne/llm-course" "OpenHands/OpenHands" "Significant-Gravitas/AutoGPT" \
            "ultralytics/ultralytics" "jasontang-ai/Context-Engineering"; do
  curl -s -H "Accept: application/vnd.github.v3+json" --max-time 10 \
    "https://api.github.com/repos/$repo/commits?per_page=15" > /tmp/commits.json
  python3 /tmp/extract_emails.py  # writes name|email pairs
done
```

### Email filtering (applied)
```bash
grep -v 'noreply\.github\.com\|@qq\.com\|@163\.com\|@189\.cn\|@foxmail\.com\|@sina.com\|@88\.com\|@naver.com\|noreply@\|webmaster@\|admin@\|users.noreply'
```

### GitHub profile name verification
```bash
# For commit authors where git name is a handle (e.g. "davidkimai"),
# resolve real name via Users API using the commit's github login:
curl -s "https://api.github.com/users/{github_login}" | python3 -c "
import json, sys
d = json.load(sys.stdin)
print(d.get('name', d.get('login', '?')))
print(d.get('bio', '?'))
print(d.get('location', '?'))
"
```

## Repos Mined & Contacts Found

| Repo | Contributor | Email |
|------|------------|-------|
| huggingface/transformers | Tarek Ziade | tarek@ziade.org |
| huggingface/transformers | Woojin Paik | woojinpaik@gmail.com |
| scikit-learn/scikit-learn | Adam Li | adam2392@gmail.com |
| scikit-learn/scikit-learn | Tim Head | betatim@gmail.com |
| scikit-learn/scikit-learn | Dea María Léon | deamarialeon@gmail.com |
| scikit-learn/scikit-learn | Lucy Liu | jliu176@gmail.com |
| ultralytics/ultralytics | Glenn Jocher | glenn.jocher@ultralytics.com |
| mlabonne/llm-course | Maxime Labonne | labonne.maxime@gmail.com |
| mlabonne/llm-course | Shrinija Kummari | shrinija@justpaid.ai |
| jasontang-ai/Context-Engineering | Jason Tang | recursive.davidkim@pm.me |
| OpenHands/OpenHands | Artem Altukhov | artem.altuhov@gmail.com |
| OpenHands/OpenHands | Engel Nyst | engel.nyst@gmail.com |
| OpenHands/OpenHands | Tim O'Farrell | tofarr@gmail.com |
| rasbt/LLMs-from-scratch | Rafli Surya Wijaya | 260355617@qq.com |

Additional repos from broader scan (emails already in DB — deduplicated via `people.emails`):
- pytorch/pytorch, mlabonne/llm-course, labmlai/annotated_deep_learning_paper_implementations, scikit-learn, OpenBB-finance/OpenBB, d2l-ai/d2l-zh, Codium-ai/AlphaCodium, f/prompts.chat, vercel/ai

## DB Deduplicated vs Existing (13,106 ai-scout entries)

```
SELECT email FROM people.emails WHERE email IN (...);
```
Returned 10 emails already in DB (Eugene Kublin, Jason Tang/ekublin, Nicholas Tindle, Reinier van der Leer, George Larson, Asgeir Thor Johnson x3, Ankan Mukherjee, Aparajeet Shadangi, Daniil Yefimov, Abhay Singh). Filtered these out.

## Final 10 Prospects Inserted (IDs 268475583–268475592)

| # | First | Last | Email | GitHub / Role |
|---|-------|------|-------|---------------|
| 1 | Tarek | Ziade | tarek@ziade.org | HuggingFace transformers, France |
| 2 | Woojin | Paik | woojinpaik@gmail.com | HuggingFace, Prof. Konkuk Univ, South Korea |
| 3 | Adam | Li | adam2392@gmail.com | scikit-learn core-dev, PhD JHU/Columbia |
| 4 | Tim | Head | betatim@gmail.com | scikit-learn core-dev, MyBinder, Switzerland |
| 5 | Dea | Léon | deamarialeon@gmail.com | scikit-learn contributor, France |
| 6 | Glenn | Jocher | glenn.jocher@ultralytics.com | YOLO/Vision AI, Ultralytics founder |
| 7 | Maxime | Labonne | labonne.maxime@gmail.com | Head of Post-Training @ Liquid AI |
| 8 | Jérémie | Boisberranger | jeremie@probabl.ai | scikit-learn contributor |
| 9 | Shrinija | Kummari | shrinija@justpaid.ai | LLM course contributor |
| 10 | Aston | Zhang | asv325@gmail.com | D2L (Dive into Deep Learning) |

## Insertion Pattern (Python/psycopg2, cron mode)

```python
# write_file to /tmp/insert.py, then: python3 /tmp/insert.py
import psycopg2
conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian",
                        database="people_unified")
conn.autocommit = False
cur = conn.cursor()

for first, last, email, tags in prospects:
    cur.execute(
        "INSERT INTO people.people (id, first_name, last_name, source, tags, status) "
        "VALUES ((SELECT nextval('people.people_id_seq')), %s, %s, 'ai-scout', %s, 'new')",
        (first, last, tags))
    cur.execute("SELECT currval('people.people_id_seq')")
    pid = cur.fetchone()[0]
    cur.execute(
        "INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'ai-scout') "
        "ON CONFLICT DO NOTHING", (pid, email))

conn.commit()
```

**PG connection note:** `/home/successbrian/.secrets/pg_pass` does NOT exist in this environment — psql uses Unix socket peer authentication as user `successbrian`. `PGPASSWORD=$(cat ...)` silently fails (cat returns error) but psql still works since no password is needed for socket connections.

## Skipped (duplicate names in DB)
- **Lucy Liu** — 18 existing "Lucy Liu" entries (name collision, different person but skipped to avoid confusion)
- **Jason Tang** — 2 existing "Jason Tang" entries (different email, but name match)
