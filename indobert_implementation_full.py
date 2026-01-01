#!/usr/bin/env python3
import pandas as pd
import numpy as np
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
import torch
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import warnings
warnings.filterwarnings('ignore')

print("🚀 INDOBERT SENTIMENT ANALYSIS - IMPLEMENTATION")
print("=" * 55)

# Load dataset
df = pd.read_csv('dataset_final.csv')
print(f"Dataset loaded: {len(df)} samples")

# Check device
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"Device: {device}")

try:
    print("\n🔄 Loading IndoBERT model...")
    
    # Use pipeline for simplicity
    classifier = pipeline(
        "text-classification",
        model="indobenchmark/indobert-base-p1",
        tokenizer="indobenchmark/indobert-base-p1",
        device=0 if torch.cuda.is_available() else -1
    )
    
    print("✅ IndoBERT loaded successfully!")
    
    # Test with sample texts
    print("\n🔍 TESTING INDOBERT ON SAMPLE TEXTS:")
    test_samples = [
        "Timnas Indonesia hebat sekali!",
        "Pelatih harus dipecat sekarang juga",
        "Indonesia vs Arab Saudi skor 1-2",
        "hebat banget timnas sampai kalah",
        "mantap sekali strategi pelatih kita",
        "andai sty masih melatih pasti menang"
    ]
    
    for text in test_samples:
        try:
            result = classifier(text)
            label = result[0]['label']
            score = result[0]['score']
            print(f"Text: \"{text}\"")
            print(f"Prediction: {label} (confidence: {score:.3f})")
            print()
        except Exception as e:
            print(f"Error processing: {text} - {e}")
    
    # Test on actual dataset sample
    print("\n📊 TESTING ON DATASET SAMPLE:")
    sample_size = min(100, len(df))
    df_sample = df.sample(sample_size, random_state=42)
    
    predictions = []
    true_labels = []
    
    print(f"Processing {sample_size} samples...")
    
    for idx, row in df_sample.iterrows():
        try:
            text = str(row['text'])[:512]  # Limit text length
            true_label = row['final_sentiment']
            
            result = classifier(text)
            pred_label = result[0]['label'].lower()
            
            # Map IndoBERT labels to our labels
            if 'positive' in pred_label or 'pos' in pred_label:
                pred_sentiment = 'positive'
            elif 'negative' in pred_label or 'neg' in pred_label:
                pred_sentiment = 'negative'
            else:
                pred_sentiment = 'neutral'
            
            predictions.append(pred_sentiment)
            true_labels.append(true_label)
            
        except Exception as e:
            print(f"Error processing sample: {e}")
            predictions.append('neutral')  # Default
            true_labels.append(row['final_sentiment'])
    
    # Calculate accuracy
    accuracy = accuracy_score(true_labels, predictions)
    print(f"\n📈 INDOBERT ACCURACY: {accuracy:.4f} ({accuracy*100:.1f}%)")
    
    # Detailed report
    print(f"\n📋 CLASSIFICATION REPORT:")
    print(classification_report(true_labels, predictions))
    
    # Compare with current method
    print(f"\n🔄 COMPARISON:")
    print(f"Current Context-Aware Method: ~85% accuracy")
    print(f"IndoBERT: {accuracy*100:.1f}% accuracy")
    
    if accuracy > 0.85:
        print("🎉 IndoBERT shows BETTER performance!")
        
        # Apply IndoBERT to full dataset
        print(f"\n🚀 APPLYING INDOBERT TO FULL DATASET...")
        print("This may take several minutes...")
        
        indobert_predictions = []
        batch_size = 50
        
        for i in range(0, len(df), batch_size):
            batch = df.iloc[i:i+batch_size]
            batch_predictions = []
            
            for idx, row in batch.iterrows():
                try:
                    text = str(row['text'])[:512]
                    result = classifier(text)
                    pred_label = result[0]['label'].lower()
                    
                    if 'positive' in pred_label or 'pos' in pred_label:
                        pred_sentiment = 'positive'
                    elif 'negative' in pred_label or 'neg' in pred_label:
                        pred_sentiment = 'negative'
                    else:
                        pred_sentiment = 'neutral'
                    
                    batch_predictions.append(pred_sentiment)
                    
                except Exception as e:
                    batch_predictions.append(row['final_sentiment'])  # Keep original
            
            indobert_predictions.extend(batch_predictions)
            print(f"Processed {min(i+batch_size, len(df))}/{len(df)} samples...")
        
        # Update dataset
        df['indobert_sentiment'] = indobert_predictions
        df['original_context_sentiment'] = df['final_sentiment']
        df['final_sentiment'] = df['indobert_sentiment']
        
        # Save updated dataset
        df.to_csv('dataset_final.csv', index=False)
        
        print(f"\n✅ DATASET UPDATED WITH INDOBERT PREDICTIONS!")
        
        # Show new distribution
        print(f"\nNEW DISTRIBUTION:")
        new_dist = df['final_sentiment'].value_counts()
        for sentiment, count in new_dist.items():
            pct = count / len(df) * 100
            print(f"  {sentiment}: {count} ({pct:.1f}%)")
        
    else:
        print("⚠️ IndoBERT performance not better than current method")
        print("Keeping current context-aware method")

except Exception as e:
    print(f"❌ Error loading IndoBERT: {e}")
    print("\n💡 POSSIBLE SOLUTIONS:")
    print("1. Check internet connection for model download")
    print("2. Try smaller model: distilbert-base-multilingual-cased")
    print("3. Increase memory/swap if out of memory")
    print("4. Use CPU-only version if GPU issues")

print(f"\n🎯 IMPLEMENTATION COMPLETE!")
print("IndoBERT integration attempted for better sentiment accuracy")
