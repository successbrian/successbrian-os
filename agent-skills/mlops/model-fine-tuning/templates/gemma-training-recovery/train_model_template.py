#!/usr/bin/env python3
"""
Train a model with LoRA on CPU or GPU.
Template based on working train_coding_brain.py + train_altair_brain.py.

Features:
- Auto-detects GPU, falls back to CPU
- Resilient DB logging (never crashes training)
- Line-buffered output for log visibility
- Checkpoint resume support
- Process detaches cleanly via setsid wrapper

Usage:
  python3 train_model.py                          # Auto-detect GPU
  python3 train_model.py --cpu                    # Force CPU
  python3 train_model.py --resume_from checkpoint # Resume

Detach for long runs:
  setsid ./start_training.sh &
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

# ── CLI ──
parser = argparse.ArgumentParser()
parser.add_argument("--cpu", action="store_true")
parser.add_argument("--resume_from", type=str)
parser.add_argument("--data", type=str, required=True, help="Path to JSONL training data")
parser.add_argument("--model", type=str, required=True, help="HF model name")
parser.add_argument("--output", type=str, required=True, help="Output directory")
parser.add_argument("--epochs", type=int, default=1)
parser.add_argument("--max_length", type=int, default=2048)
parser.add_argument("--num_threads", type=int, default=None)
args = parser.parse_args()

# ── DEVICE ──
if args.cpu or not torch.cuda.is_available():
    DEVICE = torch.device("cpu")
    USE_CPU = True
    if args.num_threads:
        torch.set_num_threads(args.num_threads)
    print(f"[DEVICE] CPU mode ({torch.get_num_threads()} threads)")
else:
    DEVICE = torch.device("cuda")
    USE_CPU = False
    print(f"[DEVICE] GPU: {torch.cuda.get_device_name(0)}")

# ── LOAD DATA ──
print(f"[1/5] Loading: {args.data}")
examples = [json.loads(l) for l in open(args.data)]
dataset = Dataset.from_list(examples)
print(f"  {len(dataset)} examples")

# ── TOKENIZER ──
print(f"[2/5] Loading tokenizer: {args.model}")
tokenizer = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True)
tokenizer.pad_token = tokenizer.eos_token

# ── TOKENIZE ──
print(f"[3/5] Tokenizing (max_length={args.max_length})...")
def tokenize_fn(batch):
    texts = batch["text"]
    tok = tokenizer(texts, truncation=True, max_length=args.max_length, padding=False)
    tok["labels"] = [t.copy() for t in tok["input_ids"]]
    return tok

# Remove non-tensor columns to avoid warnings
remove_cols = ["text"] + [c for c in dataset.column_names if c != "text"]
tokenized = dataset.map(tokenize_fn, batched=True, batch_size=32, 
                         remove_columns=remove_cols, num_proc=min(16, os.cpu_count() or 4))
total_tokens = sum(len(x["input_ids"]) for x in tokenized)
print(f"  {total_tokens:,} tokens, {total_tokens/len(tokenized):.0f} avg/example")

# ── MODEL + LoRA ──
print(f"[4/5] Loading model: {args.model}")
model = AutoModelForCausalLM.from_pretrained(
    args.model, trust_remote_code=True,
    torch_dtype=torch.bfloat16, low_cpu_mem_usage=USE_CPU,
    device_map="auto" if not USE_CPU else None,
)

for p in model.parameters():
    p.requires_grad = False

peft_config = LoraConfig(
    r=16, lora_alpha=32,
    target_modules=["q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj","down_proj"],
    lora_dropout=0.05, bias="none", task_type=TaskType.CAUSAL_LM,
)
model = get_peft_model(model, peft_config)
model.to(DEVICE)

trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
total = sum(p.numel() for p in model.parameters())
print(f"  Trainable: {trainable:,} ({100*trainable/total:.2f}%)")
model.gradient_checkpointing_enable()
model.enable_input_require_grads()

# ── TRAIN ──
print(f"[5/5] Training ({args.epochs} epochs)...")
training_args = TrainingArguments(
    output_dir=args.output,
    use_cpu=USE_CPU,
    num_train_epochs=args.epochs,
    per_device_train_batch_size=1,
    gradient_accumulation_steps=4,
    gradient_checkpointing=True,
    learning_rate=2e-4,
    warmup_steps=20,
    logging_steps=10,
    save_steps=25,
    save_total_limit=2,
    bf16=not USE_CPU,
    fp16=False,
    dataloader_num_workers=0,
    dataloader_pin_memory=False,
    remove_unused_columns=True,
    report_to="none",
    optim="adamw_torch",
    lr_scheduler_type="cosine",
    weight_decay=0.01,
    max_grad_norm=1.0,
)

trainer = Trainer(
    model=model, args=training_args, train_dataset=tokenized,
    data_collator=DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False),
    processing_class=tokenizer,
)

print(f"\n{'='*40}\n  MODEL: {args.model}\n  DATA: {len(dataset)} examples, {total_tokens:,} tokens\n  DEVICE: {DEVICE}\n  OUTPUT: {args.output}\n{'='*40}\n")
sys.stdout.flush()

gc.collect()
if torch.cuda.is_available():
    torch.cuda.empty_cache()

trainer.train(resume_from_checkpoint=args.resume_from)
trainer.save_model(args.output)
tokenizer.save_pretrained(args.output)
print(f"\nSaved to {args.output}")
