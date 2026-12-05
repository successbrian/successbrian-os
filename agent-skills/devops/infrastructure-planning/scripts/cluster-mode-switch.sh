#!/bin/bash
# Aoostar 6-node cluster mode switcher
# Usage: ./cluster-mode-switch.sh [default|heavy] [model_path]
# Requires: distllama, rllama, systemd units for penny-8k-worker-*

set -euo pipefail

MODE="${1:-default}"
MODEL_PATH="${2:-/opt/penny/models/Llama-3-70B-Instruct-Q4_K_M.gguf}"
NODES=("aoostar24-680m-a" "aoostar24-680m-b" "aoostar24-680m-c" "aoostar24-680m-d" "aoostar24-680m-e" "aoostar24-680m-f")
MAIN_NODE="aoostar24-680m-a"
DISTLLAMA_PORT=11450
RPC_PORT=50052

# Tailscale IPs - populate from actual deployment
declare -A TS_IPS=(
    ["aoostar24-680m-a"]="100.118.x.x"
    ["aoostar24-680m-b"]="100.118.x.x"
    ["aoostar24-680m-c"]="100.118.x.x"
    ["aoostar24-680m-d"]="100.118.x.x"
    ["aoostar24-680m-e"]="100.118.x.x"
    ["aoostar24-680m-f"]="100.118.x.x"
)

pause_7b_workers() {
    echo "Pausing 7B workers on all nodes..."
    for node in "${NODES[@]}"; do
        ssh "successbrian@${TS_IPS[$node]}" "sudo systemctl stop 'penny-8k-worker-*'" &
    done
    wait
    echo "All 7B workers stopped."
}

resume_7b_workers() {
    echo "Resuming 7B workers on all nodes..."
    for node in "${NODES[@]}"; do
        ssh "successbrian@${TS_IPS[$node]}" "sudo systemctl start 'penny-8k-worker-*'" &
    done
    wait
    echo "All 7B workers started."
}

start_heavy_mode() {
    echo "Starting heavy mode with model: $MODEL_PATH"
    
    # Start rllama on worker nodes
    for node in "${NODES[@]:1}"; do  # skip main node
        ssh "successbrian@${TS_IPS[$node]}" \
            "rllama --tokenize -t 2 --host ${TS_IPS[$MAIN_NODE]} --n-gpu-layers 999" &
    done
    
    # Give workers time to connect
    sleep 5
    
    # Start distllama on main node
    ssh "successbrian@${TS_IPS[$MAIN_NODE]}" \
        "distllama --model $MODEL_PATH --tokenize -t 2 --ctx 4096 --host 0.0.0.0 --port $DISTLLAMA_PORT"
}

stop_heavy_mode() {
    echo "Stopping heavy mode..."
    ssh "successbrian@${TS_IPS[$MAIN_NODE]}" "pkill -f distllama" || true
    for node in "${NODES[@]:1}"; do
        ssh "successbrian@${TS_IPS[$node]}" "pkill -f rllama" || true
    done
    echo "Heavy mode stopped."
}

case "$MODE" in
    default)
        stop_heavy_mode
        resume_7b_workers
        echo "Cluster in DEFAULT mode (12× 7B workers)"
        ;;
    heavy)
        pause_7b_workers
        start_heavy_mode
        echo "Cluster in HEAVY mode (70B model-parallel on 96 GB VRAM)"
        ;;
    *)
        echo "Usage: $0 [default|heavy] [model_path]"
        echo "  default: 12-worker 7B data-parallel (penny-8k)"
        echo "  heavy:   70B model-parallel via distllama"
        exit 1
        ;;
esac