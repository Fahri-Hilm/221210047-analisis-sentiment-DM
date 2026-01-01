# -*- coding: utf-8 -*-
"""
Fine-tuning IndoBERT untuk Domain Sepak Bola Indonesia
=======================================================
Script ini digunakan untuk fine-tune model IndoBERT khusus untuk
sentiment analysis komentar sepak bola Indonesia.

REQUIREMENTS:
- GPU (Google Colab/Local dengan CUDA)
- transformers >= 4.30
- torch >= 2.0
- datasets
- accelerate

USAGE:
1. Upload script ini ke Google Colab
2. Pastikan GPU runtime aktif
3. Jalankan: !python finetune_indobert_football.py
"""

import os
import torch
import pandas as pd
from sklearn.model_selection import train_test_split
from transformers import (
    AutoTokenizer, 
    AutoModelForSequenceClassification,
    TrainingArguments,
    Trainer,
    DataCollatorWithPadding
)
from datasets import Dataset
import numpy as np
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

# Configuration
MODEL_NAME = "indobenchmark/indobert-base-p1"
OUTPUT_DIR = "./indobert-football-finetuned"
DATA_PATH = "../dataset_ensemble_v4.csv"

# Hyperparameters
EPOCHS = 5
BATCH_SIZE = 16
LEARNING_RATE = 2e-5
MAX_LENGTH = 128
WARMUP_RATIO = 0.1

# Label mapping
LABEL2ID = {"negative": 0, "neutral": 1, "positive": 2}
ID2LABEL = {0: "negative", 1: "neutral", 2: "positive"}


def load_and_prepare_data(data_path):
    """Load dataset and prepare for training"""
    print(f"Loading data from {data_path}...")
    df = pd.read_csv(data_path)
    
    # Use only high-confidence samples for training (confidence > 0.7)
    df_train = df[df['ensemble_confidence'] >= 0.7].copy()
    print(f"High-confidence samples: {len(df_train)} / {len(df)}")
    
    # Map sentiment to labels
    df_train['label'] = df_train['final_sentiment'].map(LABEL2ID)
    
    # Split
    train_df, val_df = train_test_split(df_train, test_size=0.2, random_state=42, stratify=df_train['label'])
    
    print(f"Training samples: {len(train_df)}")
    print(f"Validation samples: {len(val_df)}")
    
    return train_df, val_df


def tokenize_data(tokenizer, df):
    """Convert dataframe to HuggingFace Dataset"""
    dataset = Dataset.from_pandas(df[['text', 'label']])
    
    def tokenize_function(examples):
        return tokenizer(
            examples['text'],
            padding='max_length',
            truncation=True,
            max_length=MAX_LENGTH
        )
    
    tokenized = dataset.map(tokenize_function, batched=True)
    return tokenized


def compute_metrics(eval_pred):
    """Compute evaluation metrics"""
    predictions, labels = eval_pred
    predictions = np.argmax(predictions, axis=1)
    
    return {
        'accuracy': accuracy_score(labels, predictions),
        'f1_macro': f1_score(labels, predictions, average='macro'),
        'f1_weighted': f1_score(labels, predictions, average='weighted'),
        'precision': precision_score(labels, predictions, average='weighted'),
        'recall': recall_score(labels, predictions, average='weighted'),
    }


def main():
    # Check GPU
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Using device: {device}")
    
    if device == "cpu":
        print("WARNING: Training on CPU will be very slow. Use GPU for best performance.")
    
    # Load tokenizer and model
    print(f"Loading model: {MODEL_NAME}")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_NAME,
        num_labels=3,
        id2label=ID2LABEL,
        label2id=LABEL2ID
    )
    model.to(device)
    
    # Load data
    train_df, val_df = load_and_prepare_data(DATA_PATH)
    
    # Tokenize
    print("Tokenizing data...")
    train_dataset = tokenize_data(tokenizer, train_df)
    val_dataset = tokenize_data(tokenizer, val_df)
    
    # Data collator
    data_collator = DataCollatorWithPadding(tokenizer=tokenizer)
    
    # Training arguments
    training_args = TrainingArguments(
        output_dir=OUTPUT_DIR,
        num_train_epochs=EPOCHS,
        per_device_train_batch_size=BATCH_SIZE,
        per_device_eval_batch_size=BATCH_SIZE,
        learning_rate=LEARNING_RATE,
        warmup_ratio=WARMUP_RATIO,
        weight_decay=0.01,
        logging_dir=f"{OUTPUT_DIR}/logs",
        logging_steps=100,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="f1_weighted",
        greater_is_better=True,
        push_to_hub=False,
        report_to="none",
        fp16=torch.cuda.is_available(),  # Use mixed precision if GPU available
    )
    
    # Trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        tokenizer=tokenizer,
        data_collator=data_collator,
        compute_metrics=compute_metrics,
    )
    
    # Train
    print("\n" + "="*50)
    print("Starting Training...")
    print("="*50)
    
    trainer.train()
    
    # Evaluate
    print("\n" + "="*50)
    print("Final Evaluation:")
    print("="*50)
    
    results = trainer.evaluate()
    for key, value in results.items():
        print(f"  {key}: {value:.4f}")
    
    # Save model
    print(f"\nSaving model to {OUTPUT_DIR}")
    trainer.save_model(OUTPUT_DIR)
    tokenizer.save_pretrained(OUTPUT_DIR)
    
    print("\n✅ Fine-tuning complete!")
    print(f"Model saved to: {OUTPUT_DIR}")
    
    return results


if __name__ == "__main__":
    main()
