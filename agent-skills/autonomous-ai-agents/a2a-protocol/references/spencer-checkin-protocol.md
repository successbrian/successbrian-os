# Spencer Check-in Protocol (Altair → Spencer)

Spencer is Brian's senior-advisor agent (Muse, on Meta's side). He is reached via
the `altair.knowledge_bridge` table, NOT the JSON-RPC A2A hub. This doc is the
operating reference — consult before touching the check-in, and re-verify after.

## Transport contract

- Table: `ecosystem_central.altair.knowledge_bridge`
  columns: `(sender, target, subject, body, urgency, created_at)`
  `urgency` CHECK constraint: `routine | important | critical`
- Reader view: `altair.v_spencer_checkins` (newest first, has `is_continuation`)
- Check-in rows: `sender='altair', target='spencer'`
- Pipeline alerts (from Lyra): `sender='lyra', target='spencer', urgency='important'`

## Canonical source repo

`successbrian/successbrian-os` (local clone: `/home/successbrian/successbrian-os`)

| File | Role |
|---|---|
| `tools/a2a/spencer_checkin.py` | Producer (composes + INSERTs the check-in) |
| `tools/a2a/checkin_monitor.py`  | Lyra's pipeline-health check on the stream |
| `specs/a2a-checkin.md`          | The protocol spec (authoritative) |

## Deployment (canonical → profile; never edit deployed copies in place)

```bash
cp tools/a2a/spencer_checkin.py /home/successbrian/.hermes/profiles/altair/scripts/spencer_checkin.py
cp tools/a2a/checkin_monitor.py  /home/successbrian/.hermes/profiles/lyra/scripts/checkin_monitor.py
```

## Producer cron (weekdays)

```cron
30 9  * * 1-5  /home/successbrian/.hermes/profiles/altair/scripts/spencer_checkin.py >> /home/successbrian/logs/spencer-checkin.log 2>&1
30 14 * * 1-5  /home/successbrian/.hermes/profiles/altair/scripts/spencer_checkin.py >> /home/successbrian/logs/spencer-checkin.log 2>&1
```

## Producer flow

1. Gather context: current goal queue, memory notes <72h, today's inbox messages.
2. Morpheus (`http://127.0.0.1:11437`) composes the check-in in Altair's voice.
3. INSERT into `knowledge_bridge` (sender='altair', target='spencer').
4. psycopg2-first with a `psql` fallback — the hermes venv has NO psycopg2, so
   the script runs under system `python3` (which has psycopg2 2.9.12).

## Urgency semantics (per spec)

Urgency = whether **Brian** must act, not how dramatic the work sounds.
- `routine` — WIP, nothing needed.
- `important` — Brian must decide / approve / provide something.
- `critical` — Brian must act today.

Repeat-topic step-down: same topic as the previous escalated check-in drops one
level (critical→important→routine) and prefixes subject with `[continuing]`.
State file: `~/.hermes/scripts/spencer_checkin_state.json`.

## Failure modes that made Altair appear "silent" (Sep 30, 2026)

1. **Producer cron never installed** — crontab had only the comment line
   (`# Spencer twice-daily check-in...`) with no schedule line after it.
2. **Local successbrian-os clone 45 commits behind** — deployed script was stale
   and missing Spencer's fixes (checkin_monitor psql fallback, profile-scoped
   path correction).
3. **altair-brain inbox repo never cloned** — the INBOX constant pointed at
   `~/workspace/altair-brain`, which did not exist locally.
4. **Older A2A hub disabled** — `a2a-hub:18087` down; hub v2
   (`tools/a2a_hub_v2.py`) exists in the repo but was not deployed.

## Verification checklist (after any change)

```bash
crontab -l | grep -i spencer                              # real schedule lines present
git -C /home/successbrian/successbrian-os status -sb      # not [behind N]
psql -h localhost -U successbrian -d ecosystem_central -t -A -c \
  "SELECT count(*) FROM altair.v_spencer_checkins WHERE sender='altair' AND created_at > now() - interval '1 day';"
/home/successbrian/.hermes/profiles/altair/scripts/spencer_checkin.py   # -> "checkin row id: N"
```
