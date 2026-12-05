# Cycle #1177 Post-Resolution Evidence (Sep 16 2026)

## Re-run Result — RESOLVED ✅

Cycle #1177 ran successfully on 2026-09-16 at 01:48 CDT after SQL_FREE_EMAIL_FILTER was restored.

**Result**: 10 verified new leads from 551 deployed IDs across 4 active sources.

| Source | New Leads | Lead Details |
|--------|-----------|-------------|
| cslb_contractors | 3 | Scott Richards, Nathaly Lopez, Vicente Vargas |
| lslbc_la_contractors | 3 | Guy Frances, Glenn Mark, David Timberlake |
| npi_atlanta | 3 | Karen Amos, Brittney Bradley, Brenda Smith |
| health-scout | 1 | Haroon Ghori |

- **Total**: 10 verified new leads, 254 total in file
- **Verification PASSED**: 254/254 IDs unique, header/footer consistent
- **Last processed ID**: 288564030
- **DeepSeek balance**: Was NEGATIVE (-$0.35) at doc creation; confirmed POSITIVE ($48.70, is_available=true) at Sep 16 03:05 CDT. No longer a hard stop.

## Three-Version Filter Sync (Sep 16)

After fixing workspace root, verified all three versions:

| Version | SQL Filter Pattern | Status |
|---------|-------------------|--------|
| `/home/agents/workspace/cycle1177_find_apply.py` | Production (16 providers) | ✅ Fixed |
| `/home/agents/workspace/scripts/cycle1177_find_apply.py` | Had `|ymail` variant → **Synced** to production | ✅ Fixed |
| `/home/successbrian/gotbackup-agent-output/cycle1177_find_apply.py` | Production (16 providers) | ✅ Verified |

**Verification method**: Ad-hoc script in `/tmp/hermes-verify-*` (now cleaned up). Checked: empty filter, key providers, Python syntax compile, duplicate providers.

## Post-Resolution Open Items

1. **SQL filter pattern divergence**: cycle1177 (16 providers) vs cycle1178/1179 (17+charter) — Brian to decide canonical pattern
2. **six_state_scraper**: 0/27 yields — remove from rotation?
3. **Health-scout garbled-name blocklist**
4. **altair.second_brain table missing** from DB schema
5. **knowledge_bridge table schema** differs from SOUL.md documentation
