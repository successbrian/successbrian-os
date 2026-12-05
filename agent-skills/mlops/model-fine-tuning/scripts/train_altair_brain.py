#!/usr/bin/env python3
"""
Train Altair's brain — Gemma 4 12B LoRA on CPU
Full send, all training examples, LoRA fine-tune via transformers + peft

Usage:
  python3 train_altair_brain.py
  
  Run in background with notification:
  nohup python3 train_altair_brain.py > ~/.hermes/profiles/altair/models/altair-brain-v1/train.log 2>&1 &
  
  Monitor progress via database (most reliable):
  psql llm_trainer -c "SELECT metrics->>'step', metrics->>'loss', metrics->>'elapsed_hours' FROM altair.training_runs ORDER BY id DESC LIMIT 1;"

Environment:
  transformers 5.12.x, peft 0.19.x, accelerate 1.14.x
  No GPU needed — 90GB RAM recommended
  Offline mode enabled (TRANSFORMERS_OFFLINE=1, HF_HUB_OFFLINE=1)
"""

import os, sys, json, time, math, gc
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["TRANSFORMERS_NO_ADVISORY_WARNINGS"] = "true"

import torch
import torch.nn as nn
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling,
    BitsAndBytesConfig,
)
from peft import (
    LoraConfig,
    get_peft_model,
    prepare_model_for_kbit_training,
    TaskType,
)
from datasets import Dataset
import psycopg2

_training_run_id = None
_training_start_time = None

def db_log_start(model_base, method, hyperparams, example_count):
    """INSERT a training_runs row, return its id."""
    global _training_run_id, _training_start_time
    _training_start_time = time.time()
    conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="llm_trainer")
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO altair.training_runs (model_base, method, hyperparams, example_count, metrics, notes)"
        " VALUES (%s, %s, %s, %s, %s, %s) RETURNING id",
        (model_base, method, json.dumps(hyperparams), example_count,
         json.dumps({"status": "running", "step": 0}), "CPU training"))
    _training_run_id = cur.fetchone()[0]
    cur.close()
    return _training_run_id

def db_log_progress(step, loss, epoch):
    """UPDATE the training_runs row with current progress."""
    if _training_run_id is None:
        return
    elapsed = time.time() - _training_start_time
    metrics = {"status": "running", "step": step,
               "loss": round(loss, 6) if loss else None,
               "epoch": round(epoch, 4), "elapsed_hours": round(elapsed / 3600, 2)}
    conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="llm_trainer")
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute("UPDATE altair.training_runs SET metrics = %s WHERE id = %s",
                (json.dumps(metrics), _training_run_id))
    cur.close()

def db_log_complete(adapter_path, final_loss=None):
    """Mark the run as completed with final metrics."""
    elapsed = time.time() - _training_start_time
    metrics = {"status": "completed", "elapsed_hours": round(elapsed / 3600, 1), "loss": final_loss}
    conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="llm_trainer")
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute("UPDATE altair.training_runs SET metrics = %s, adapter_path = %s WHERE id = %s",
                (json.dumps(metrics), adapter_path, _training_run_id))
    cur.close()

class DBCallback(TrainerCallback):
    """Logs training progress to llm_trainer.altair.training_runs every step."""
    def on_log(self, args, state, control, logs=None, **kwargs):
        if logs:
            db_log_progress(state.global_step, logs.get("loss"), state.epoch)
    def on_step_end(self, args, state, control, **kwargs):
        if state.global_step > 0:
            db_log_progress(state.global_step,
                           state.log_history[-1].get("loss") if state.log_history else None,
                           state.epoch)

MODEL_NAME = "google/gemma-4-12B"
OUTPUT_DIR = os.path.expanduser("~/.hermes/profiles/altair/models/altair-brain-v1")
DATA_FILE = "/tmp/altair_training.jsonl"

# Offline mode — prevents network calls, uses local cache only
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["HF_HUB_OFFLINE"] = "1"

# ── 1. LOAD TRAINING DATA ─────────────────────────────────────────────────
print("[1/5] Loading training data...")
examples = []
with open(DATA_FILE) as f:
    for line in f:
        examples.append(json.loads(line))

dataset = Dataset.from_list(examples)
print(f"  Loaded {len(dataset)} training examples")

# ── 2. LOAD TOKENIZER ─────────────────────────────────────────────────────
print("[2/5] Loading tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(
    MODEL_NAME,
    trust_remote_code=True,
    cache_dir=CACHE_DIR,
)
tokenizer.pad_token = tokenizer.eos_token
print(f"  Vocab size: {tokenizer.vocab_size}")
print(f"  Pad token: {tokenizer.pad_token_id}, EOS: {tokenizer.eos_token_id}, BOS: {tokenizer.bos_token_id}")

# ── 3. TOKENIZE DATASET ───────────────────────────────────────────────────
print("[3/5] Tokenizing dataset (this will take a few minutes)...")

def tokenize_fn(examples_batch):
    texts = examples_batch["text"]
    tokenized = tokenizer(
        texts,
        truncation=True,\n        max_length=2048,  # CPU-safe: 4096 causes memory thrashing on 90GB RAM machines
        padding=False,
        return_tensors=None,
    )
    tokenized["labels"] = tokenized["input_ids"].copy()
    return tokenized

