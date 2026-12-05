#!/usr/bin/env python3
"""
Train Qwen 3.6-27B for coding fixes on Colab T4 (16GB VRAM).
QLoRA 4-bit with aggressive memory settings to fit.

Usage (Colab):
  !pip install transformers>=4.48.0 peft accelerate bitsandbytes datasets
  !python train_qwen_coder.py

Output: LoRA adapter to /content/drive/MyDrive/qwen-coding-brain/
Checkpoints every 200 steps — reconnect and re-run to resume.
"""
import os, json, time
os.environ["TOKENIZERS_PARALLELISM"] = "false"

import torch
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling,
    BitsAndBytesConfig,
)
from peft import LoraConfig, get_peft_model, TaskType
from datasets import Dataset

MODEL_NAME = "Qwen/Qwen3.6-27B"

OUTPUT_DIR = "/content/drive/MyDrive/qwen-coding-brain" if os.path.exists("/content/drive") else os.path.expanduser("~/models/qwen-coding-brain")
DATA_FILE = "/content/qwen_coding_training.jsonl" if os.path.exists("/content") else "/tmp/qwen_coding_training.jsonl"

MAX_LENGTH = 512
LORA_R = 8
BATCH_SIZE = 1
GRAD_ACCUM = 4
NUM_EPOCHS = 2

print("[1/5] Loading training data...")
examples = []
with open(DATA_FILE) as f:
    for line in f:
        ex = json.loads(line)
        text = ex.get("text", "")
        if text.strip():
            examples.append({"text": text})
dataset = Dataset.from_list(examples)
print(f"  Loaded {len(dataset)} training examples")

print("[2/5] Loading tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, trust_remote_code=True)
tokenizer.pad_token = tokenizer.eos_token

print("[3/5] Tokenizing...")
def tokenize_fn(batch):
    tokenized = tokenizer(batch["text"], truncation=True, max_length=MAX_LENGTH, padding=False)
    tokenized["labels"] = tokenized["input_ids"].copy()
    return tokenized
tokenized_dataset = dataset.map(tokenize_fn, batched=True, batch_size=16,
                                remove_columns=["text"], num_proc=2, desc="Tokenizing")

print("[4/5] Loading model (4-bit)...")
bnb_config = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.bfloat16,
                                bnb_4bit_use_double_quant=True, bnb_4bit_quant_type="nf4")
model = AutoModelForCausalLM.from_pretrained(MODEL_NAME, quantization_config=bnb_config,
                                             trust_remote_code=True, torch_dtype=torch.bfloat16,
                                             device_map="auto")
for param in model.parameters():
    param.requires_grad = False
model = get_peft_model(model, LoraConfig(
    r=LORA_R, lora_alpha=32,
    target_modules=["q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj","down_proj"],
    lora_dropout=0.05, bias="none", task_type=TaskType.CAUSAL_LM))
model.gradient_checkpointing_enable()

print("[5/5] Training...")
trainer = Trainer(
    model=model,
    args=TrainingArguments(
        output_dir=OUTPUT_DIR, num_train_epochs=NUM_EPOCHS,
        per_device_train_batch_size=BATCH_SIZE, gradient_accumulation_steps=GRAD_ACCUM,
        gradient_checkpointing=True, learning_rate=2e-4, warmup_steps=50,
        logging_steps=10, save_steps=200, save_total_limit=2,
        bf16=False, fp16=False, dataloader_num_workers=2,
        remove_unused_columns=True, report_to="none",
        optim="adamw_torch", lr_scheduler_type="cosine", weight_decay=0.01, max_grad_norm=1.0),
    train_dataset=tokenized_dataset,
    data_collator=DataCollatorForLanguageModeling(tokenizer, mlm=False),
    processing_class=tokenizer)

start = time.time()
trainer.train()
elapsed = time.time() - start
trainer.save_model()
tokenizer.save_pretrained(OUTPUT_DIR)
model.save_pretrained(OUTPUT_DIR)
print(f"\nDone in {elapsed/3600:.1f}h — saved to {OUTPUT_DIR}")
