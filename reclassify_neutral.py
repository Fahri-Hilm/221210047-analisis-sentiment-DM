import pandas as pd

# Load dataset
df = pd.read_csv('data/processed/comments_cleaned.csv')

# Extended keyword lists
negative_keywords = [
    'jelek', 'buruk', 'gagal', 'kalah', 'kecewa', 'pecat',
    'payah', 'lemah', 'bodoh', 'tolol', 'goblok', 'anjing',
    'bego', 'kampret', 'sial', 'bangsat', 'tai', 'sampah',
    'hancur', 'rusak', 'parah', 'ngaco', 'zonk', 'brengsek'
]

positive_keywords = [
    'bagus', 'hebat', 'mantap', 'terima kasih', 'alhamdulillah',
    'keren', 'top', 'jos', 'oke', 'baik', 'sukses', 'juara',
    'menang', 'victory', 'bravo', 'excellent', 'perfect', 'amazing'
]

def reclassify_sentiment(text):
    text_lower = str(text).lower()
    
    # Check for negative keywords
    if any(keyword in text_lower for keyword in negative_keywords):
        return 'negative'
    
    # Check for positive keywords  
    if any(keyword in text_lower for keyword in positive_keywords):
        return 'positive'
    
    # Remain neutral if no keywords found
    return 'neutral'

# Apply reclassification
df['final_sentiment'] = df['text'].apply(reclassify_sentiment)

# Compare results
print("=== PERBANDINGAN SENTIMENT ===")
print("\nSentiment LAMA:")
print(df['new_sentiment'].value_counts())
print(f"Persentase: {df['new_sentiment'].value_counts(normalize=True) * 100}")

print("\nSentiment BARU:")
print(df['final_sentiment'].value_counts())
print(f"Persentase: {df['final_sentiment'].value_counts(normalize=True) * 100}")

# Show changes
changes = df[df['new_sentiment'] != df['final_sentiment']]
print(f"\n📊 PERUBAHAN: {len(changes)} komentar berubah dari {len(df)} total")

if len(changes) > 0:
    print("\n=== CONTOH PERUBAHAN ===")
    for i, row in changes.head(10).iterrows():
        print(f"{row['new_sentiment']} → {row['final_sentiment']}: {row['text'][:80]}...")

# Update sentiment column
df['new_sentiment'] = df['final_sentiment']
df.drop('final_sentiment', axis=1, inplace=True)

# Save updated dataset
df.to_csv('dataset_with_sentiment_updated.csv', index=False)
print(f"\n✅ Dataset updated disimpan ke: dataset_with_sentiment_updated.csv")
