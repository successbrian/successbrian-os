# Alert Resolution Integration Patterns

Session-specific detail from Sep 3, 2026 cleanup session.

## Real-World Integration Examples

### 1. Lyra Pipeline Alerts Resolved (Sep 3, 2026)

**Context**: 20 stale Lyra alerts in knowledge_bridge (11+ hours old) reporting `service_down`, `pipeline_stall`, `pipeline_zero_output` for vera_enricher and pipeline components.

**Resolution**: All 20 alerts resolved via `resolve_alert()` with verification that:
- vera_enricher correctly exits when queue empty (Restart=no, expected behavior)
- Free fallback chain (kilocode → ollama) operational
- Pipeline healthcheck cron added (52b556c8469f, every 2 hours)
- MSV services: 8/8 active

**Code Used**:
```python
resolve_alert(
    fingerprint=compute_fingerprint('knowledge_bridge', alert_data),
    fix_type='auto',
    fix_details={
        'action': 'DeepSeek fallback chain activated',
        'fallbacks_used': ['kilocode/kilo-auto/free', 'kilocode/nvidia/nemotron-3-ultra:free'],
        'fixed_crons': ['965dc884b11f', 'f448bdd769a7', 'd5fce7d602b0'],
        'added_cron': '52b556c8469f (pipeline-healthcheck)',
        'service_status': 'vera_enricher behaves correctly (exits when queue empty)',
        'note': 'service_down(2) and pipeline_zero_output(1) are EXPECTED behavior'
    },
    verification_checks={
        'vera_enricher_throughput_check': 'service exits when queue empty - NORMAL',
        'llm_fallback_chain': 'kilo-auto/free operational',
        'pipeline_healthcheck_cron': '52b556c8469f added (runs every 2 hours)',
        'msv_services_active': '8/8 active',
        'fixed_crons_pinned': 'kilo-auto/free'
    },
    resolved_by='altair_cleanup'
)
```

### 2. Cron Job Fixes Resolved

**Context**: Multiple cron jobs failing due to model config drift (DeepSeek → Kilocode) and rate limits (minimax 429 errors).

**Resolution**: Pinned all broken crons to `kilo-auto/free` model:
- llm-failure-auto-fixer-monitor (965dc884b11f)
- production-reactions (f448bdd769a7)
- production-tracker-hourly (d5fce7d602b0)
- Model Health Check (6hr) (694aca41f472)
- Mountain North Research Engine (58bda4faba01)
- SBOS Project Harness (93836cc9e44d)
- SBOS Daily Goal Evaluator 4pm (635152369be1)
- Several librarian crons

**Alert Resolution Pattern**:
```python
resolve_alert(
    fingerprint=fingerprint,
    fix_type='auto',
    fix_details={
        'action': 'pinned cron to kilo-auto/free model',
        'original_error': 'config drift: DeepSeek -> Kilocode; model minimax -> kilo-auto/free',
        'crons_fixed': ['965dc884b11f', 'f448bdd769a7', 'd5fce7d602b0', ...]
    },
    verification_checks={
        'cron_model_pinned': 'kilo-auto/free',
        'no_429_errors': True,
        'cron_runs_successful': True
    },
    resolved_by='altair'
)
```

### 3. Gateway Restart Loop Resolution

**Context**: 30+ Hermes gateway processes with `--replace` flag causing restart loops, consuming ~3GB RAM.

**Resolution**: Killed all `--replace` processes, cleaned up orphaned systemd services.

**Alert Resolution Pattern**:
```python
resolve_alert(
    fingerprint=fingerprint,
    fix_type='auto',
    fix_details={
        'action': 'killed --replace gateway restart loops',
        'processes_killed': 30,
        'ram_freed_gb': 3,
        'orphaned_services_disabled': ['oliabo-detroit', 'oliabo-minneapolis']
    },
    verification_checks={
        'replace_processes': 0,
        'ram_freed_gb': 3,
        'orphaned_services_stopped': True
    },
    resolved_by='altair'
)
```

### 4. Disk Cleanup Resolution

**Context**: 72% disk usage, 491G free. Old profiles, temp files, unused models consuming space.

**Resolution**: Freed ~50GB (491G → 542G free, 69% used).

**Alert Resolution Pattern**:
```python
resolve_alert(
    fingerprint=fingerprint,
    fix_type='auto',
    fix_details={
        'action': 'disk cleanup',
        'profiles_removed': 20,
        'temp_files_removed': ['/tmp/state.db.copy (180MB)'],
        'ollama_models_removed': ['deepseek-r1', 'qwen3'],
        'cache_cleared': ['hermes cache (262MB)', '__pycache__', 'agent graveyard'],
        'journal_vacuumed': '7-day retention'
    },
    verification_checks={
        'disk_free_gb': 542,
        'disk_usage_pct': 69,
        'profiles_removed': 20
    },
    resolved_by='altair'
)
```

## Integration Pattern for Future Fixes

### In fix-registry patterns, add after successful fix:
```bash
/usr/bin/python3 -c "
import sys; sys.path.append('/home/successbrian/scripts')
from alert_resolution import resolve_alert, compute_fingerprint

# Compute fingerprint from original alert data
fingerprint = compute_fingerprint('knowledge_bridge', {
    'sender': 'lyra',
    'target': 'altair',
    'subject': '<original subject>',
    'body': '<original body>'
})

resolve_alert(
    fingerprint=fingerprint,
    fix_type='auto',
    fix_details={'action': '<what was fixed>', 'script': '<script used>'},
    verification_checks={'<check>': '<result>'},
    resolved_by='system'
)
"
```

### In lyra_pipeline_monitor.py (after auto-fix):
```python
from alert_resolution import resolve_alert, compute_fingerprint

# After successful service restart/pipeline recovery
resolve_alert(
    fingerprint=compute_fingerprint('knowledge_bridge', {
        'sender': 'lyra',
        'target': 'altair', 
        'subject': original_subject,
        'body': original_body
    }),
    fix_type='auto',
    fix_details={'action': 'restarted <service>', 'service': '<service>'},
    verification_checks={'systemctl_status': 'active', 'output_verified': True},
    resolved_by='lyra'
)
```

## Verification Checklist for Each Resolution

- [ ] Original alert fingerprint computed correctly
- [ ] Fix details capture what was actually done
- [ ] Verification checks confirm fix works (not just "restarted")
- [ ] Resolved_by identifies who/what did the fix
- [ ] Alert status moves: active → fixing → verified → resolved
- [ ] Resolution visible in `get_resolution_stats()` and daily summary