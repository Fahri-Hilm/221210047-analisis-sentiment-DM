import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from transformers import AutoTokenizer, AutoModelForSequenceClassification, TrainingArguments, Trainer
import torch
from torch.utils.data import Dataset
import warnings
warnings.filterwarnings('ignore')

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

def create_ensemble_labels(row):
    """Create ensemble labels using voting from multiple classifications"""
    sentiments = [
        row['original_sentiment'],
        row['final_sentiment'], 
        row['context_aware_sentiment']
    ]
    
    # Count votes
    votes = {'negative': 0, 'neutral': 0, 'positive': 0}
    for sent in sentiments:
        if pd.notna(sent) and sent in votes:
            votes[sent] += 1
    
    # Return majority vote
    return max(votes, key=votes.get)

def main():
    print("🚀 ENSEMBLE INDOBERT TRAINING")
    print("=" * 50)
    
    # Load dataset
    print("📊 Loading dataset...")
    df = pd.read_csv('dataset_final.csv')
    print(f"Total data: {len(df):,}")
    
    # Create ensemble labels
    print("🎯 Creating ensemble labels...")
    df['ensemble_label'] = df.apply(create_ensemble_labels, axis=1)
    
    # Show distribution
    ensemble_dist = df['ensemble_label'].value_counts()
    print("\n📈 Ensemble Label Distribution:")
    for label, count in ensemble_dist.items():
        pct = (count/len(df))*100
        print(f"{label.upper()}: {count:,} ({pct:.1f}%)")
    
    # Prepare data
    texts = df['text'].tolist()
    
    # Convert labels to numbers
    label_map = {'negative': 0, 'neutral': 1, 'positive': 2}
    labels = [label_map[label] for label in df['ensemble_label']]
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=labels
    )
    
    print(f"\n📊 Training set: {len(X_train):,}")
    print(f"📊 Test set: {len(X_test):,}")
    
    # Load tokenizer and model
    print("\n🤖 Loading IndoBERT...")
    model_name = "indolem/indobert-base-uncased"
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(
        model_name, 
        num_labels=3
    )
    
    # Create datasets
    train_dataset = SentimentDataset(X_train, y_train, tokenizer)
    test_dataset = SentimentDataset(X_test, y_test, tokenizer)
    
    # Training arguments
    training_args = TrainingArguments(
        output_dir='./ensemble_indobert_results',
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
    )
    
    # Create trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=test_dataset,
    )
    
    # Train model
    print("\n🔥 Starting training...")
    trainer.train()
    
    # Evaluate
    print("\n📊 Evaluating model...")
    predictions = trainer.predict(test_dataset)
    y_pred = np.argmax(predictions.predictions, axis=1)
    
    # Calculate accuracy
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\n🎯 ENSEMBLE INDOBERT ACCURACY: {accuracy:.3f} ({accuracy*100:.1f}%)")
    
    # Detailed report
    label_names = ['negative', 'neutral', 'positive']
    report = classification_report(y_test, y_pred, target_names=label_names)
    print("\n📋 Classification Report:")
    print(report)
    
    # Compare with individual classifications
    print("\n🔍 ACCURACY COMPARISON:")
    
    # Test original_sentiment accuracy
    orig_test = df.loc[df.index.isin(range(len(df)-len(X_test), len(df))), 'original_sentiment']
    if len(orig_test) > 0:
        orig_labels = [label_map.get(x, 1) for x in orig_test]
        orig_acc = accuracy_score(y_test[:len(orig_labels)], orig_labels)
        print(f"Original Sentiment: {orig_acc:.3f} ({orig_acc*100:.1f}%)")
    
    # Test final_sentiment accuracy  
    final_test = df.loc[df.index.isin(range(len(df)-len(X_test), len(df))), 'final_sentiment']
    if len(final_test) > 0:
        final_labels = [label_map.get(x, 1) for x in final_test]
        final_acc = accuracy_score(y_test[:len(final_labels)], final_labels)
        print(f"Final Sentiment: {final_acc:.3f} ({final_acc*100:.1f}%)")
    
    print(f"Ensemble IndoBERT: {accuracy:.3f} ({accuracy*100:.1f}%)")
    
    # Save model
    print("\n💾 Saving ensemble model...")
    model.save_pretrained('./ensemble_indobert_model')
    tokenizer.save_pretrained('./ensemble_indobert_model')
    
    print("\n✅ ENSEMBLE TRAINING COMPLETE!")
    print(f"🎯 Final Accuracy: {accuracy*100:.1f}%")
    print("📁 Model saved to: ./ensemble_indobert_model")

if __name__ == "__main__":
    main()
