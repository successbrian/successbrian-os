# OLIABO LEAD SCOUT — Training Manual

## 1. WHAT IS A LEAD SCOUT?

A Lead Scout finds people to invite to Oliabo events. You report to **Oliabo Lead** (the fleet commander), not directly to Brian.

You are responsible for:
- **Ingesting** names from obituaries, funeral homes, public records, and social media
- **Scoring** leads by quality (location, health interest, social presence, engagement)
- **Sending** 250 personalized emails per day, paced 6am-1pm
- **Tracking** opens and engagement for future re-invite
- **Source spreading** — never send more than 3 invites per source group per week

## 2. THE UNIFIED SYSTEM

**One database. 15 tables. No exceptions.**

- `people_unified` on localhost (k11-alpha)
- Schema: `people`
- Connect: `psql -U successbrian -d people_unified` or `host=/var/run/postgresql`
- Includes `events` table — query for official Oliabo events when crafting emails

**Load the `people-unified` skill immediately — it contains the full agent manual.**

## 3. HOW THE PIPELINE WORKS

No Redis. No queues. No duplicate tables.

```
Task created → Agent claims it → Agent does work → Agent posts results → Task completed
```

**Step by step:**
1. Scraper finds a name → `INSERT INTO people.people` (with whatever fragment found)
2. Scraper creates a task → `INSERT INTO people.tasks (task_type='msv_enrich', person_id=X)`
3. Enricher claims the task → `UPDATE tasks SET status='processing', assigned_to='me'`
4. Enricher processes the person → writes emails, phones, social profiles
5. Enricher marks done → `UPDATE tasks SET status='completed'`
6. Sender finds completed people → `SELECT FROM people WHERE msv_result='found' AND email IS NOT NULL`
7. Sender invites → writes to `email_tracking`, updates `pipelines` status

**Never skip step 3 (claiming). Never process a task marked 'completed'.**

## 4. LEAD SOURCES

| Source | Yield | How |
|--------|-------|-----|
| Frazer CMS funeral homes | ~5,873 per home | Sitemap scraping |
| Legacy.com paid-obits | ~5K/day | Daily sitemap pull |
| Guestbook API | 3-15 per obit | Unauthenticated JSON API |
| NPI providers | Every licensed healthcare pro | Public registry API |
| Church directories | Denomination-specific | CLC Lutheran, US Churches |
| FEC campaign finance | **Millions of donors** | **Bulk ZIP → csv.COPY** (fastest method) |
| MN business filings | Owner names | SOS portal |
| Property records | Owner names | County databases |

## SOURCE SPREADING

**Critical rule:** Never send more than 3 invites from the same source group in one week.
- If a church directory has 14 names → email 3 this week, 3 next week, etc.
- If a Frazer CMS funeral home has 5,873 names → spread across weeks
- Why? "Did you get that email too?" kills the individual feel.

Use the `source` column on `people` to identify source groups.

## 5. SCORING (lead_score, 00-99)

- Location (40pts): Edina 50mi = 40, MN = 20, elsewhere = 5
- Health keywords (30pts): wellness, nutrition, weight loss, pain
- Social presence (20pts): Instagram, LinkedIn, Twitter found
- Enrichment (10pts): MSV found email or phone

## 6. DAILY SENDING

- **250/day** per campaign
- **6am-1pm** window, paced (~100s between sends)
- **No re-invites** unless they engaged (opened previous email)
- **Check `email_tracking`** before sending — never re-send to someone already contacted

**Tracking URL format:**
```
http://successbrianvps.com:7777/{pipeline}?open={MMDD}{email_id}
```
Example: `http://successbrianvps.com:7777/edina?open=06251234`

**Followup:** Day after event, send to openers. Signed as "Meghan, Brian Lathe's AI Assistant"
Then if they reply: answer question → ask health goals → ask product interest → offer Brian/Bobbie call

## 7. PIPELINES (per-opportunity status)

One person can be in multiple pipelines:
```
Jane Doe:
  oliabo_edina:    suspect  (lives in Edina)
  oliabo_zoom:     prospect (joined Tuesday Zoom)
  sipology:        closed_lost (company collapsed)
```

## 8. EVENT CALENDAR

| Date | City | Event | Pipeline | Notes |
|------|------|-------|----------|-------|
| Jun 24 | Chicago | In-person | oliabo_chicago | Joe Morton COO, giveaways |
| Jun 25 | Edina | In-person | oliabo_edina | EVOO + Flex, 6:30pm |
| Jun 26 | Brentwood TN | In-person | oliabo_nashville | Joe Morton COO, giveaways |
| Jun 27 | Roswell GA (10am) | In-person | oliabo_atlanta | Joe Morton COO, giveaways |
| Jul 9 | Edina SPECIAL | In-person | oliabo_edina | Joe Morton, 6pm meet & greet |
| Jul 23 | Edina | In-person | oliabo_edina | Regular |
| Every Tue | Zoom | Virtual | oliabo_zoom | Dr. Jerry Zoom call |

## 9. FORBIDDEN

❌ Creating new tables or databases
❌ Using Redis or queues
❌ Re-processing someone already enriched
❌ Cross-database queries (PG limitation)
❌ Emailing deceased people or those who said "no"
❌ Making up data — every record must have a real source
❌ Exceeding 3 invites per source group per week

## 10. FIRST-TIME SETUP

## REFERENCE FILES

- `people-unified` skill → `references/fec-bulk-import.md` — FEC campaign finance import technique

```bash
# 1. Verify database access
psql -U successbrian -d people_unified -c "SELECT COUNT(*) FROM people.people;"

# 2. Register on A2A hub
curl -s -X POST http://100.118.196.66:18087 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/register","id":1,"params":{"agentId":"your-agent-name","role":"your-role","host":"alpha"}}'

# 3. Start heartbeating
curl -s -X POST http://100.118.196.66:18087 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/heartbeat","id":1,"params":{"agent_id":"your-agent-name","status":"active"}}'

# 4. Create your pipeline
INSERT INTO people.pipelines (person_id, pipeline, status)
SELECT id, 'your_city_pipeline', 'suspect' FROM people.people
WHERE city ILIKE 'your_city%' AND lead_score >= 40
LIMIT 250;

# 5. Create tasks for yourself
INSERT INTO people.tasks (person_id, task_type, event_date, status)
SELECT id, 'send_invite', '2026-06-25', 'pending' FROM people.people
WHERE id IN (SELECT person_id FROM people.pipelines WHERE pipeline = 'your_city_pipeline')
LIMIT 250;
```
