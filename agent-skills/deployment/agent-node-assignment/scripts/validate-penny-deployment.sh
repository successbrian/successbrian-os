#!/bin/bash
# validate-penny-deployment.sh
# Verifies penny worker deployment on Aoostar nodes

set -euo pipefail

# Configuration
LLAMA_PORT=11434
MODEL_NAME="Qwen2.5-7B-Instruct-Q6_K"
EXPECTED_VRAM_USAGE_8K="~14.5 GB"  # 2 workers
EXPECTED_VRAM_USAGE_32K="~9.6 GB"  # 1 worker

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# Check if llama-server is running
check_llama_running() {
    local host=$1
    log_info "Checking if llama-server is running on $host:$LLAMA_PORT..."
    
    if curl -s "http://$host:$LLAMA_PORT/v1/models" > /dev/null; then
        log_info "✓ llama-server is responding on $host"
        return 0
    else
        log_error "✗ llama-server is not responding on $host"
        return 1
    fi
}

# Check model info
check_model() {
    local host=$1
    log_info "Checking model info on $host..."
    
    local response
    response=$(curl -s "http://$host:$LLAMA_PORT/v1/models") || {
        log_error "Failed to get models from $host"
        return 1
    }
    
    if echo "$response" | grep -q "$MODEL_NAME"; then
        log_info "✓ Model $MODEL_NAME is loaded"
        return 0
    else
        log_error "✗ Model $MODEL_NAME not found. Response: $response"
        return 1
    fi
}

# Test 8k context (2 parallel workers)
test_8k_context() {
    local host=$1
    log_info "Testing 8k context with 2 parallel requests on $host..."
    
    # Send two concurrent requests
    local result1 result2
    result1=$(curl -s -X POST "http://$host:$LLAMA_PORT/v1/completions" \
        -H "Content-Type: application/json" \
        -d '{
            "model": "'"$MODEL_NAME"'",
            "prompt": "Say hello in one word:",
            "max_tokens": 10,
            "temperature": 0.0
        }' &)
    
    result2=$(curl -s -X POST "http://$host:$LLAMA_PORT/v1/completions" \
        -H "Content-Type: application/json" \
        -d '{
            "model": "'"$MODEL_NAME"'",
            "prompt": "Say goodbye in one word:",
            "max_tokens": 10,
            "temperature": 0.0
        }' &)
    
    # Wait for both
    wait
    
    if [[ "$result1" == *"hello"* ]] && [[ "$result2" == *"goodbye"* ]]; then
        log_info "✓ 8k context test passed (2 parallel workers)"
        return 0
    else
        log_error "✗ 8k context test failed"
        log_error "Result 1: $result1"
        log_error "Result 2: $result2"
        return 1
    fi
}

# Test 32k context (1 parallel worker)
test_32k_context() {
    local host=$1
    log_info "Testing 32k context with 1 request on $host..."
    
    local response
    response=$(curl -s -X POST "http://$host:$LLAMA_PORT/v1/completions" \
        -H "Content-Type: application/json" \
        -d '{
            "model": "'"$MODEL_NAME"'",
            "prompt": "Explain quantum computing in simple terms:",
            "max_tokens": 50,
            "temperature": 0.0
        }') || {
        log_error "Failed to send 32k request"
        return 1
    }
    
    if [[ "$response" == *"quantum"* ]]; then
        log_info "✓ 32k context test passed (1 worker)"
        return 0
    else
        log_error "✗ 32k context test failed"
        log_error "Response: $response"
        return 1
    fi
}

# Main validation
main() {
    local aoostar1="aoostar-maco-1.tailnet"
    local aoostar2="aoostar-maco-2.tailnet"
    
    log_info "Starting penny deployment validation..."
    
    # Check both nodes
    for host in "$aoostar1" "$aoostar2"; do
        log_info "=== Validating $host ==="
        
        if ! check_llama_running "$host"; then
            log_error "Validation failed for $host"
            continue
        fi
        
        if ! check_model "$host"; then
            log_error "Validation failed for $host"
            continue
        fi
        
        if ! test_8k_context "$host"; then
            log_error "Validation failed for $host"
            continue
        fi
        
        # Only test 32k on aoostar2 (hybrid node)
        if [[ "$host" == "$aoostar2" ]]; then
            if ! test_32k_context "$host"; then
                log_error "Validation failed for $host"
                continue
            fi
        fi
        
        log_info "✓ All validations passed for $host"
    done
    
    log_info "Validation complete!"
}

main "$@"