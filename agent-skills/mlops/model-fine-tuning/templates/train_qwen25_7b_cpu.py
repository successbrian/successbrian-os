#!/usr/bin/env python3
"""
Qwen 2.5 7B training script — template for CPU training on Gamma (64c Epyc, 125GB).
TARGET: 64-core Epyc CPU, 125GB RAM
MODEL:  Qwen/Qwen2.5-7B-Instruct
RAM:    ~19 GB at bf16 (model 14GB + LoRA overhead 5GB)
TIME:   4-8 hours/epoch

Replace DATA_FILE, OUTPUT_DIR, and set num_threads for target hardware.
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
parser.add_argument("--resume_from", type=str)
args = parser.parse_args()

MODEL_NAME = "Qwen/Qwen2.5-7B-Instruct"
OUTPUT_DIR = os.path.expanduser("~/my-brain-v1")
DATA_FILE = "/tmp/my_training_data.jsonl"
RESUME_FROM = args.resume_from

torch.set_num_threads(64)  # Adjust for target: Alpha=8, Bravo=16, Gamma=64

# Load data
examples = [json.loads(l) for l in open(DATA_FILE)]
dataset = Dataset.from_list(examples)

# Tokenizer
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, trust_remote_code=True)
tokenizer.pad_token = tokenizer.eos_token

def tok(batch):
    t = tokenizer(batch["text"], truncation=True, max_length=1536, padding=False)
    t["labels"] = t["input_ids"].copy()
    return t

tokenized = dataset.map(tok, batched=True, batch_size=64, remove_columns=["text", "source"],
                         num_proc=16, load_from_cache_file=False)

# Model (CPU-optimized)
model = AutoModelForCausalLM.from_pretrained(MODEL_NAME, trust_remote_code=True,
                                              torch_dtype=torch.bfloat16, low_cpu_mem_usage=True)

for p in model.parameters(): p.requires_grad = False

model = get_peft_model(model, LoraConfig(
    r=16, lora_alpha=32, lora_dropout=0.05, bias="none", task_type=TaskType.CAUSAL_LM,
    target_modules=["q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj","down_proj"],
))
model.to("cpu")
model.gradient_checkpointing_enable()
model.enable_input_require_grads()

trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
steps_per_epoch = len(tokenized) // (1 * 8)  # batch_size * grad_accum
print(f"Trainable: {trainable:,} | Examples: {len(dataset)} | Steps/epoch: ~{steps_per_epoch}")

trainer = Trainer(
    model=model,
    args=TrainingArguments(
        output_dir=OUTPUT_DIR, use_cpu=True, num_train_epochs=2,
        per_device_train_batch_size=1, gradient_accumulation_steps=8,
        gradient_checkpointing=True, learning_rate=2e-4, warmup_steps=15,
        logging_steps=5, save_steps=20, save_total_limit=2,
        bf16=False, fp16=False, report_to="none",
        dataloader_num_workers=8, dataloader_pin_memory=True,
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
