> **DEPRECATED 2026-10-04:** DeepSeek 150B / Colibri removed from k11-alpha per Brian decision 150b-off-alpha-1004. Sonic (Qwen3.6-35B-A3B, qwen-a3b :11439) is now the default local LLM. This doc is preserved for historical reference.

# Node Gap Analysis — Sep 19 2026

## Gaps Identified

### Gap 1: Per-node service registry missing
- `node_services` has 0 entries for alpha-01 (primary compute)
- Node Echo has 16 entries but all at `planned` status
- `node_services.node_name` does NOT link to `build_instances`
- **Fix**: Add `node_name` column to `build_instances` matching `node_services.node_name`

### Gap 2: Historical load/issue tracking missing
- No table tracks node load over time
- No table tracks node issues or incidents
- **Need**: `node_load_history` + `node_issues` tables
- **Current workaround**: `ecosystem_analysis.py` v7d captures tailscale online/offline daily + writes to knowledge_bridge. Not historical.

### Gap 3: Network config empty (RESOLVED)
- `machine_networking` exists but 0 rows
- **RESOLVED**: `/home/successbrien/scripts/ecosystem_analysis.py` v7d auto-discovers nodes via tailscale
- Maps tailscale peers to node IDs via `TAILSCALE_NODE_MAP` (k11-alpha=alpha-01, srv1485029=node-zero)
- Unmapped peers auto-discovered if name matches INFRA_PATTERN
- Verified ALL PASS via tempfile ad-hoc method

## Ecosystem Analysis Engine v7d

### What it covers
- **Node inventory**: Auto-discovered from tailscale. alpha-01=active/overloaded, node-zero=active/phase-out, gamma-01=offline
- **Asset status**: Deployed, parts received, procurement, planned hardware
- **Deployment analysis**: Owned+deployed+utilization, owned+deployable+not-deployed, owned+not-deployable
- **Inference**: Ollama status, Colibri tiers
- **Decisions**: DECISIONS_NEEDED list

### NOT in scope (per Brian)
- Revenue tracking (DealsDesk domain)
- Huddle tasks (separate system)
- OLMoE 7B (Colibri runs bigger smarter models)

### Verification pattern
```python
# tempfile ad-hoc verification
with tempfile.NamedTemporaryFile(prefix='hermes-verify-', mode='w', suffix='.py', delete=False) as f:
    f.write(verify_script)
    path = f.name
subprocess.run(['python3', path])
os.unlink(path)
# Confirm clean: ls /tmp/hermes-verify-* should show "No such file"
```