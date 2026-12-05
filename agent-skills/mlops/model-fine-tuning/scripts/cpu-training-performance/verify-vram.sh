#!/bin/bash
# VRAM verification script for ROCm training decisions
# Outputs VRAM status and recommendation

VRAM_TOTAL=$(cat /sys/class/drm/card0/device/mem_info_vram_total 2>/dev/null || echo "0")
VRAM_USED=$(cat /sys/class/drm/card0/device/mem_info_vram_used 2>/dev/null || echo "0")
GTT_TOTAL=$(cat /sys/class/drm/card0/device/mem_info_gtt_total 2>/dev/null || echo "0")

VRAM_GB=$((VRAM_TOTAL / 1024 / 1024 / 1024))
VRAM_USED_GB=$((VRAM_USED / 1024 / 1024 / 1024))
GTT_GB=$((GTT_TOTAL / 1024 / 1024 / 1024))

echo "=== GPU VRAM Status ==="
echo "Dedicated VRAM: ${VRAM_GB}GB (${VRAM_USED_GB}GB used)"
echo "Shared (GGT): ${GTT_GB}GB"

echo ""
echo "=== Training Feasibility ==="

if [ $VRAM_GB -ge 8 ]; then
    echo "✅ iGPU training feasible (Gemma 4 needs 8GB+ dedicated VRAM)"
elif [ $VRAM_GB -ge 4 ]; then
    echo "⚠️  iGPU VRAM insufficient (4GB < 8GB needed for Gemma 4 12B)"
    echo "   Recommendation: CPU-only training or discrete GPU required"
else
    echo "❌ iGPU VRAM too small for any model training"
fi

echo ""
echo "=== Memory Pressure ==="
free -h | grep "Mem:"