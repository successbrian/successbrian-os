#!/usr/bin/env python3
"""
Hybrid PEFT resume - load checkpoint weights but train fresh.
Preserves learned LoRA weights while avoiding optimizer state mismatches.

This is the WORKING approach from successful testing:
- Uses PeftModel.from_pretrained(model, path, is_trainable=True) 
- This automatically unfreezes the saved adapter weights
- No need to patch adapter_config.json or create fresh LoRA

Usage:
    python3 scripts/load_weights_train.py

Prerequisites:
    - checkpoint dir with adapter_model.safetensors and adapter_config.json
    - training data at /tmp/altair_training.jsonl
    - PEFT 0.19.1+, transformers, safetensors installed
"""

import os, json, signal, sys
from pathlib import Path
from datetime import datetime

os.environ["TOKENIZERS_PARQUITY"] = "false"

from datasets import Dataset
from transformers import (AutoTokenizer, AutoModelForCausalLM, TrainingArguments,
                          Trainer, DataCollatorForLanguageModeling, TrainerCallback)
from peft import PeftModel
import torch

BASE_DIR = Path("/home/llm-training")
STATE_FILE = BASE_DIR / "training_state.json"
CHECKPOINT_DIR = BASE_DIR / "models/altair-brain-resilient.bak/checkpoint-495"

def signal_handler(signum, frame):
    print(f"\nReceived signal {signum}, shutting down gracefully...", flush=True)
    sys.exit(0)

signal.signal(signal.SIGTERM, signal_handler)
signal.signal(signal.SIGINT, signal_handler)

print("[1/5] Loading data...", flush=True)
dataset = Dataset.from_list([json.loads(line) for line in open("/tmp/altair_training.jsonl")])
print(f"  Loaded {len(dataset)} examples", flush=True)

print("[2/5] Loading tokenizer...", flush=True)
tokenizer = AutoTokenizer.from_pretrained("google/gemma-4-12B", trust_remote_code=True, cache_dir="/tmp/hf_cache")
tokenizer.pad_token = tokenizer.eos_token

print("[3/5] Tokenizing...", flush=True)
tokenized = dataset.map(lambda b: tokenizer(b["text"], truncation=True, max_length=1536, padding=False),
                      batched=True, batch_size=32, remove_columns=["text"])
print(f"  Total tokens: {sum(len(x['input_ids']) for x in tokenized):,}", flush=True)

print("[4/5] Loading base model and loading LoRA adapter (trainable)...", flush=True)
model = AutoModelForCausalLM.from_pretrained(
    "google/gemma-4-12B", trust_remote_code=True, cache_dir="/tmp/hf_cache",
    torch_dtype=torch.bfloat16, low_cpu_mem_usage=True
)

# Load PEFT adapter with is_trainable=True - this is the KEY for PEFT resumption
# Must use PeftModel.from_pretrained (not get_peft_model) and is_trainable=True
# to unfreeze the saved adapter weights. Loading frozen weights causes optimizer mismatch.
if CHECKPOINT_DIR.exists():
    print(f"  Loading adapter from {CHECKPOINT_DIR}...", flush=True)
    model = PeftModel.from_pretrained(model, str(CHECKPOINT_DIR), is_trainable=True)
    print(f"  Trainable params: {sum(1 for p in model.parameters() if p.requires_grad)}", flush=True)
else:
    print(f"  ERROR: Checkpoint not found at {CHECKPOINT_DIR}", flush=True)
    sys.exit(1)

training_args = TrainingArguments(
    output_dir=str(BASE_DIR / "models/altair-brain-resilient"),
    use_cpu=True,
    num_train_epochs=1,
    per_device_train_batch_size=1,
    gradient_accumulation_steps=4,
    gradient_checkpointing=True,
    learning_rate=2e-4,
    warmup_steps=10,
    logging_steps=5,
    save_steps=15,
    save_total_limit=5,
    report_to="none",
    optim="adamw_torch",
    lr_scheduler_type="cosine"
)

class SaveCallback(TrainerCallback):
    def on_log(self, args, state, control, logs=None, **kwargs):
        if logs:
            with open(STATE_FILE, "w") as f:
                json.dump({"step": state.global_step, "epoch": state.epoch, "loss": logs.get("loss"),
                          "timestamp": datetime.now().isoformat()}, f, indent=2)

print("[5/5] Starting training...", flush=True)
trainer = Trainer(
    model=model, args=training_args, train_dataset=tokenized,
    data_collator=DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False),
    processing_class=tokenizer, callbacks=[SaveCallback()]
)

trainer.train()
print("Training completed!", flush=True)