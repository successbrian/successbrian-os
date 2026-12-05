# Dataset Column Mismatch Error (Jun 15, 2026)

## Error
```
ValueError: No columns in the dataset match the model's forward method signature: 
(input_ids, attention_mask, position_ids, past_key_values, inputs_embeds, labels, 
use_cache, logits_to_keep, kwargs, label_ids, label, labels). 
The following columns have been ignored: [text].
```

## Cause
Trainer expects tokenized columns (input_ids, attention_mask, labels) but dataset contains raw 'text' column.

## Fix
```python
# Option 1: Tokenize dataset before training
def format_dataset(examples):
    return tokenizer(examples['text'], truncation=True, padding=True, max_length=2048)

formatted_dataset = dataset.map(format_dataset, remove_columns=['text'])

# Option 2: Disable column removal in TrainingArguments
training_args = TrainingArguments(
    remove_unused_columns=False,  # Allows raw text column
    ...
)
```

## Context
This occurred in `instagram_training/train_cpu.py` when attempting to train Qwen2.5-3B on Instagram lead classification data. The training_data/instagram_leads.jsonl file contained raw prompt/completion pairs which needed tokenization.