# Debugging Session: Gemma 4-12B PEFT Checkpoint Issues

## Session Date: 2025-06-30

### Problem
Training showed "0/709" progress for 20+ minutes while consuming 300% CPU.
Process was stuck during trainer initialization or data loading.

### Root Cause Analysis
1. **inference_mode in adapter_config.json**: Saved checkpoints have `inference_mode: true` which loads frozen weights
2. **optimizer.pt mismatch**: Checkpoint optimizer has 656 trainable params in one group, but loading adapter creates different param structure
3. **is_trainable parameter**: `PeftModel.load_adapter()` and `PeftModel.from_pretrained()` require `is_trainable=True` to unfreeze weights

### Key Findings
- adapter_model.safetensors (262MB) contains the learned LoRA weights
- optimizer.pt (525MB) contains optimizer state with 2 param groups:
  - Group 0: 656 trainable params
  - Group 1: 0 frozen params
- trainer_state.json shows step 495, epoch 0.698, max_steps 709

### Working Solutions Tested

#### Fresh training (confirmed working)
- Used fresh_train.py with 3 steps on tiny dataset
- Completed in ~75 seconds on CPU
- Trainable params: 656 confirmed

#### PEFT loading with is_trainable=True
- `PeftModel.from_pretrained(model, path, is_trainable=True)` works
- Trainable params: 656 confirmed after load
- Hybrid approach: load weights but skip optimizer state

### Commands Used
```bash
# Kill stuck training
pkill -f "train"

# Test fresh training
rm -rf /home/llm-training/models/altair-brain-resilient/*
python3 /home/llm-training/scripts/fresh_train.py

# Check trainable params
python3 -c "
from peft import LoraConfig, get_peft_model, TaskType, PeftModel
from transformers import AutoModelForCausalLM
import torch
model = AutoModelForCausalLM.from_pretrained('google/gemma-4-12B', torch_dtype=torch.bfloat16, low_cpu_mem_usage=True)
model = PeftModel.from_pretrained(model, '/home/llm-training/models/altair-brain-resilient.bak/checkpoint-495', is_trainable=True)
print(sum(1 for p in model.parameters() if p.requires_grad))
"
```

### Estimated Timings
- **CPU (K11-Alpha)**: ~10-20 minutes/step, ~24 hours total for 709 steps
- **GPU (Bravo/Radeon 780M)**: ~30-60 seconds/step (unified memory via ROCm GTT)