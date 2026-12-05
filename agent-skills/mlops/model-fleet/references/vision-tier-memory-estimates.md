# Memory Estimation for Vision Tiers in Model Fleet

This document details the memory (VRAM/RAM) calculations used to determine the minimum hardware requirements for each vision tier in the SuccessBrian model fleet.

## Light Vision: gemma4:e4b FP16
- Model size: 4.2B parameters
- FP16 quantization: 2 bytes per parameter
- Weight memory: 4.2B × 2 = 8.4 GB
- KV-cache overhead (8K context): ~1-2 GB (estimated)
- Activations & overhead: ~1 GB
- **Total**: ~10-11 GB → rounded up to **16GB+ VRAM** (user accepts this if needed; allows headroom and matches smallest GPU target)

## Strong Vision: internvl2:26b Q8
- Model size: 26B parameters
- Q8 quantization: 1 byte per parameter
- Weight memory: 26B × 1 = 26 GB
- KV-cache overhead (8K context): ~2-4 GB
- Activations & overhead: ~2 GB
- **Total**: ~30-32 GB → specified as **~28-30GB+ VRAM** (fits in one MI50 32GB with overhead)

## Max Vision: qwen2-vl:72b Q6 28K context
- Model size: 72B parameters
- Q6 quantization: 6 bits per parameter = 0.75 bytes
- Weight memory: 72B × 0.75 = 54 GB
- KV-cache overhead (28K context): 
  - Assumptions: hidden size ~4096, ~80 layers, FP16 cache (2 bytes per value)
  - Per token: 2 × hidden size × num layers × 2 (key + value) = 2 × 4096 × 80 × 2 = 1,310,720 bytes ≈ 1.25 MB per 1K tokens
  - For 28K tokens: 1.25 MB × 28 = ~35 GB
  - If using paged attention or CPU offload for cache, can reduce effective GPU memory needed.
- Activations & overhead: ~3-5 GB
- **Total (GPU+RAM)**: ~54 + 35 + 4 = ~93 GB
- **Result**: Fits within **96GB RAM** (e.g., three MI50 32GB cards = 96GB) with modest KV-cache optimizations or slight CPU offload.

## Notes
- These estimates are approximate; actual usage may vary based on batch size, sequence length, and inference engine optimizations (e.g., vLLM, TensorRT-LLM).
- For vision tasks, the majority of memory is dominated by model weights and KV-cache; image processing adds relatively little overhead.
- The 28K context limit for Max Vision was chosen to comfortably fit within 96GB while preserving sufficient context for multi-frame video analysis and detailed reasoning.