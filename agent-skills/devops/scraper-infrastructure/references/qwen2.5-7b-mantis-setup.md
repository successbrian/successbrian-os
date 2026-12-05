# Qwen 2.5 7B Setup for Mantis Nodes (16GB DDR4)

## Model Selection Rationale

For 16GB RAM machines (foxtrot5), Qwen 2.5 7B Q6_K (~4.2GB) is preferred over Gemma 4 E4B for coding tasks:
- Better coding capability per user preference
- Text-only model fits comfortably in 16GB with headroom for scrapers
- Gemma 4 E4B reserved for multimodal tasks (image/audio analysis)

## Setup Script Location
`/mnt/foxtrot5-persist/foxtrot5-setup/setup-qwen2.5-7b.sh`

## Installation Steps

```bash
# Run on foxtrot5 after USB bootstrap
sudo bash /mnt/foxtrot5-persist/foxtrot5-setup/setup-qwen2.5-7b.sh
```

## Model Download

Model source: HuggingFace Qwen2.5-7B Q6_K GGUF
- Repo: `Qwen/Qwen2.5-7B`
- Quantization: `q6_k`
- Target path: `/opt/models/qwen-2.5-7b/`

## Memory Requirements
- Q6_K quantization: ~4.2GB RAM
- Leaves ~12GB for OS + scrapers (requires ~800MB per scraper)
- Can run 12-14 concurrent scrapers per node

## Usage Pattern

After installation:
```bash
# Set model path
export MODEL_PATH=/opt/models/qwen-2.5-7b/qwen2.5-7b-q6-k.gguf

# Run inference via llama.cpp
llama-cli -m $MODEL_PATH -p "Your prompt here"

# Or via hermes tools
python3 -c "
from hermes_tools import terminal
terminal('llama-cli -m $MODEL_PATH -p \"test\"')
"
```

## Linked Tools
- `hermes-agent` for Hermes-specific model config
- `llama-cpp` for GGUF inference patterns