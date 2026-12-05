# Vision Model Evaluation on 12GB A2000

**Candidate Models (Sept 14, 2026)**

| Model | Repo | Size | Q4 VRAM | OCR | Speed (est) | Best For |
|-------|------|------|---------|-----|-------------|----------|
| **LLaVA-NeXT 7B** | lmms-lab/llava-next-llama-3-8b | 7B | 4.5GB | 85% | 25-30 tok/s | Primary for DealsDesk hardware grading |
| **InternVL2 8B** | OpenGVLab/InternVL-2.8B | 8B | 5.0GB | 83% | 20-25 tok/s | Fallback with better benchmarks |
| **Llama 3.2 11B Vision** | meta-llama Llama-3.2-11B-Vision | 11B | 7.0GB | 81% | 15-20 tok/s | Tertiary for complex multi-image |

## Measurement Template

```bash
#!/bin/bash
# vision_benchmark.sh
# Run with: ./vision_benchmark.sh <model> <quant> <mmproj>

MODEL=$1
QUANT=$2
MMPROJ=$3
TEST_IMAGES=50

for i in $(seq 1 $TEST_IMAGES); do
  nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -l 1 &
  nvidia-smi_pid=$!
  python3 -c "
from llama_cpp import Llama
llm = Llama(model_path='$MODEL', mmproj_path='$MMPROJ', n_gpu_layers=99, n_ctx=8192)
# Run OCR extraction on test image
output = llm.chat(messages=[{...}], max_tokens=256)
print(output['choices'][0]['message']['content'])
"
  nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -l 1 -i 0 | tail -1 > vram_$i.txt
  kill $nvidia-smi_pid
done
```

## VRAM Calculation (12GB A2000)

**LLaVA-NeXT 7B Q4_K_M:**
- Weights: 7B x 0.5 GB = 3.5GB
- Vision encoder: 0.8GB
- mmproj: 0.2GB
- KV cache @8K: 0.5GB
- **Total: ~5GB** (leaves 7GB buffer for pipeline overflow)

**LLaVA-NeXT 7B Q5_K_M:**
- Total: ~6GB

## Deployment Commands

```bash
# Primary (LLaVA-NeXT 7B Q4)
llama-server \
  --model /models/llava-next-llama-3-8b-q4_k_m.gguf \
  --mmproj /models/mmproj-Llama-3.2-11B-Vision-q4_k_m.gguf \
  -c 8192 --n-gpu-layers 99

# Hot-swap vision for hardware image analysis
# Only load when analyzing images, unload when done
```

## Test Images Required

1. RAM stickers (DDR3/DDR4 speed, capacity, ECC)
2. GPU model + bracket identification
3. PSU wattage labels (500W, 750W, 1200W)
4. Drive tray models + SAS/SATA count
5. Condition text (new, open-box, used, refurbished)

## Decision Criteria

- **OCR Accuracy >80%** compared to manual transcription
- **VRAM <6GB** Q4 to leave room for primary LLM
- **Speed >20 tok/s** for batch processing
- **No silent failures** over 50 test images

Mark this file expired: 2026-10-13T19:30:00