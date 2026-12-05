#!/usr/bin/env python3
"""
Qwen 3.6 27B training script — template for GPU training on K11-Bravo (780M iGPU).
TARGET: 780M iGPU (ROCm) + 96GB unified RAM
MODEL:  Tooony133/Qwen-3.6-27B
RAM:    ~62 GB at bf16 (model 54GB + LoRA overhead 8GB)
TIME:   1-3 days on 780M, 23-46 days CPU-only

Replace DATA_FILE and OUTPUT_DIR before use.
"""

import os, sys, json, time, gc, argparse

os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["TRANSFORMERS_NO_ADVISORY_WARNINGS"] = "true"
sys.stdout.reconfigure(line_buffering=True) if hasattr(sys.stdout, 'reconfigure') else None
sys.stderr.reconfigure(line_buffering=True) if hasattr(sys.stderr, 'reconfigure') else None

import torch
from transformers import (
    AutoTokenizer, AutoModelForCausalLM, TrainingArguments, Trainer,
    DataCollatorForLanguageModeling,
)
from peft import LoraConfig, get_peft_model, TaskType
from datasets import Dataset

parser = argparse.ArgumentParser()
parser.add_argument("--cpu", action="store_true")
parser.add_argument("--resume_from", type=str)
args = parser.parse_args()

MODEL_NAME = "Tooony133/Qwen-3.6-27B"
OUTPUT_DIR = os.path.expanduser("~/my-brain-v1")
DATA_FILE = "/tmp/my_training_data.jsonl"
RESUME_FROM = args.resume_from

USE_CPU = args.cpu or not torch.cuda.is_available()
DEVICE = "cpu" if USE_CPU else "cuda"

# Load data
examples = [json.loads(l) for l in open(DATA_FILE)]
dataset = Dataset.from_list(examples)

# Tokenizer
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, trust_remote_code=True)
tokenizer.pad_token = tokenizer.eos_token

def tok(batch):
    t = tokenizer(batch["text"], truncation=True, max_length=2048, padding=False)
    t["labels"] = t["input_ids"].copy()
    return t

tokenized = dataset.map(tok, batched=True, batch_size=32, remove_columns=["text", "source"],
                         num_proc=16, load_from_cache_file=False)

# Model
if USE_CPU:
    model = AutoModelForCausalLM.from_pretrained(MODEL_NAME, trust_remote_code=True,
                                                  torch_dtype=torch.bfloat16, low_cpu_mem_usage=True)
else:
    model = AutoModelForCausalLM.from_pretrained(MODEL_NAME, trust_remote_code=True,
                                                  torch_dtype=torch.bfloat16, device_map="auto")

for p in model.parameters(): p.requires_grad = False

model = get_peft_model(model, LoraConfig(
    r=16, lora_alpha=32, lora_dropout=0.05, bias="none", task_type=TaskType.CAUSAL_LM,
    target_modules=["q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj","down_proj"],
))
model.to(DEVICE)
model.gradient_checkpointing_enable()
model.enable_input_require_grads()

trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
print(f"Trainable: {trainable:,} | Device: {DEVICE} | Examples: {len(dataset)}")

trainer = Trainer(
    model=model,
    args=TrainingArguments(
        output_dir=OUTPUT_DIR, use_cpu=USE_CPU, num_train_epochs=1,
        per_device_train_batch_size=1, gradient_accumulation_steps=4,
        gradient_checkpointing=True, learning_rate=2e-4, warmup_steps=20,
        logging_steps=10, save_steps=25, save_total_limit=2,
        bf16=not USE_CPU, fp16=False, report_to="none",
        optim="adamw_torch", lr_scheduler_type="cosine",
    ),
    train_dataset=tokenized,
    data_collator=DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False),
    processing_class=tokenizer,
)

gc.collect()
trainer.train(resume_from_checkpoint=RESUME_FROM)
trainer.save_model(OUTPUT_DIR)
tokenizer.save_pretrained(OUTPUT_DIR)
print("Done!")
