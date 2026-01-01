#!/usr/bin/env python3
import pandas as pd
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification, TrainingArguments, Trainer
from torch.utils.data import Dataset
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import numpy as np

print("🚀 FINE-TUNING INDOBERT ON OUR DATASET")
print("=" * 45)

# Load dataset
df = pd.read_csv('dataset_final.csv')
print(f"Dataset loaded: {len(df)} samples")

# Prepare data
label_map = {'negative': 0, 'neutral': 1, 'positive': 2}
df['labels'] = df['final_sentiment'].map(label_map)

print(f"\nLabel distribution:")
print(df['final_sentiment'].value_counts())

# Use subset for training (computational efficiency)
train_size = min(2000, len(df))
df_train = df.sample(train_size, random_state=42)

# Split data
X_train, X_val, y_train, y_val = train_test_split(
    df_train['text'].values,
    df_train['labels'].values,
    test_size=0.2,
    random_state=42,
    stratify=df_train['labels'].values
)

print(f"\nTrain size: {len(X_train)}")
print(f"Validation size: {len(X_val)}")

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

try:
    print(f"\n🔄 Loading IndoBERT for fine-tuning...")
    
    model_name = "indobenchmark/indobert-base-p1"
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(
        model_name, 
        num_labels=3
    )
    
    # Create datasets
    train_dataset = SentimentDataset(X_train, y_train, tokenizer)
    val_dataset = SentimentDataset(X_val, y_val, tokenizer)
    
    # Training arguments
    training_args = TrainingArguments(
        output_dir='./indobert-sentiment',
        num_train_epochs=2,  # Limited for demo
        per_device_train_batch_size=8,
        per_device_eval_batch_size=8,
        warmup_steps=100,
        weight_decay=0.01,
        logging_dir='./logs',
        logging_steps=50,
        evaluation_strategy="steps",
        eval_steps=100,
        save_strategy="steps",
        save_steps=200,
        load_best_model_at_end=True,
    )
    
    def compute_metrics(eval_pred):
        predictions, labels = eval_pred
        predictions = np.argmax(predictions, axis=1)
        return {'accuracy': accuracy_score(labels, predictions)}
    
    # Create trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        compute_metrics=compute_metrics,
    )
    
    print(f"\n🚀 Starting fine-tuning...")
    print("This may take 10-30 minutes depending on hardware...")
    
    # Train model
    trainer.train()
    
    print(f"\n✅ Fine-tuning completed!")
    
    # Evaluate
    eval_results = trainer.evaluate()
    print(f"Validation accuracy: {eval_results['eval_accuracy']:.3f}")
    
    # Test on sample
    print(f"\n🔍 Testing fine-tuned model...")
    
    # Save model
    model.save_pretrained('./indobert-sentiment-finetuned')
    tokenizer.save_pretrained('./indobert-sentiment-finetuned')
    
    # Test predictions
    test_texts = [
        "Timnas Indonesia hebat sekali!",
        "Pelatih harus dipecat sekarang juga", 
        "Indonesia vs Arab Saudi skor 1-2",
        "hebat banget timnas sampai kalah",
        "mantap sekali strategi pelatih kita"
    ]
    
    model.eval()
    label_names = {0: 'negative', 1: 'neutral', 2: 'positive'}
    
    print(f"\nSample predictions:")
    for text in test_texts:
        inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=128)
        
        with torch.no_grad():
            outputs = model(**inputs)
            predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
            predicted_class = torch.argmax(predictions, dim=1).item()
            confidence = predictions[0][predicted_class].item()
        
        print(f"Text: \"{text}\"")
        print(f"Prediction: {label_names[predicted_class]} (confidence: {confidence:.3f})")
        print()
    
    if eval_results['eval_accuracy'] > 0.85:
        print(f"🎉 Fine-tuned model shows excellent performance!")
        print(f"Ready to apply to full dataset")
    else:
        print(f"⚠️ Fine-tuned accuracy: {eval_results['eval_accuracy']*100:.1f}%")
        print(f"May need more training data or epochs")

except Exception as e:
    print(f"❌ Error during fine-tuning: {e}")
    print(f"\n💡 POSSIBLE SOLUTIONS:")
    print("1. Reduce batch size if out of memory")
    print("2. Use CPU training (slower but works)")
    print("3. Reduce dataset size")
    print("4. Use pre-trained sentiment models instead")

print(f"\n🎯 FINE-TUNING ATTEMPT COMPLETE!")
print("IndoBERT fine-tuning for domain-specific sentiment analysis")