tokenized_dataset = dataset.map(
    tokenize_fn,
    batched=True,
    batch_size=32,
    remove_columns=["text"],
    desc="Tokenizing",
    num_proc=1,  # MUST be 1 on CPU — multiprocessing causes hangs with large token counts
)

total_tokens = sum(len(x["input_ids"]) for x in tokenized_dataset)
print(f"  Total tokens: {total_tokens:,}")
print(f"  Avg tokens per example: {total_tokens / len(tokenized_dataset):.0f}")
print(f"  Num examples: {len(tokenized_dataset)}")

# ── 4. LOAD MODEL + APPLY LoRA ──────────────────────────────────────────
print("[4/5] Loading model and applying LoRA...")
print(f"  Device: CPU")

load_start = time.time()

model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME,
    trust_remote_code=True,
    cache_dir=CACHE_DIR,
    torch_dtype=torch.bfloat16,
    low_cpu_mem_usage=True,
)

load_time = time.time() - load_start
print(f"  Model loaded in {load_time:.1f}s")
print(f"  Total params: {model.num_parameters():,}")

for param in model.parameters():
    param.requires_grad = False

peft_config = LoraConfig(
    r=16,
    lora_alpha=32,
    target_modules=[
        "q_proj", "k_proj", "v_proj", "o_proj",
        "gate_proj", "up_proj", "down_proj",
    ],
    lora_dropout=0.05,
    bias="none",
    task_type=TaskType.CAUSAL_LM,
)

model = get_peft_model(model, peft_config)
model.to(torch.device("cpu"))

trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
total_params = sum(p.numel() for p in model.parameters())
print(f"  Trainable params (LoRA): {trainable_params:,} ({100*trainable_params/total_params:.2f}%)")
print(f"  Total params (with LoRA): {total_params:,}")

model.gradient_checkpointing_enable()
model.enable_input_require_grads()

# ── 5. TRAINING CONFIG ──────────────────────────────────────────────────
print("[5/5] Configuring training...")

training_args = TrainingArguments(
    output_dir=OUTPUT_DIR,
    use_cpu=True,
    num_train_epochs=3,
    per_device_train_batch_size=1,
    gradient_accumulation_steps=4,
    gradient_checkpointing=True,
    learning_rate=2e-4,
    warmup_steps=100,
    logging_steps=10,
    save_steps=500,
    save_total_limit=2,
    bf16=False,
    tf32=False,
    fp16=False,
    dataloader_num_workers=0,  # MUST be 0 on CPU — higher values cause multiprocessing deadlocks
    dataloader_pin_memory=False,
    remove_unused_columns=True,
    report_to="none",
    ddp_find_unused_parameters=False,
    optim="adamw_torch",
    lr_scheduler_type="cosine",
    weight_decay=0.01,
    max_grad_norm=1.0,
    log_level="info",
)

data_collator = DataCollatorForLanguageModeling(
    tokenizer=tokenizer,
    mlm=False,
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_dataset,
    data_collator=data_collator,
    processing_class=tokenizer,
    callbacks=[DBCallback()],  # Optional but recommended: logs progress to PostgreSQL each step
)

# ── TRAINING ────────────────────────────────────────────────────────────
print("\n========================================")
print("         STARTING TRAINING              ")
print(f"  Model: {MODEL_NAME}")
print(f"  Method: LoRA (r=16, alpha=32)")
print(f"  Data: {len(dataset)} examples, {total_tokens:,} tokens")
print(f"  Epochs: 3")
print(f"  Trainable: {trainable_params:,} params")
print(f"  Device: CPU (16 threads, 90GB RAM)")
print(f"  Output: {OUTPUT_DIR}")
print("========================================\n")
sys.stdout.flush()

gc.collect()

start_time = time.time()
trainer.train()
train_time = time.time() - start_time

# ── SAVE FINAL MODEL ────────────────────────────────────────────────────
print(f"\nTraining complete in {train_time/3600:.1f} hours ({train_time:.0f}s)")
trainer.save_model()
tokenizer.save_pretrained(OUTPUT_DIR)
model.save_pretrained(OUTPUT_DIR)

readme = f"""# Altair Brain v1

Fine-tuned from {MODEL_NAME} via LoRA on CPU

## Training Stats
- Examples: {len(dataset):,}
- Total tokens: {total_tokens:,}
- Training time: {train_time/3600:.1f}h
- Trainable params: {trainable_params:,} ({100*trainable_params/total_params:.2f}%)
- LoRA rank: 16, alpha: 32, dropout: 0.05
- Learning rate: 2e-4, cosine decay
- Epochs: 3, batch size: 1, grad accum: 4
- Precision: bfloat16 (model) / fp32 (trainer on CPU)

## Usage
```python
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer
base = AutoModelForCausalLM.from_pretrained("google/gemma-4-12B", torch_dtype=torch.bfloat16)
model = PeftModel.from_pretrained(base, "{OUTPUT_DIR}")
tokenizer = AutoTokenizer.from_pretrained("{OUTPUT_DIR}")
```
"""
with open(os.path.join(OUTPUT_DIR, "README.md"), "w") as f:
    f.write(readme)

print(f"\nModel saved to {OUTPUT_DIR}")
print("Done!")
