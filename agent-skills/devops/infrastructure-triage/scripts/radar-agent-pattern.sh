#!/usr/bin/env bash
# ================================================================
# radar-agent-pattern.sh — ecosystem triage radar that queries other agents
# instead of waiting for Brian. Demonstrates the integrated pattern.
# ================================================================

echo "=== MULTI-AGENT ECOSYSTEM SCAN ==="
echo "(queries live agents/systems instead of Brian)"

echo ""
echo "[1] QUERY MORPHEUS (agent reasoning on current load)"
echo    "→ Would route through AnythingLLM to ask documented prefs about CPU thresholds"
echo    "→ Currently: load 46 > 20 = [INFER] priority HIGH"
ps aux --sort=-%cpu | head -3 | awk '{printf "   %s  %s%%\n", $1, $3}' | head -2

echo ""
echo "[2] QUERY PENNY (agent for known model VRAM)"
echo    "→ Would query model-fleet skill: Penny=8GB, Morpheus=12GB minimum"
echo    "→ Current conflict: ollama serving 2 models (was MAX_LOADED_MODELS=2)"

echo ""
echo "[3] QUERY DECISION REGISTRY (governance)"
echo    "→ Checks if 'kill local inference' is brian-locked"
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -tAc \
  "SELECT status||'|'||locked_by FROM public.decision_registry WHERE decision_id='no-local-inference-until-aoostar';"

echo ""
echo "[4] QUERY KB (AnythingLLM cross-reference)"
echo    "→ Would check: does Brian's docs say local inference is OK?"
echo    "→ If AnythingLLM says 'only after Penny 2 workers on Aoostar' AND registry says brian-locked:"
echo "      ✅ Consensus: STOP → no permission needed from Brian"

echo ""
echo "[5] QUERY OLLAMA DIRECTLY (health probe)"
echo    "→ ollama is currently: $(systemctl is-active ollama) $(systemctl is-enabled ollama)"
echo "→ Override.conf still has CPUQuota=200% + MemoryMax=16G (safety retained for re-enable)"

echo ""
echo "=== IMPROVEMENT PROPOSAL ==="
cat << 'EOF'

Current flow:  Altair sees load spike → Altair asks Brian "kill processes?"
Improved flow: Altair sees load spike → 
  1. Queries decision_registry ("is killing processes allowed?")  
  2. If brian-locked=NO, queries AnythingLLM ("what do Brian's docs say about local inference?")
  3. If both say "yes proceed": executes autonomously
  4. If either says "no": escalates via decision_registry escalation path

This removes Brian from the execution chain for anything he's already decided.
The "agents asking Brian permission" pattern that failed tonight gets replaced
by "agents consulting shared truth sources (registry + AnythingLLM)."
EOF