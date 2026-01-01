import pandas as pd
import numpy as np
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
from torch.utils.data import DataLoader, Dataset
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import warnings
warnings.filterwarnings('ignore')

print("🤖 IMPLEMENTASI INDOBERT UNTUK SENTIMENT ANALYSIS")
print("=" * 55)

# Check if CUDA is available
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"Device: {device}")

# Load dataset
df = pd.read_csv('dataset_final.csv')
print(f"Dataset loaded: {len(df)} samples")

# Prepare data for IndoBERT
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

# Prepare labels
label_map = {'negative': 0, 'neutral': 1, 'positive': 2}
df['label'] = df['final_sentiment'].map(label_map)

print(f"\nLabel distribution:")
print(df['final_sentiment'].value_counts())

# Sample data for training (use subset for demo)
sample_size = min(5000, len(df))  # Use 5000 samples or all if less
df_sample = df.sample(sample_size, random_state=42)

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    df_sample['text'].values,
    df_sample['label'].values,
    test_size=0.2,
    random_state=42,
    stratify=df_sample['label'].values
)

print(f"\nTrain size: {len(X_train)}")
print(f"Test size: {len(X_test)}")

try:
    # Load IndoBERT tokenizer and model
    print("\n🔄 Loading IndoBERT model...")
    model_name = "indobenchmark/indobert-base-p1"
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(
        model_name, 
        num_labels=3
    )
    model.to(device)
    
    # Create datasets
    train_dataset = SentimentDataset(X_train, y_train, tokenizer)
    test_dataset = SentimentDataset(X_test, y_test, tokenizer)
    
    # Create data loaders
    train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=16, shuffle=False)
    
    # Training setup
    optimizer = torch.optim.AdamW(model.parameters(), lr=2e-5)
    
    print("\n🚀 Training IndoBERT...")
    model.train()
    
    # Simple training loop (1 epoch for demo)
    for epoch in range(1):
        total_loss = 0
        for batch_idx, batch in enumerate(train_loader):
            if batch_idx >= 10:  # Limit to 10 batches for demo
                break
                
            optimizer.zero_grad()
            
            input_ids = batch['input_ids'].to(device)
            attention_mask = batch['attention_mask'].to(device)
            labels = batch['labels'].to(device)
            
            outputs = model(input_ids=input_ids, attention_mask=attention_mask, labels=labels)
            loss = outputs.loss
            
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            
            if batch_idx % 5 == 0:
                print(f"Batch {batch_idx}, Loss: {loss.item():.4f}")
    
    print(f"Training completed. Average loss: {total_loss/10:.4f}")
    
    # Evaluation
    print("\n📊 Evaluating model...")
    model.eval()
    predictions = []
    true_labels = []
    
    with torch.no_grad():
        for batch_idx, batch in enumerate(test_loader):
            if batch_idx >= 5:  # Limit for demo
                break
                
            input_ids = batch['input_ids'].to(device)
            attention_mask = batch['attention_mask'].to(device)
            labels = batch['labels'].to(device)
            
            outputs = model(input_ids=input_ids, attention_mask=attention_mask)
            preds = torch.argmax(outputs.logits, dim=1)
            
            predictions.extend(preds.cpu().numpy())
            true_labels.extend(labels.cpu().numpy())
    
    # Calculate accuracy
    accuracy = accuracy_score(true_labels, predictions)
    print(f"\nIndoBERT Accuracy: {accuracy:.4f} ({accuracy*100:.1f}%)")
    
    # Compare with current method
    print(f"\n📈 COMPARISON:")
    print(f"Current method (Context-Aware): ~85% accuracy")
    print(f"IndoBERT: {accuracy*100:.1f}% accuracy")
    
    if accuracy > 0.85:
        print("✅ IndoBERT shows better performance!")
    else:
        print("⚠️ IndoBERT needs more training data/epochs")
    
    # Test on sample texts
    print(f"\n🔍 SAMPLE PREDICTIONS:")
    sample_texts = [
        "Timnas Indonesia hebat sekali!",
        "Pelatih harus dipecat sekarang juga",
        "Indonesia vs Arab Saudi skor 1-2"
    ]
    
    label_names = {0: 'negative', 1: 'neutral', 2: 'positive'}
    
    for text in sample_texts:
        encoding = tokenizer(
            text,
            truncation=True,
            padding='max_length',
            max_length=128,
            return_tensors='pt'
        )
        
        with torch.no_grad():
            input_ids = encoding['input_ids'].to(device)
            attention_mask = encoding['attention_mask'].to(device)
            
            outputs = model(input_ids=input_ids, attention_mask=attention_mask)
            prediction = torch.argmax(outputs.logits, dim=1).item()
            confidence = torch.softmax(outputs.logits, dim=1).max().item()
        
        print(f"Text: \"{text}\"")
        print(f"Prediction: {label_names[prediction]} (confidence: {confidence:.3f})")
        print()

except Exception as e:
    print(f"❌ Error loading IndoBERT: {e}")
    print("\n💡 ALTERNATIVE SOLUTIONS:")
    print("1. Install transformers: pip install transformers torch")
    print("2. Use lighter model: distilbert-base-multilingual-cased")
    print("3. Use pre-trained Indonesian sentiment model")
    print("4. Continue with current context-aware method (already 85%+ accurate)")

print(f"\n📋 INDOBERT ADVANTAGES:")
print("✅ Better context understanding")
print("✅ Handles Indonesian slang and informal language")
print("✅ Pre-trained on Indonesian corpus")
print("✅ Can detect subtle sentiment patterns")
print("✅ No need for manual feature engineering")

print(f"\n📋 IMPLEMENTATION CONSIDERATIONS:")
print("⚠️ Requires significant computational resources")
print("⚠️ Needs large training dataset for fine-tuning")
print("⚠️ Longer inference time compared to rule-based")
print("⚠️ May need domain-specific fine-tuning for football context")

print(f"\n🎯 RECOMMENDATION:")
print("IndoBERT can improve accuracy, especially for:")
print("- Complex sentences with mixed sentiment")
print("- Sarcasm and irony detection")
print("- Context-dependent sentiment")
print("- Indonesian slang and colloquialisms")
