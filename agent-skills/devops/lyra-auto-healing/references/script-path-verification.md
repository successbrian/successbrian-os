## Script Path Verification (Added July 2026)

When cron jobs fail with "Script not found", verify the actual script location:

```bash
# Check what paths crons expect
hermes cron list | grep -A2 "Script:"

# Scripts may point to /home/agents/workspace/scripts/ but actually live in:
/home/successbrian/.hermes/profiles/<profile>/scripts/
/home/successbrian/.hermes/scripts/

# Fix: Update the cron job's workdir + script path, or reinstall missing scripts
hermes cron update --job_id <id> --script scripts/<actual_script> --workdir /home/successbrian/.hermes/profiles/altair
```

**Common pattern:** Scripts in `/home/agents/workspace/scripts/` may have been moved during re-organization. Check `ls -la /home/agents/workspace/scripts/` first.