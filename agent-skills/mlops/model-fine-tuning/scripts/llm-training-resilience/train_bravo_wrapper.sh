#!/bin/bash
# GPU/CPU hybrid training wrapper - uses GPU if available/runnable, falls back to CPU
# Usage: ./train_bravo_wrapper.sh

set -euo pipefail

BASE_DIR="/home/llm-training"
LOG_DIR="${BASE_DIR}/logs"
MODEL_DIR="${BASE_DIR}/models"

mkdir -p "$LOG_DIR" "$MODEL_DIR"

LOG_FILE="${LOG_DIR}/train_$(date +%Y%m%d_%H%M%S).log"

echo "Starting training at $(date)" | tee "$LOG_FILE"
echo "Model: google/gemma-4-12B" | tee -a "$LOG_FILE"
echo "Output: ${MODEL_DIR}/altair-brain-resilient" | tee -a "$LOG_FILE"

# Check PostgreSQL
check_db() {
    pg_isready -h /var/run/postgresql 2>/dev/null || return 1
}

if ! check_db; then
    echo "Waiting for PostgreSQL..." | tee -a "$LOG_FILE"
    timeout=120
    while ! check_db && [ $timeout -gt 0 ]; do
        sleep 5
        timeout=$((timeout - 5))
    done
fi

# Check ROCm availability
ROCM_AVAILABLE=""
if python3 -c "import torch; exit(0 if hasattr(torch.version, 'hip') else 1)" 2>/dev/null; then
    ROCM_AVAILABLE=$(python3 -c "import torch; print(torch.version.hip)" 2>/dev/null || echo "")
fi

if [ -n "$ROCM_AVAILABLE" ]; then
    echo "ROCm detected ($ROCM_AVAILABLE). Attempting GPU training..." | tee -a "$LOG_FILE"
    # Try GPU training with timeout (crash recovery)
    timeout 300 python3 "${BASE_DIR}/scripts/gpu_train_from_495.py" 2>&1 | tee -a "$LOG_FILE" && exit 0
    if [ $? -eq 124 ]; then
        echo "GPU training timed out or crashed, falling back to CPU..." | tee -a "$LOG_FILE"
    fi
fi

echo "Using CPU training..." | tee -a "$LOG_FILE"
# CPU training with resilience
MAX_RETRIES=10
RETRY_COUNT=0

while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
    echo "CPU training attempt $((RETRY_COUNT + 1))/$MAX_RETRIES at $(date)" | tee -a "$LOG_FILE"
    
    python3 "${BASE_DIR}/scripts/resume_from_495.py" 2>&1 | tee -a "$LOG_FILE" && exit 0
    
    RETRY_COUNT=$((RETRY_COUNT + 1))
    BACKOFF=$((30 * RETRY_COUNT))
    echo "Training failed. Waiting ${BACKOFF}s before retry..." | tee -a "$LOG_FILE"
    sleep $BACKOFF
done

echo "Training failed after $MAX_RETRIES attempts" | tee -a "$LOG_FILE"
exit 1