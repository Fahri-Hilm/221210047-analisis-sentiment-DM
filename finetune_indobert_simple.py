#!/usr/bin/env python3
import pandas as pd
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer, TrainingArguments
from torch.utils.data import Dataset
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import numpy as np

class SentimentDataset(Dataset):
    def __init__(self, texts, labels, tokenizer, max_length=128):
        self.texts = texts
        self.labels = labels
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.texts)
    
    def __getitem__(self, idx):
        text = str(self.texts[idx])
        encoding = self.tokenizer(
            text,
            truncation=True,
            padding='max_length',
            max_length=self.max_length,
            return_tensors='pt'
        )
        
        return {
            'input_ids': encoding['input_ids'].flatten(),
            'attention_mask': encoding['attention_mask'].flatten(),
            'labels': torch.tensor(self.labels[idx], dtype=torch.long)
        }

print("🚀 FINE-TUNING INDOBERT")
print("=" * 30)

# Load data
df = pd.read_csv('dataset_final.csv')
print(f"Dataset: {len(df)} samples")

# Prepare labels
label_map = {'negative': 0, 'neutral': 1, 'positive': 2}
df['labels'] = df['final_sentiment'].map(label_map)

# Use balanced subset
train_size = 3000
df_balanced = df.groupby('final_sentiment').apply(lambda x: x.sample(min(len(x), 1000), random_state=42)).reset_index(drop=True)
df_train = df_balanced.sample(min(train_size, len(df_balanced)), random_state=42)

print(f"Training on {len(df_train)} samples")
print(df_train['final_sentiment'].value_counts())

# Split data
X_train, X_val, y_train, y_val = train_test_split(
    df_train['text'].values,
    df_train['labels'].values,
    test_size=0.2,
    random_state=42,
    stratify=df_train['labels'].values
)

print(f"Train: {len(X_train)}, Val: {len(X_val)}")

# Load model
model_name = "indobenchmark/indobert-base-p1"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=3)

# Create datasets
train_dataset = SentimentDataset(X_train, y_train, tokenizer)
val_dataset = SentimentDataset(X_val, y_val, tokenizer)

# Training args
training_args = TrainingArguments(
    output_dir='./indobert-finetuned',
    num_train_epochs=3,
    per_device_train_batch_size=16,
    per_device_eval_batch_size=16,
    warmup_steps=500,
    weight_decay=0.01,
    logging_dir='./logs',
    logging_steps=100,
    eval_strategy="epoch",
    save_strategy="epoch",
    load_best_model_at_end=True,
    metric_for_best_model="accuracy",
)

def compute_metrics(eval_pred):
    predictions, labels = eval_pred
    predictions = np.argmax(predictions, axis=1)
    return {'accuracy': accuracy_score(labels, predictions)}

# Trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,
    compute_metrics=compute_metrics,
)

print("\n🔥 Starting training...")
trainer.train()

print("\n✅ Training complete!")

# Evaluate
eval_results = trainer.evaluate()
print(f"Final accuracy: {eval_results['eval_accuracy']:.3f}")

# Save model
model.save_pretrained('./indobert-sentiment-final')
tokenizer.save_pretrained('./indobert-sentiment-final')
print("Model saved!")

# Test predictions
test_texts = [
    "Timnas Indonesia hebat sekali!",
    "Pelatih harus dipecat sekarang juga",
    "hebat banget timnas sampai kalah",
    "Indonesia vs Arab Saudi 1-2"
]

model.eval()
label_names = {0: 'negative', 1: 'neutral', 2: 'positive'}

print(f"\n🔍 Test predictions:")
for text in test_texts:
    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True)
    
    with torch.no_grad():
        outputs = model(**inputs)
        predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
        predicted_class = torch.argmax(predictions, dim=1).item()
        confidence = predictions[0][predicted_class].item()
    
    print(f"{text} → {label_names[predicted_class]} ({confidence:.3f})")

print(f"\n🎯 Fine-tuning complete! Accuracy: {eval_results['eval_accuracy']:.1%}")
