# Altair Ecosystem Analysis — 2026-08-29 19:30 CDT (:30 Past Hour)

## Executive Summary
- **DealsDesk**: 2 eBay finds/24h (last 13:33)
- **PostgreSQL**: Writes healthy — meghan-alpha 14.3k msgs (30s cycle), altair active, dealsdesk active
- **successbrian-svc**: RUNNING, delivering (just sent meghan-alpha msgs at 19:31)
- **Meghan**: meghan-alpha ACTIVE (CEO cycle every ~30s). Legacy 'meghan' silent since Aug 22
- **AnythingLLM**: HTTP 200
- **Disk**: **83% (1.5T/1.8T)** — people_unified.people 385GB + state.db files 42GB across 5 profiles
- **Memory**: 77Gi available

## Critical Issue: oliabo-edina Zombie Gateway
| Metric | Value |
|--------|-------|
| PID | 36429 |
| Started | Aug 26 (3+ days ago) |
| CPU time | 3.3h |
| state.db size | **21G** (largest of all profiles) |
| Outbox activity | **ZERO since JULY** |
| DeepSeek API | Configured but not producing |
| Waydroid dir | Present (Android experiment) |

**Diagnosis**: Gateway consuming resources (21G DB, CPU, DeepSeek quota) with zero output. 80% confidence it should be stopped.

## Growing Concern: state.db Retention
| Profile | state.db Size | Messages |
|---------|--------------|----------|
| oliabo-edina | 21G | ? |
| altair | 9.0G | 525,316 |
| dealsdesk | 4.2G | ? |
| oliabo-lead | 6.6G | ? |
| lyra | 894M | ? |
| **TOTAL** | **~42GB** | — |

- **Growth rate**: ~10GB/month
- **FTS indexes** prevent VACUUM reclaim (freelist_count = 0)
- Date range: 2026-06-09 to 2026-08-30 (altair)
- No retention policy exists

## Redis Queue Messages Pushed
```json
// Priority 2: Status update
{"from":"altair","text":"📊 :30 ECOSYSTEM PULSE...","priority":2,"urls":[]}

// Priority 1: Issue
{"from":"altair","text":"🚨 ISSUE: oliabo-edina gateway ZOMBIE...","priority":1,"urls":[]}

// Priority 3: Decision 1
{"from":"altair","text":"❓ DECISION: oliabo-edina gateway — STOP it?...","priority":3,"urls":[]}

// Priority 3: Decision 2
{"from":"altair","text":"❓ DECISION: state.db retention policy needed...","priority":3,"urls":[]}
```

## Commands Used
```bash
# Check outbox activity
psql -d ecosystem_central -c "SELECT agent, count(*), max(created_at) FROM successbrian_outbox GROUP BY agent ORDER BY max(created_at) DESC;"

# Check state.db size and message count
sqlite3 ~/.hermes/profiles/<profile>/state.db "SELECT count(*) FROM messages;"
sqlite3 ~/.hermes/profiles/<profile>/state.db "PRAGMA page_count; PRAGMA page_size; PRAGMA freelist_count;"

# Check gateway process
pgrep -f "oliabo-edina"
ps -fp <pid>

# Push to Redis
redis-cli -a RedisA2A2026SecurePass lpush successbrian:outbox '{"from":"altair","text":"...","priority":N,"urls":[]}'
```