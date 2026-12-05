#!/usr/bin/env python3
"""DeepSpeed ZeRO-Offload training template for VRAM-constrained systems.

This template works when:
- You have <8GB VRAM but need to train 12B+ models
- GPU initialization works (ROCm PyTorch can allocate base model)
- DeepSpeed is installed in the environment

Usage:
    # Install DeepSpeed
    pip install deepspeed
    
    # Run with config
    deepspeed --num_gpus=1 train_deepspeed_zero.py
"""

import os, json
from pathlib import Path
import torch
import deepspeed
from transformers import AutoTokenizer, AutoModelForCausalLM, TrainingArguments, Trainer
from peft import LoraConfig, get_peft_model

# ZeRO-Offload config - optimizer/gradients to CPU, keep model on GPU
DS_CONFIG = {
    "zero_optimization": {
        "stage": 2,
        "offload_optimizer": {"device": "cpu", "pin_memory": True},
        "offload_param": {"device": "cpu", "pin_memory": True},
        "overlap_comm": True,
    },
    "train_micro_batch_size_per_gpu": 1,
    "gradient_accumulation_steps": 1,
}

# Config
CHECKPOINT_DIR = Path("/home/successbrian/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-585")
OUTPUT_DIR = Path("/home/successbrian/.hermes/profiles/altair/models/altair-brain-v1")

# Load model on GPU (limited VRAM)
print("Loading Gemma 4 12B on GPU...")
model = AutoModelForCausalLM.from_pretrained(
    "google/gemma-4-12b",
    torch_dtype=torch.bfloat16,
    device_map="auto",  # Let GPU decide placement
    cache_dir="/tmp/hf_cache"
)

# Apply LoRA
lora_config = LoraConfig(
    r=16, lora_alpha=32, target_modules=["q_proj", "v_proj"],
    lora_dropout=0.1, bias="none", task_type="CAUSAL_LM"
)
model = get_peft_model(model, lora_config)

# Apply DeepSpeed
model_engine, optimizer, _, _ = deepspeed.initialize(
    model=model,
    model_parameters=[p for p in model.parameters() if p.requires_grad],
    config=DS_CONFIG
)

print(f"DeepSpeed initialized! GPU memory used: {torch.cuda.memory_allocated() / 1024**3:.1f}GB")