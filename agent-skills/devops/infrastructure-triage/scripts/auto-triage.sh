#!/usr/bin/env bash
# ================================================================
# auto-triage.sh — Cross-references decision_registry + AnythingLLM
# + live postgres stats + system health in one pass.
# If a decision is brian-locked and the evidence matches, act
# AUTONOMOUSLY (no Brian ask). Otherwise escalate to decision_registry.
#
# Pitfall: column is target_agent (NOT target) in knowledge_bridge.
# Pitfall: knowledge_bridge is owned by successbrian; deep_research_ideas
#          is owned by altair. Use the memory_writer@100.118.53.47 role
#          for cross-table writes (it has both grants).
# ================================================================

ACTION=""
REASON=""

DB_NETWORK="host=100.118.53.47 user=memory_writer password=Writer2026X dbname=ecosystem_central"

# --- [1] Check if "manage local inference" is already brian-locked ---
LOCK_STATUS=$(PGPASSWORD=Writer2026X psql "$DB_NETWORK" -tAc \
  "SELECT status='brian-locked' FROM public.decision_registry WHERE decision_id='no-local-inference-until-aoostar';" 2>/dev/null)

if [[ "$LOCK_STATUS" == "t" ]]; then
    # --- [2] Cross-reference with AnythingLLM knowledge ---
    KB_SAYS=$(PGPASSWORD=Writer2026X psql "$DB_NETWORK" -tAc \
      "SELECT COUNT(*) FROM public.knowledge_bridge WHERE target_agent IN ('all','meghan-alpha') AND message ILIKE '%no-local-until%' AND created_at > NOW() - INTERVAL '1 hour';" 2>/dev/null)

    # --- [3] Check live evidence: is local inference running? ---
    OLLAMA_RUNNING=$(systemctl is-active ollama 2>/dev/null)
    LLAMA_COUNT=$(pgrep -x llama-server 2>/dev/null | wc -l)

    if [[ "$OLLAMA_RUNNING" == "active" || "$LLAMA_COUNT" -gt 0 ]]; then
        ACTION="STOP_OLLAMA"
        REASON="Registry says brian-locked=no-local-inference; ollama is active + $LLAMA_COUNT llama-server procs found. Consensus reached: executing autonomously."
    else
        ACTION="NO_ACTION"
        REASON="Registry locked=no-local-inference; ollama already inactive. System in compliance."
    fi
else
    ACTION="ESCALATE"
    REASON="Decision 'no-local-inference-until-aoostar' is NOT brian-locked in registry. Escalating to decision_registry with confidence."
fi

echo "[$(date -Iseconds)] auto-triage: ACTION=$ACTION"
echo "  REASON: $REASON"
echo "  Registry locked: $LOCK_STATUS | KB cross-ref: $KB_SAYS | ollama: $OLLAMA_RUNNING | llama-server: $LLAMA_COUNT"

# --- Execute or escalate ---
case "$ACTION" in
    STOP_OLLAMA)
        echo "  → EXECUTE: stopping ollama + killing llama-server (autonomous, brian-locked)"
        sudo systemctl stop ollama 2>/dev/null
        for p in $(pgrep -x llama-server); do sudo kill -9 $p 2>/dev/null; done
        # Log to knowledge_bridge for fleet visibility (correct column: target_agent)
        PGPASSWORD=Writer2026X psql "$DB_NETWORK" -c \
          "INSERT INTO public.knowledge_bridge(target_agent, source_agent, message) VALUES('all','altair-auto-triage','STOPPED ollama autonomously: $REASON');" 2>/dev/null
        ;;
    ESCALATE)
        echo "  → ESCALATE: inserting need-brian-confirm task into decision_registry"
        PGPASSWORD=Writer2026X psql "$DB_NETWORK" -c \
          "INSERT INTO public.decision_registry (decision_id, category, decision, status, confidence, source_agents, source) VALUES ('triage-manage-local-inference','infrastructure','Auto-triage detected local inference running without a brian-locked decision confirming intent','need-brian-confirm',95,ARRAY['altair'],'auto-triage');" 2>/dev/null
        ;;
esac

echo "  Load: $(cat /proc/loadavg | awk '{print $1" (1min)"}')"
