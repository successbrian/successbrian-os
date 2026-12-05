#!/usr/bin/env python3
"""
PEFT-Only Checkpoint Resume Template
For checkpoints containing only adapter_model.safetensors (no pytorch_model.bin)
"""

import os
os.environ["TOKENIZERS_PARQUITY"] = "false"

from pathlib import Path
from datasets import Dataset
from transformers import (AutoTokenizer, AutoModelForCausalLM, TrainingArguments,
                          Trainer, DataCollatorForLanguageModeling, TrainerCallback)
from peft import PeftModel
import torch

BASE_DIR = Path("/home/llm-training")
CHECKPOINT_DIR = BASE_DIR / "models/altair-brain-resilient/checkpoint-495"

# Load data, tokenizer, tokenize dataset...
# [data loading code here]

# Load base model + PEFT adapter (ONLY loads weights, NOT optimizer/scheduler state)
model = AutoModelForCausalLM.from_pretrained(
    "google/gemma-4-12B", trust_remote_code=True, cache_dir="/tmp/hf_cache",
    torch_dtype=torch.bfloat16, low_cpu_mem_usage=True
)
model = PeftModel.from_pretrained(model, str(CHECKPOINT_DIR), is_trainable=True)

training_args = TrainingArguments(
    output_dir=str(BASE_DIR / "models/altair-brain-resilient"),
    use_cpu=True,  # Required for CPU training
    num_train_epochs=1,
    max_steps=709,  # Match original training
    per_device_train_batch_size=1,
    gradient_accumulation_steps=4,
    logging_steps=5,
    save_steps=15,  # Matches checkpoint save interval
    # ... other args
)

trainer = Trainer(
    model=model, args=training_args, train_dataset=tokenized,
    data_collator=DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False),
    processing_class=tokenizer
)

# CRITICAL: Manually restore state for PEFT-only checkpoints
trainer.create_optimizer()
# Note: create_scheduler signature varies - check inspect.signature(trainer.create_scheduler)

if CHECKPOINT_DIR.exists():
    optimizer_path = CHECKPOINT_DIR / "optimizer.pt"
    scheduler_path = CHECKPOINT_DIR / "scheduler.pt"
    
    if optimizer_path.exists() and trainer.optimizer:
        optimizer_state = torch.load(str(optimizer_path), weights_only=False)
        trainer.optimizer.load_state_dict(optimizer_state)
        print("Optimizer state restored!")
    
    if scheduler_path.exists() and trainer.lr_scheduler:
        scheduler_state = torch.load(str(scheduler_path), weights_only=False)
        trainer.lr_scheduler.load_state_dict(scheduler_state)
        print("Scheduler state restored!")

trainer.train()