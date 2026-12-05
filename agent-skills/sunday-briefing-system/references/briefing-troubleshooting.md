# Briefing System Troubleshooting

## Symptom: `routine.py briefing start` says "No briefing file"
**Cause**: Generator hasn't run or failed. Conductor can't generate content.
**Fix**: Run `/home/successbrian/bin/altair_briefing.py` manually. Check its output in `cron.log` for errors.

## Symptom: Generator fails with 429 rate limit
**Cause**: LLM API rate-limited (was Colibri/DeepSeek). Retries back off 90s → 180s → 270s.
**Fix**: Wait for rate limit to expire, then rerun. After Oct 4 2026: verify local model is listening.

## Symptom: Generator times out on `urlopen`
**Cause**: LLM endpoint unreachable or unresponsive.
**Fix**: Check if model endpoint is running (`curl http://localhost:<port>/v1/chat/completions`). Verify network connectivity.

## Symptom: Briefing session stuck, won't advance
**Cause**: State.db session not marked as progressed. Brian's feedback not recorded.
**Fix**: `routine.py briefing next --session brief-YYYY-MM-DD-sunday --feedback "Brian's response"`

## Symptom: Old briefing reappears on `start`
**Cause**: Conductor reuses existing session in state.db.
**Fix**: Delete session from state.db or use different date/slot combination.

## Symptom: Generator produces empty briefing (0 topics)
**Cause**: LLM returned "nothing_urgent" or failed to parse response.
**Fix**: Check cron.log for LLM response. Verify second_brain has fresh entries to surface.

## Key files to check when debugging
- `~/.hermes/profiles/altair/briefings/cron.log` — generator output, LLM responses, errors
- `~/bin/altair_routines/state.db` — conductor session state
- `~/bin/altair_routines/common.py` — SQL patterns, DB connection (`-U successbrian -d ecosystem_central`)
- `/home/successbrian/bin/altair_briefing.py` — generator script, LLM endpoint config
